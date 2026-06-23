from __future__ import annotations

import cv2
import mediapipe as mp

from gesture_morse_speech.config.paths import HAND_LANDMARKER_MODEL_PATH
from gesture_morse_speech.config.settings import DRAW_CONNECTIONS, DRAW_LANDMARKS, NUM_HANDS


HAND_CONNECTIONS = [
    (0, 1),
    (1, 5),
    (5, 9),
    (9, 13),
    (13, 17),
    (0, 17),
    (1, 2),
    (2, 3),
    (3, 4),
    (5, 6),
    (6, 7),
    (7, 8),
    (9, 10),
    (10, 11),
    (11, 12),
    (13, 14),
    (14, 15),
    (15, 16),
    (17, 18),
    (18, 19),
    (19, 20),
]

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode


def build_hand_landmarker_options():
    return HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(HAND_LANDMARKER_MODEL_PATH)),
        running_mode=VisionRunningMode.VIDEO,
        num_hands=NUM_HANDS,
        min_hand_detection_confidence=0.6,
        min_hand_presence_confidence=0.6,
        min_tracking_confidence=0.6,
    )


def create_hand_landmarker():
    return HandLandmarker.create_from_options(build_hand_landmarker_options())


def detect_hand_landmarks(landmarker, frame_bgr, timestamp_ms: int):
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    return landmarker.detect_for_video(mp_image, timestamp_ms)


def get_primary_hand_landmarks(result):
    if result.hand_landmarks:
        return result.hand_landmarks[0]
    return None


def get_primary_handedness_name(result):
    if result.handedness and result.handedness[0]:
        return result.handedness[0][0].category_name
    return None


def draw_hand_annotations(frame_bgr, landmarks) -> None:
    if landmarks is None:
        return

    frame_height, frame_width = frame_bgr.shape[:2]

    if DRAW_LANDMARKS:
        for landmark in landmarks:
            center_x = int(landmark.x * frame_width)
            center_y = int(landmark.y * frame_height)
            cv2.circle(frame_bgr, (center_x, center_y), 4, (0, 0, 255), -1)

    if DRAW_CONNECTIONS:
        for first_index, second_index in HAND_CONNECTIONS:
            first_x = int(landmarks[first_index].x * frame_width)
            first_y = int(landmarks[first_index].y * frame_height)
            second_x = int(landmarks[second_index].x * frame_width)
            second_y = int(landmarks[second_index].y * frame_height)
            cv2.line(frame_bgr, (first_x, first_y), (second_x, second_y), (0, 255, 0), 2)
