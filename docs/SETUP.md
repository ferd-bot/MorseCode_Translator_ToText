# Setup

## Environment

Recommended:

- Python 3.10 or newer
- Windows environment for the most predictable desktop and camera behavior

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Required Runtime Components

- `customtkinter` for the desktop GUI
- `mediapipe`
- `opencv-python`
- `pyttsx3`
- the MediaPipe hand model file at `models/hand_landmarker.task`

## Launch Commands

Desktop application:

```bash
python run_app.py
```

Realtime pipeline directly:

```bash
python run_realtime.py
```

Run unit tests:

```bash
python -m unittest tests.test_encoding
```

## Notes

- If `customtkinter` is missing, GUI imports will fail until dependencies are installed.
- The realtime camera pipeline has been tested mainly on Windows.
- In realtime mode, gesture `5` acts as a space token.
- Holding gesture `0` long enough clears the active sequence.
- Holding digits `1` to `4` repeats the same digit, which helps when entering consecutive equal values.
- The repository uses relative asset and model paths, so it no longer depends on machine-specific absolute paths in the public-facing code.
