import cv2
import numpy as np
import math


def draw_histogram_1ch(img_1ch: np.ndarray, size=(512, 300), mask=None, vmin=0, vmax=256):
    """
    Return a BGR image that visualizes the histogram of a single-channel uint8 image.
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
    smooth: bool = True,
    smooth_sigma: float = 1.2,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Return:
      - gray_pre: preprocessed grayscale image used for segmentation
      - dbg_view: BGR image used for display
    """
    img = frame_bgr.astype(np.float32) / 255.0

    if apply_gamma and gamma > 0:
        img = np.clip(img, 1e-6, 1.0) ** (1.0 / gamma)

    if apply_contrast_stretch:
        lo = np.percentile(img, 1.0)
        hi = np.percentile(img, 99.0)
        img = np.clip((img - lo) / (hi - lo + 1e-12), 0.0, 1.0)

    dbg_view = (img * 255.0).astype(np.uint8)
    gray = cv2.cvtColor(dbg_view, cv2.COLOR_BGR2GRAY)

    if smooth and smooth_sigma > 0:
        kernel_size = int(np.ceil(6 * smooth_sigma)) | 1
        gray_pre = cv2.GaussianBlur(gray, (kernel_size, kernel_size), smooth_sigma)
    else:
        gray_pre = gray

    return gray_pre, dbg_view


def segment_hand_adaptive(
    gray_pre: np.ndarray,
    window_size: int = 31,
    c_value: int = 7,
    invert: bool = False,
) -> np.ndarray:
    """
    Apply adaptive thresholding and return a binary {0,255} mask.
    """
    block_size = int(window_size) | 1
    block_size = max(3, block_size)
    thresh_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY

    return cv2.adaptiveThreshold(
        gray_pre,
        255,
        adaptiveMethod=cv2.ADAPTIVE_THRESH_MEAN_C,
        thresholdType=thresh_type,
        blockSize=block_size,
        C=int(c_value),
    )


def cleanup_mask(
    mask: np.ndarray,
    open_ksize: int = 5,
    close_ksize: int = 9,
    min_area: int = 2500,
) -> np.ndarray:
    """
    Clean the segmented mask and keep the dominant connected component.
    """
    cleaned = mask.copy()

    if open_ksize > 0:
        kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_ksize, open_ksize))
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel_open)

    if close_ksize > 0:
        kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_ksize, close_ksize))
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel_close)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(cleaned, connectivity=8)
    if num_labels <= 1:
        return np.zeros_like(cleaned)

    areas = stats[1:, cv2.CC_STAT_AREA]
    best_idx = int(np.argmax(areas)) + 1
    best_area = int(stats[best_idx, cv2.CC_STAT_AREA])
    if best_area < min_area:
        return np.zeros_like(cleaned)

    output = np.zeros_like(cleaned)
    output[labels == best_idx] = 255
    return output


def mask_to_bbox(mask: np.ndarray) -> tuple[int, int, int, int] | None:
    ys, xs = np.where(mask > 0)
    if xs.size == 0:
        return None
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    return x0, y0, x1 - x0 + 1, y1 - y0 + 1


def draw_bbox(frame_bgr: np.ndarray, bbox: tuple[int, int, int, int] | None) -> np.ndarray:
    output = frame_bgr.copy()
    if bbox is None:
        return output

    x, y, width, height = bbox
    cv2.rectangle(output, (x, y), (x + width, y + height), (0, 255, 0), 2)
    return output


def extract_region_features(mask: np.ndarray) -> dict:
    ys, xs = np.where(mask > 0)
    if xs.size == 0:
        return {}

    area = int(xs.size)
    cx = float(xs.mean())
    cy = float(ys.mean())

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return {"area": area, "centroid": (cx, cy)}

    contour = max(contours, key=cv2.contourArea)
    perimeter = float(cv2.arcLength(contour, True))
    compactness = 4 * math.pi * area / (perimeter ** 2) if perimeter > 0 else 0.0

    return {
        "area": area,
        "centroid": (cx, cy),
        "perimeter": perimeter,
        "compactness": compactness,
    }


def extract_contour(mask: np.ndarray):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None
    return max(contours, key=cv2.contourArea)


