"""Convenience launcher for the realtime gesture pipeline."""

from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent
SRC_ROOT = REPO_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from gesture_morse_speech.vision.gesture_runtime import main


if __name__ == "__main__":
    main()
