import cv2
import numpy as np
import math
from pathlib import Path


HISTOGRAM_WINDOWS = [
    "Histogram - ROI Gray",
    "Histogram - Cr (ROI)",
    "Histogram - Cb (ROI)",
    "Histogram - Cr (Skin Only)",
    "Histogram - Cb (Skin Only)",
]


def imread_unicode(path: Path):
    """
    Read an image from disk using byte loading + cv2.imdecode.
    This is robust on Windows paths containing non-ASCII characters.
    """
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
    except OSError:
        return None

    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def make_overlay_placeholder(digit: int, size=(200, 200)) -> np.ndarray:
    overlay = np.full((size[1], size[0], 3), 255, dtype=np.uint8)
    cv2.putText(overlay, str(digit), (60, 120), cv2.FONT_HERSHEY_SIMPLEX, 3, (0, 0, 0), 5)
    return overlay


def load_overlays_by_digit(folder_path: Path):
    """
    Load overlay images into a list indexed by detected digit [0..5].

    Mapping kept for compatibility with the original assets:
      - 1.jpg -> digit 1
      - 2.jpg -> digit 2
      - 3.jpg -> digit 3
      - 4.jpg -> digit 4
      - 5.jpg -> digit 5
      - 6.jpg -> digit 0
    """
    overlays = [None] * 6
    mapping = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 0}

    if folder_path.exists():
        for path in sorted(folder_path.iterdir()):
            if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
                continue
            if not path.stem.isdigit():
                continue

            asset_index = int(path.stem)
            if asset_index not in mapping:
                continue

            digit = mapping[asset_index]
            image = imread_unicode(path)
            if image is not None:
                overlays[digit] = image

    for digit, image in enumerate(overlays):
        if image is None:
            overlays[digit] = make_overlay_placeholder(digit)

    return overlays


def overlay_top_left(frame_bgr: np.ndarray, overlay_bgr: np.ndarray, max_w: int = 250):
    """
    Place an overlay in the top-left corner, resizing it to fit a maximum width.
    """
    if overlay_bgr is None:
        return frame_bgr

    height, width = overlay_bgr.shape[:2]
    if width > max_w:
        scale = max_w / float(width)
        overlay_bgr = cv2.resize(
            overlay_bgr,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA,
        )

    overlay_height, overlay_width = overlay_bgr.shape[:2]
    output = frame_bgr.copy()
    overlay_height = min(overlay_height, output.shape[0])
    overlay_width = min(overlay_width, output.shape[1])
    output[0:overlay_height, 0:overlay_width] = overlay_bgr[0:overlay_height, 0:overlay_width]
    return output


def safe_destroy_windows(names):
    for window_name in names:
        try:
            cv2.destroyWindow(window_name)
        except cv2.error:
            pass


def preprocess_frame(
    frame_bgr: np.ndarray,
    apply_gamma: bool = False,
    gamma: float = 1.0,
    apply_contrast_stretch: bool = False,
    smooth: bool = False,
    smooth_sigma: float = 1.2,
) -> np.ndarray:
    """
    Apply optional global preprocessing before ROI selection.
    """
    img = frame_bgr.astype(np.float32) / 255.0

    if apply_gamma and gamma > 0:
        img = np.clip(img, 1e-6, 1.0) ** (1.0 / gamma)

    if apply_contrast_stretch:
        lo = np.percentile(img, 1.0)
        hi = np.percentile(img, 99.0)
        img = np.clip((img - lo) / (hi - lo + 1e-12), 0.0, 1.0)

    output = (img * 255.0).astype(np.uint8)

    if smooth and smooth_sigma > 0:
        kernel_size = int(np.ceil(6 * smooth_sigma)) | 1
        output = cv2.GaussianBlur(output, (kernel_size, kernel_size), smooth_sigma)

    return output


def select_roi(frame_bgr: np.ndarray, mode: str = "left_half", margin: int = 0):
    """
    Return (roi_bgr, (x0, y0, w, h)) in frame coordinates.
    """
    height, width = frame_bgr.shape[:2]

    if mode == "full":
        x0, y0, roi_width, roi_height = 0, 0, width, height
    elif mode == "bottom_half":
        x0, y0, roi_width, roi_height = 0, height // 2, width, height - height // 2
    elif mode == "left_half":
        x0, y0, roi_width, roi_height = 0, 0, width // 2, height
    else:
        raise ValueError("ROI mode not supported.")

    x0 = max(0, x0 + margin)
    y0 = max(0, y0 + margin)
    x1 = min(width, x0 + roi_width - 2 * margin)
    y1 = min(height, y0 + roi_height - 2 * margin)

    roi = frame_bgr[y0:y1, x0:x1].copy()
    return roi, (x0, y0, x1 - x0, y1 - y0)


