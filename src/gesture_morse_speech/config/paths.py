"""Project-relative filesystem paths."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_ROOT = PROJECT_ROOT / "src"
ASSETS_DIR = PROJECT_ROOT / "assets"
GUI_ASSETS_DIR = ASSETS_DIR / "gui"
FINGER_OVERLAYS_DIR = ASSETS_DIR / "finger_overlays"
MODELS_DIR = PROJECT_ROOT / "models"
HAND_LANDMARKER_MODEL_PATH = MODELS_DIR / "hand_landmarker.task"