def extract_corners_from_contour(
    contour,
    max_corners: int = 40,
    quality: float = 0.01,
    min_dist: float = 15.0,
):
    """
    Run Shi-Tomasi corner detection on an image containing only the contour.
    """
    if contour is None or len(contour) < 10:
        return None

    xs = contour[:, 0, 0]
    ys = contour[:, 0, 1]
    height = int(ys.max()) + 2
    width = int(xs.max()) + 2

    tmp = np.zeros((height, width), dtype=np.uint8)
    cv2.drawContours(tmp, [contour], -1, 255, 1)

    corners = cv2.goodFeaturesToTrack(
        tmp,
        maxCorners=max_corners,
        qualityLevel=quality,
        minDistance=min_dist,
    )
    if corners is None:
        return None

    return corners.reshape(-1, 2)


def draw_features(frame_bgr, contour, corners, region_feats):
    output = frame_bgr.copy()

    if contour is not None:
        cv2.drawContours(output, [contour], -1, (0, 255, 0), 2)

    if corners is not None:
        for x, y in corners:
            cv2.circle(output, (int(x), int(y)), 4, (0, 0, 255), -1)

    if "centroid" in region_feats:
        cx, cy = region_feats["centroid"]
        cv2.circle(output, (int(cx), int(cy)), 6, (255, 0, 0), -1)

    return output


def main():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera (index 0).")

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    pre = dict(
        apply_gamma=False,
        gamma=1.0,
        apply_contrast_stretch=False,
        smooth=True,
        smooth_sigma=1.2,
    )

    seg = dict(
        window_size=31,
        c_value=7,
        invert=False,
        open_ksize=5,
        close_ksize=9,
        min_area=2500,
    )

    show_hist = False
    hist_windows = ["Histogram - Gray (Preprocessed)", "Histogram - Gray (Segmented Only)"]

    while True:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        gray_pre, dbg_view = preprocess_frame(frame, **pre)

        raw_mask = segment_hand_adaptive(
            gray_pre,
            window_size=seg["window_size"],
            c_value=seg["c_value"],
            invert=seg["invert"],
        )
        clean = cleanup_mask(
            raw_mask,
            open_ksize=seg["open_ksize"],
            close_ksize=seg["close_ksize"],
            min_area=seg["min_area"],
        )

        if show_hist:
            cv2.imshow("Histogram - Gray (Preprocessed)", draw_histogram_1ch(gray_pre))
            cv2.imshow("Histogram - Gray (Segmented Only)", draw_histogram_1ch(gray_pre, mask=clean))

        bbox = mask_to_bbox(clean)
        vis_bbox = draw_bbox(dbg_view, bbox)

        region_feats = extract_region_features(clean)
        contour = extract_contour(clean)
        corners = extract_corners_from_contour(contour)
        vis_features = draw_features(dbg_view, contour, corners, region_feats)

        cv2.imshow("Camera (BGR)", dbg_view)
        cv2.imshow("Step 1 - Preprocessed (Gray)", gray_pre)
        cv2.imshow("Step 2 - Raw Mask (Adaptive)", raw_mask)
        cv2.imshow("Step 2 - Clean Mask (Main Component)", clean)
        cv2.imshow("Detection (BBox over Camera)", vis_bbox)
        cv2.imshow("Step 3 - Features", vis_features)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break

        if key == ord("h"):
            show_hist = not show_hist
            if not show_hist:
                safe_destroy_windows(hist_windows)

        if key == ord("s"):
            pre["smooth"] = not pre["smooth"]
        elif key == ord("]"):
            pre["smooth_sigma"] = min(10.0, pre["smooth_sigma"] + 0.2)
        elif key == ord("["):
            pre["smooth_sigma"] = max(0.0, pre["smooth_sigma"] - 0.2)
        elif key == ord("g"):
            pre["apply_gamma"] = not pre["apply_gamma"]
        elif key == ord("c"):
            pre["apply_contrast_stretch"] = not pre["apply_contrast_stretch"]
        elif key == ord("i"):
            seg["invert"] = not seg["invert"]
        elif key == ord("k"):
            seg["window_size"] = min(151, seg["window_size"] + 2)
        elif key == ord("j"):
            seg["window_size"] = max(3, seg["window_size"] - 2)
        elif key == ord("u"):
            seg["c_value"] = min(50, seg["c_value"] + 1)
        elif key == ord("y"):
            seg["c_value"] = max(-50, seg["c_value"] - 1)
        elif key == ord("o"):
            seg["open_ksize"] = min(31, seg["open_ksize"] + 2)
        elif key == ord("l"):
            seg["open_ksize"] = max(0, seg["open_ksize"] - 2)
        elif key == ord("p"):
            seg["close_ksize"] = min(31, seg["close_ksize"] + 2)
        elif key == ord("m"):
            seg["close_ksize"] = max(0, seg["close_ksize"] - 2)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