def skin_mask_ycrcb(
    roi_bgr: np.ndarray,
    y_min: int = 0,
    y_max: int = 255,
    cr_min: int = 133,
    cr_max: int = 173,
    cb_min: int = 77,
    cb_max: int = 127,
) -> np.ndarray:
    """
    Segment skin pixels in YCrCb space.
    """
    ycrcb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2YCrCb)
    y_channel, cr_channel, cb_channel = cv2.split(ycrcb)
    y_channel = cv2.GaussianBlur(y_channel, (5, 5), 0)
    filtered_ycrcb = cv2.merge([y_channel, cr_channel, cb_channel])

    lower = np.array([y_min, cr_min, cb_min], dtype=np.uint8)
    upper = np.array([y_max, cr_max, cb_max], dtype=np.uint8)
    return cv2.inRange(filtered_ycrcb, lower, upper)


def cleanup_mask(mask: np.ndarray, open_ksize: int = 5, close_ksize: int = 9) -> np.ndarray:
    """
    Clean the skin mask with opening + closing.
    """
    cleaned = mask.copy()
    if open_ksize > 0:
        kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_ksize, open_ksize))
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel_open)
    if close_ksize > 0:
        kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_ksize, close_ksize))
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel_close)
    return cleaned


def contour_features_from_component(component_mask: np.ndarray):
    contours, _ = cv2.findContours(component_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None

    contour = max(contours, key=cv2.contourArea)
    area = float(cv2.contourArea(contour))
    if area <= 0:
        return None

    perimeter = float(cv2.arcLength(contour, True))
    x, y, width, height = cv2.boundingRect(contour)

    hull = cv2.convexHull(contour)
    hull_area = float(cv2.contourArea(hull)) if hull is not None else 0.0
    extent = area / float(width * height + 1e-12)
    solidity = area / float(hull_area + 1e-12) if hull_area > 0 else 0.0
    compactness = 4.0 * math.pi * area / (perimeter * perimeter + 1e-12)

    return {
        "contour": contour,
        "bbox": (x, y, width, height),
        "area": area,
        "perimeter": perimeter,
        "extent": extent,
        "solidity": solidity,
        "compactness": compactness,
        "hull": hull,
        "hull_area": hull_area,
    }


def score_hand_candidate(
    feat: dict,
    roi_area: int,
    area_min_frac: float = 0.01,
    area_max_frac: float = 0.40,
):
    """
    Shape-based plausibility score for picking the most likely hand component.
    """
    area = feat["area"]
    extent = feat["extent"]
    solidity = feat["solidity"]
    compactness = feat["compactness"]

    area_min = area_min_frac * roi_area
    area_max = area_max_frac * roi_area
    if area < area_min or area > area_max:
        return -1e9

    score_solidity = float(np.clip(1.0 - abs(solidity - 0.78), 0.0, 1.0))
    score_extent = float(np.clip(1.0 - abs(extent - 0.55), 0.0, 1.0))
    score_compactness = float(np.clip(1.0 - abs(compactness - 0.18), 0.0, 1.0))
    score_area = float(np.clip(1.0 - abs((area / roi_area) - 0.10) / 0.10, 0.0, 1.0))

    return 2.2 * score_solidity + 1.6 * score_extent + 1.0 * score_compactness + 1.2 * score_area


def best_component_by_score(
    clean_mask: np.ndarray,
    area_min_frac: float = 0.01,
    area_max_frac: float = 0.40,
):
    """
    Evaluate connected components and keep the best hand candidate.
    """
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(clean_mask, connectivity=8)
    if num_labels <= 1:
        return None, None, None

    roi_area = clean_mask.shape[0] * clean_mask.shape[1]
    best_score = -1e18
    best_label = None
    best_feat = None

    for label in range(1, num_labels):
        area = stats[label, cv2.CC_STAT_AREA]
        if area <= 0:
            continue

        component_mask = np.zeros_like(clean_mask)
        component_mask[labels == label] = 255

        feat = contour_features_from_component(component_mask)
        if feat is None:
            continue

        score = score_hand_candidate(feat, roi_area, area_min_frac, area_max_frac)
        if score > best_score:
            best_score = score
            best_label = label
            best_feat = feat

    if best_label is None:
        return None, None, None

    best_mask = np.zeros_like(clean_mask)
    best_mask[labels == best_label] = 255
    return best_mask, best_feat, best_score


def count_fingers_from_contour(
    contour,
    min_area: float = 3000.0,
    angle_thresh_deg: float = 80.0,
    depth_frac_thresh: float = 0.02,
):
    """
    Estimate the number of raised fingers using convex hull + convexity defects.
    """
    if contour is None:
        return 0, None, None

    area = cv2.contourArea(contour)
    if area < min_area:
        return 0, None, None

    hull_idx = cv2.convexHull(contour, returnPoints=False)
    if hull_idx is None or len(hull_idx) < 4:
        return 0, None, None

    defects = cv2.convexityDefects(contour, hull_idx)
    if defects is None:
        return 0, hull_idx, None

    x, y, width, height = cv2.boundingRect(contour)
    diagonal = math.sqrt(width * width + height * height) + 1e-12
    depth_thresh = depth_frac_thresh * diagonal

    valid_defects = []
    fingers = 0

    for i in range(defects.shape[0]):
        start_idx, end_idx, far_idx, depth = defects[i, 0]
        start = contour[start_idx, 0]
        end = contour[end_idx, 0]
        far = contour[far_idx, 0]

        side_a = np.linalg.norm(end - start)
        side_b = np.linalg.norm(far - start)
        side_c = np.linalg.norm(end - far)
        denom = 2.0 * side_b * side_c + 1e-12

        cos_theta = float((side_b * side_b + side_c * side_c - side_a * side_a) / denom)
        cos_theta = max(-1.0, min(1.0, cos_theta))
        theta = math.degrees(math.acos(cos_theta))
        depth_px = depth / 256.0

        if theta < angle_thresh_deg and depth_px > depth_thresh:
            fingers += 1
            valid_defects.append((start, end, far))

    finger_count = fingers + 1 if fingers > 0 else 0
    finger_count = int(np.clip(finger_count, 0, 5))
    return finger_count, hull_idx, valid_defects


def draw_hand_debug(roi_bgr, contour, hull_idx, defects_triplets):
    """
    Draw contour, convex hull, and accepted convexity defects in ROI coordinates.
    """
    output = roi_bgr.copy()
    if contour is not None:
        cv2.drawContours(output, [contour], -1, (0, 255, 0), 2)

    if hull_idx is not None:
        hull_pts = cv2.convexHull(contour)
        cv2.drawContours(output, [hull_pts], -1, (255, 0, 0), 2)

    if defects_triplets:
        for start, end, far in defects_triplets:
            cv2.circle(output, tuple(start), 5, (0, 0, 255), -1)
            cv2.circle(output, tuple(end), 5, (0, 0, 255), -1)
            cv2.circle(output, tuple(far), 5, (0, 255, 255), -1)
            cv2.line(output, tuple(start), tuple(far), (0, 255, 255), 1)
            cv2.line(output, tuple(end), tuple(far), (0, 255, 255), 1)
    return output


def draw_histogram_1ch(img_1ch: np.ndarray, size=(512, 300), mask=None, vmin=0, vmax=256):
    """
    Return a BGR image that visualizes the histogram of a single-channel image.
    """
    width, height = size
    hist_img = np.zeros((height, width, 3), dtype=np.uint8)

    hist = cv2.calcHist([img_1ch], [0], mask, [256], [vmin, vmax]).flatten()
    hist_max = float(hist.max()) if hist.size > 0 and hist.max() > 0 else 1.0
    hist = (hist / hist_max) * (height - 10)

    for x in range(256):
        x_pos = int(x * (width - 1) / 255)
        y_val = int(hist[x])
        cv2.line(hist_img, (x_pos, height - 1), (x_pos, height - 1 - y_val), (255, 255, 255), 1)

    cv2.rectangle(hist_img, (0, 0), (width - 1, height - 1), (80, 80, 80), 1)
    return hist_img


def draw_range_on_hist(hist_img: np.ndarray, lo: int, hi: int, color=(0, 255, 255)):
    """
    Highlight an interval [lo, hi] on a histogram image.
    """
    output = hist_img.copy()
    width = output.shape[1]
    x1 = int(lo * (width - 1) / 255)
    x2 = int(hi * (width - 1) / 255)
    cv2.rectangle(output, (x1, 0), (x2, output.shape[0] - 1), color, 2)
    return output


def show_histograms(roi: np.ndarray, raw_mask: np.ndarray, skin_cfg: dict):
    """
    Show ROI gray / Cr / Cb histograms, including skin-only masked versions.
    """
    roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    cv2.imshow("Histogram - ROI Gray", draw_histogram_1ch(roi_gray))

    ycrcb = cv2.cvtColor(roi, cv2.COLOR_BGR2YCrCb)
    _, cr_channel, cb_channel = cv2.split(ycrcb)

    cr_min, cr_max = skin_cfg["cr_min"], skin_cfg["cr_max"]
    cb_min, cb_max = skin_cfg["cb_min"], skin_cfg["cb_max"]

    hist_cr_roi = draw_range_on_hist(draw_histogram_1ch(cr_channel), cr_min, cr_max)
    hist_cb_roi = draw_range_on_hist(draw_histogram_1ch(cb_channel), cb_min, cb_max)
    hist_cr_skin = draw_range_on_hist(draw_histogram_1ch(cr_channel, mask=raw_mask), cr_min, cr_max)
    hist_cb_skin = draw_range_on_hist(draw_histogram_1ch(cb_channel, mask=raw_mask), cb_min, cb_max)

    cv2.imshow("Histogram - Cr (ROI)", hist_cr_roi)
    cv2.imshow("Histogram - Cb (ROI)", hist_cb_roi)
    cv2.imshow("Histogram - Cr (Skin Only)", hist_cr_skin)
    cv2.imshow("Histogram - Cb (Skin Only)", hist_cb_skin)


def main():
    overlay_dir = Path(__file__).resolve().parents[1] / "assets" / "finger_overlays"
    overlay_images = load_overlays_by_digit(overlay_dir)

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera (index 0).")

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    pre = dict(
        apply_gamma=False,
        gamma=1.0,
        apply_contrast_stretch=False,
        smooth=False,
        smooth_sigma=1.2,
    )
    roi_cfg = dict(mode="left_half", margin=0)
    skin = dict(y_min=0, y_max=255, cr_min=133, cr_max=173, cb_min=77, cb_max=127)
    morph = dict(open_ksize=5, close_ksize=9)
    score_cfg = dict(area_min_frac=0.01, area_max_frac=0.40)

    show_hist = False

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        frame_p = preprocess_frame(frame, **pre)
        roi, (rx, ry, rw, rh) = select_roi(frame_p, **roi_cfg)

        raw_mask = skin_mask_ycrcb(roi, **skin)
        clean_mask = cleanup_mask(raw_mask, **morph)
        best_mask, best_feat, best_score = best_component_by_score(clean_mask, **score_cfg)

        vis = frame_p.copy()
        cv2.rectangle(vis, (rx, ry), (rx + rw, ry + rh), (255, 255, 0), 2)

        finger_count = None
        roi_debug = roi.copy()

        if show_hist:
            show_histograms(roi, raw_mask, skin)

        if best_feat is not None:
            contour = best_feat["contour"]
            x, y, width, height = best_feat["bbox"]
            bbox_global = (rx + x, ry + y, width, height)

            cv2.rectangle(
                vis,
                (bbox_global[0], bbox_global[1]),
                (bbox_global[0] + bbox_global[2], bbox_global[1] + bbox_global[3]),
                (0, 255, 0),
                2,
            )

            finger_count, hull_idx, defects_triplets = count_fingers_from_contour(contour)
            roi_debug = draw_hand_debug(roi, contour, hull_idx, defects_triplets)

            cv2.putText(
                vis,
                f"score={best_score:.2f} fingers={finger_count}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            if 0 <= finger_count < len(overlay_images):
                vis = overlay_top_left(vis, overlay_images[finger_count], max_w=250)

        cv2.imshow("Camera", frame_p)
        cv2.imshow("ROI", roi)
        cv2.imshow("Raw Skin Mask", raw_mask)
        cv2.imshow("Clean Mask", clean_mask)
        cv2.imshow("ROI Debug (Contour/Hull/Defects)", roi_debug)
        cv2.imshow("Best Component", best_mask if best_mask is not None else np.zeros_like(clean_mask))
        cv2.imshow("Detection + Finger Overlay", vis)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break

        if key == ord("h"):
            show_hist = not show_hist
            if not show_hist:
                safe_destroy_windows(HISTOGRAM_WINDOWS)
        elif key == ord("1"):
            roi_cfg["mode"] = "bottom_half"
        elif key == ord("2"):
            roi_cfg["mode"] = "left_half"
        elif key == ord("3"):
            roi_cfg["mode"] = "full"
        elif key == ord("o"):
            morph["open_ksize"] = min(31, morph["open_ksize"] + 2)
        elif key == ord("l"):
            morph["open_ksize"] = max(0, morph["open_ksize"] - 2)
        elif key == ord("p"):
            morph["close_ksize"] = min(31, morph["close_ksize"] + 2)
        elif key == ord("m"):
            morph["close_ksize"] = max(0, morph["close_ksize"] - 2)
        elif key == ord("a"):
            skin["cr_min"] = max(0, skin["cr_min"] - 1)
        elif key == ord("s"):
            skin["cr_min"] = min(255, skin["cr_min"] + 1)
        elif key == ord("d"):
            skin["cr_max"] = max(0, skin["cr_max"] - 1)
        elif key == ord("f"):
            skin["cr_max"] = min(255, skin["cr_max"] + 1)
        elif key == ord("z"):
            skin["cb_min"] = max(0, skin["cb_min"] - 1)
        elif key == ord("x"):
            skin["cb_min"] = min(255, skin["cb_min"] + 1)
        elif key == ord("c"):
            skin["cb_max"] = max(0, skin["cb_max"] - 1)
        elif key == ord("v"):
            skin["cb_max"] = min(255, skin["cb_max"] + 1)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
