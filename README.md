# MediaPipe Hand-Gesture to Speech Pipeline

Academic Computer Vision project for real-time hand gesture recognition, finger counting, Morse encoding, text decoding, and speech output in a smart-glasses-inspired interaction scenario.

## Demo Preview

![Dashboard preview](assets/gui/hero_dashboard.png)

## Project Overview

This project combines hand tracking, gesture interpretation, Morse-based encoding, text decoding, and speech output inside a compact desktop prototype built in Python.

## Pipeline

`Camera -> MediaPipe Hands -> Finger Counting -> Morse Encoding -> Text Decoding -> Speech Output`

## Features

- Real-time hand tracking with MediaPipe Hands
- Finger-count-based gesture interpretation
- Morse encoding and text decoding pipeline
- Speech output through text-to-speech
- Desktop GUI for preview and runtime launch
- Relative asset and model loading for easier portability

## Realtime Gesture Rules

The realtime runtime includes a few interaction rules beyond simple finger counting:

- A stable gesture is committed after roughly `250 ms`.
- Gesture `5` is interpreted as a space in the realtime sequence.
- Holding gesture `0` for about `2.5 seconds` clears the current sequence and decoded sentence.
- Holding digits `1`, `2`, `3`, or `4` repeats the same digit after about `1.5 seconds`, then keeps repeating at the configured interval. This makes repeated digits possible without lowering the hand between each input.

## Tech Stack

- Python
- OpenCV
- MediaPipe
- Pillow
- customtkinter
- pyttsx3
- Computer Vision

## Project Structure

```text
gesture-morse-speech/
|-- assets/
|-- docs/
|-- experiments/
|-- media/
|   |-- slides/
|   `-- videos/
|-- models/
|-- src/
|   `-- gesture_morse_speech/
|       |-- app/
|       |-- audio/
|       |-- config/
|       |-- encoding/
|       |-- gui/
|       |-- utils/
|       `-- vision/
|-- tests/
|-- README.md
|-- requirements.txt
|-- run_app.py
`-- run_realtime.py
```

## Environment Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run Commands

Desktop application:

```bash
python run_app.py
```

Realtime pipeline directly:

```bash
python run_realtime.py
```

Unit tests:

```bash
python -m unittest tests.test_encoding
```

## Academic Prototype

This repository is structured as an academic prototype and portfolio-ready codebase. The focus is on clarity of pipeline, modularity, and reproducibility of the current project behavior.

## Not a Full Sign-Language Translator

This project does **not** implement full sign-language recognition or linguistic translation. Its interaction layer is simplified and based on finger-count patterns that are mapped into a Morse-like intermediate representation.

## Privacy / Face Anonymization

For presentation material and visual assets, faces were anonymized using adaptive Gaussian blur proportional to face size. The configuration used was `blur_ratio = 0.35`, with a minimum kernel size of `45x45` and effective kernels ranging from `45x45` up to `159x159`, depending on face dimensions. This avoids a fixed blur size and provides more visually consistent anonymization across images.

## Media Placement

Recommended locations for project materials:

- videos: `media/videos/`
- PowerPoint slides: `media/slides/`

## YouTube Demo

- Demo video: [https://youtu.be/aonUtd7KMhQ?si=GLZkGS5FR3CsJ0ZU](https://youtu.be/aonUtd7KMhQ?si=GLZkGS5FR3CsJ0ZU)

## Limitations

- This is **not** a full sign-language translation system.
- It is an academic, gesture-based prototype.
- The gesture-to-Morse mapping is simplified.
- Robustness depends on lighting, camera placement, and hand visibility.
- The current Morse mapping used by the project is not fully aligned with standard Morse code for several symbols. See [docs/MORSE_MAPPING.md](docs/MORSE_MAPPING.md).

## Documentation

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/MORSE_MAPPING.md](docs/MORSE_MAPPING.md)
- [docs/PRIVACY.md](docs/PRIVACY.md)
- [docs/SETUP.md](docs/SETUP.md)
- [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md)
