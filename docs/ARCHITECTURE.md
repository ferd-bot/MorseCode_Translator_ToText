# Architecture

## Overview

The project is organized around a realtime gesture pipeline plus a desktop GUI:

1. `gui/` starts the splash screen and dashboard application.
2. `vision/` manages camera input, MediaPipe hand landmarks, finger counting, and runtime orchestration.
3. `encoding/` converts text to Morse, gesture digits to Morse, and Morse back to text.
4. `audio/` plays the decoded text with text-to-speech.
5. `config/` centralizes paths and runtime settings.

## Runtime Flow

`run_app.py`
-> `gesture_morse_speech.app.main`
-> `gesture_morse_speech.gui.loading_screen`
-> `gesture_morse_speech.gui.main_window`
-> `gesture_morse_speech.vision.gesture_runtime`

Direct realtime entrypoint:

`run_realtime.py`
-> `gesture_morse_speech.vision.gesture_runtime`

## Vision Modules

- `camera.py`
  - Opens the webcam.
  - Applies a Windows DirectShow preference when available.
  - Falls back to the default OpenCV backend.

- `hand_landmarks.py`
  - Builds the MediaPipe HandLandmarker.
  - Runs detection on each frame.
  - Extracts landmarks and handedness.
  - Draws annotations on the frame.

- `finger_counter.py`
  - Counts raised fingers from hand landmarks.
  - Applies small smoothing helpers.

- `gesture_runtime.py`
  - Orchestrates the realtime loop.
  - Maintains gesture sequence state.
  - Commits a gesture after a short stability window.
  - Treats gesture `5` as a space token in the realtime input stream.
  - Clears the current sequence when gesture `0` is held long enough.
  - Supports repeated digits `1` to `4` by hold-to-repeat timing.
  - Converts finger counts into Morse and decoded text.
  - Triggers speech output and user hotkeys.

## Encoding Modules

- `morse_dictionary.py`
  - Morse mapping currently used by the project.

- `finger_morse_dictionary.py`
  - Maps gesture digits to Morse tokens.

- `text_to_morse.py`
  - Encodes plain text to the current Morse representation.

- `morse_to_text.py`
  - Decodes the current Morse representation back to text.

- `gesture_to_morse.py`
  - Converts recognized gesture digits into Morse.

- `gesture_code_mapper.py`
  - Converts plain text into the compact finger-number representation used by the GUI preview.

## Notes

- The desktop GUI focuses on message preview, output inspection, and runtime launch.
- The runtime behavior is intentionally simple and gesture-based rather than language-based.
- The current refactoring primarily improves structure, path handling, and testability.
