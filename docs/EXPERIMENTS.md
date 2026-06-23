# Classic CV Experiments

This project keeps two interactive classic computer vision demos inside `experiments/`.

They are course-oriented exploratory scripts used to demonstrate thresholding, region selection, skin segmentation, contour analysis, convex hull / convexity defects, and manual parameter tuning. They are **not** the final MediaPipe-based runtime used by the main application.

## Available scripts

### `experiments/01_adaptive_threshold_segmentation_demo.py`

This script demonstrates a grayscale-first segmentation pipeline based on:

- grayscale preprocessing;
- optional gamma and contrast normalization;
- optional Gaussian smoothing;
- adaptive thresholding;
- morphological cleanup;
- dominant connected-component selection;
- contour, centroid, and Shi-Tomasi corner visualization.

From a Computer Vision perspective, it is useful to show how a hand-like region can be segmented without color modeling, and how the resulting binary mask can be inspected through classic shape features.

### `experiments/02_ycrcb_classic_finger_counter_demo.py`

This script demonstrates a YCrCb skin-segmentation pipeline combined with classic finger counting:

- camera capture;
- optional frame preprocessing;
- ROI selection;
- YCrCb skin masking;
- morphological cleanup;
- best connected-component selection through shape scoring;
- hand bounding box visualization;
- finger counting based on convex hull and convexity defects;
- ROI debug rendering with contour, hull, and accepted defects;
- histogram windows for gray / Cr / Cb inspection;
- overlay image display for the detected finger count.

From a Computer Vision perspective, it is the more complete classic-CV demo in the repository. It shows how pixel-based segmentation and region-based selection can be combined before estimating the number of visible fingers.

## How to run

Run the scripts from the project root:

```bash
python experiments/01_adaptive_threshold_segmentation_demo.py
python experiments/02_ycrcb_classic_finger_counter_demo.py
```

## Keyboard controls

### Demo 01: adaptive threshold segmentation

- `q` or `Esc`: quit
- `h`: toggle histogram windows
- `s`: toggle Gaussian smoothing
- `[` / `]`: decrease / increase smoothing sigma
- `g`: toggle gamma correction
- `c`: toggle contrast stretching
- `i`: toggle binary inversion
- `j` / `k`: decrease / increase adaptive-threshold window size
- `y` / `u`: decrease / increase adaptive-threshold `C`
- `l` / `o`: decrease / increase opening kernel size
- `m` / `p`: decrease / increase closing kernel size

### Demo 02: YCrCb classic finger counter

- `q` or `Esc`: quit
- `h`: toggle histogram windows
- `1`: ROI = bottom half
- `2`: ROI = left half
- `3`: ROI = full frame
- `l` / `o`: decrease / increase opening kernel size
- `m` / `p`: decrease / increase closing kernel size
- `a` / `s`: decrease / increase `Cr min`
- `d` / `f`: decrease / increase `Cr max`
- `z` / `x`: decrease / increase `Cb min`
- `c` / `v`: decrease / increase `Cb max`

## Important functions

### Demo 01

- `preprocess_frame(...)`: prepares the frame for grayscale thresholding.
- `segment_hand_adaptive(...)`: computes the adaptive-threshold mask.
- `cleanup_mask(...)`: removes small blobs and keeps the main component.
- `extract_region_features(...)`: computes area, centroid, perimeter, and compactness.
- `extract_corners_from_contour(...)`: runs Shi-Tomasi corner detection on the contour image.
- `draw_features(...)`: overlays contour, centroid, and detected corners.

### Demo 02

- `imread_unicode(...)`: loads overlay images robustly on Unicode Windows paths.
- `load_overlays_by_digit(...)`: maps overlay files to the detected finger count.
- `select_roi(...)`: applies ROI presets before skin segmentation.
- `skin_mask_ycrcb(...)`: builds a skin mask using YCrCb thresholds.
- `cleanup_mask(...)`: applies morphological opening and closing.
- `best_component_by_score(...)`: picks the most hand-like connected component.
- `count_fingers_from_contour(...)`: estimates the finger count from convexity defects.
- `draw_hand_debug(...)`: shows contour, hull, and accepted defects in ROI coordinates.
- `show_histograms(...)`: displays gray / Cr / Cb histograms for debugging and teaching.

## Notes

- These scripts are intended for experimentation, debugging, and classroom demonstration.
- They keep interactive parameter tuning on purpose.
- They do **not** replace the final MediaPipe-based runtime contained in the main application entrypoints.
