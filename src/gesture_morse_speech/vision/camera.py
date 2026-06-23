from __future__ import annotations

import platform

import cv2

from gesture_morse_speech.config.settings import (
    CAMERA_HEIGHT,
    CAMERA_INDEX,
    CAMERA_WIDTH,
    PREFER_DIRECTSHOW_ON_WINDOWS,
)


def _preferred_windows_backend():
    if platform.system() == "Windows" and PREFER_DIRECTSHOW_ON_WINDOWS:
        return cv2.CAP_DSHOW
    return None


def open_camera(camera_index: int = CAMERA_INDEX):
    preferred_backend = _preferred_windows_backend()

    if preferred_backend is not None:
        capture = cv2.VideoCapture(camera_index, preferred_backend)
        if capture.isOpened():
            configure_camera(capture)
            return capture
        capture.release()

    capture = cv2.VideoCapture(camera_index)
    configure_camera(capture)
    return capture


def configure_camera(capture, width: int = CAMERA_WIDTH, height: int = CAMERA_HEIGHT) -> None:
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)


def read_camera_frame(capture):
    return capture.read()


def release_camera(capture) -> None:
    if capture is not None:
        capture.release()
