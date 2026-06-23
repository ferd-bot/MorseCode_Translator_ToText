from __future__ import annotations

import time
from dataclasses import dataclass

import cv2

from gesture_morse_speech.audio.speech_output import create_speech_engine, speak_text
from gesture_morse_speech.config.paths import FINGER_OVERLAYS_DIR
from gesture_morse_speech.config.settings import (
    DEBUG_PRINT,
    DEBUG_PRINT_PERIOD,
    DEFAULT_SPEECH_RATE,
    MAX_SEQUENCE_LENGTH,
    POST_RESET_COOLDOWN_SECONDS,
    REPEAT_DELAY_MS,
    REPEAT_RATE_MS,
    RESET0_HOLD_MS,
    SMOOTH_WINDOW,
    STABLE_MS,
)
from gesture_morse_speech.encoding.gesture_to_morse import encryptor as encode_gesture_sequence_to_morse
from gesture_morse_speech.encoding.morse_to_text import decryptor as decode_morse_to_text
from gesture_morse_speech.vision.camera import open_camera, read_camera_frame, release_camera
from gesture_morse_speech.vision.finger_counter import count_fingers, smooth_finger_count
from gesture_morse_speech.vision.hand_landmarks import (
    create_hand_landmarker,
    detect_hand_landmarks,
    draw_hand_annotations,
    get_primary_handedness_name,
    get_primary_hand_landmarks,
)


def load_overlay_images():
    overlay_list = []
    for image_path in sorted(FINGER_OVERLAYS_DIR.iterdir()):
        if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
            continue
        image = cv2.imread(str(image_path))
        if image is not None:
            overlay_list.append(image)
    return overlay_list


def draw_status_text(frame_bgr, landmark_debug, sequence_digits: str, text_message_final: str, fps: int):
    cv2.putText(
        frame_bgr,
        f"count: {landmark_debug['count']}",
        (10, 40),
        cv2.FONT_HERSHEY_PLAIN,
        2,
        (0, 255, 255),
        2,
    )
    cv2.putText(
        frame_bgr,
        f"hand: {landmark_debug['handedness']}",
        (10, 70),
        cv2.FONT_HERSHEY_PLAIN,
        1.6,
        (0, 255, 255),
        2,
    )
    cv2.putText(
        frame_bgr,
        f"reason: {landmark_debug['reason']}",
        (10, 100),
        cv2.FONT_HERSHEY_PLAIN,
        1.6,
        (0, 255, 255),
        2,
    )
    cv2.putText(
        frame_bgr,
        f"seq: {sequence_digits[-40:]}",
        (10, 470),
        cv2.FONT_HERSHEY_PLAIN,
        1.4,
        (255, 255, 0),
        2,
    )
    cv2.putText(
        frame_bgr,
        str(text_message_final),
        (130, 450),
        cv2.FONT_HERSHEY_PLAIN,
        3,
        (0, 255, 0),
        4,
    )
    cv2.putText(
        frame_bgr,
        f"FPS: {fps}",
        (520, 40),
        cv2.FONT_HERSHEY_PLAIN,
        2,
        (255, 0, 0),
        3,
    )


def draw_count_overlay(frame_bgr, overlay_list, total_fingers: int):
    if not overlay_list:
        return

    index = min(max(total_fingers - 1, 0), len(overlay_list) - 1)
    overlay_image = overlay_list[index]
    overlay_height, overlay_width, _ = overlay_image.shape
    frame_bgr[0:overlay_height, 0:overlay_width] = overlay_image
    cv2.rectangle(frame_bgr, (1, 200), (90, 260), (0, 255, 0), cv2.FILLED)
    cv2.putText(
        frame_bgr,
        str(total_fingers),
        (30, 250),
        cv2.FONT_HERSHEY_PLAIN,
        3,
        (255, 0, 0),
        5,
    )


@dataclass
class GestureSequenceState:
    sequence_digits: str = ""
    text_message_final: str = ""
    last_raw: int | None = None
    stable_since: float = 0.0
    last_committed: int | None = None
    sequence_changed: bool = False
    reset0_fired: bool = False
    ignore_input_until: float = 0.0
    repeat_next_time: float = 0.0
    repeat_active_digit: int | None = None

    def clear(self) -> None:
        self.sequence_digits = ""
        self.text_message_final = ""
        self.last_raw = None
        self.last_committed = None
        self.stable_since = 0.0
        self.sequence_changed = False
        self.reset0_fired = False
        self.ignore_input_until = 0.0
        self.repeat_active_digit = None
        self.repeat_next_time = 0.0

    def update_from_count(self, total_fingers: int, now: float) -> None:
        if self.last_raw is None or total_fingers != self.last_raw:
            self.last_raw = total_fingers
            self.stable_since = now
            self.repeat_active_digit = None
            self.repeat_next_time = 0.0
            if total_fingers != 0:
                self.reset0_fired = False
            return

        stable_ms = (now - self.stable_since) * 1000.0
        if stable_ms < STABLE_MS:
            return

        if total_fingers == 0 and stable_ms >= RESET0_HOLD_MS and not self.reset0_fired:
            self.sequence_digits = ""
            self.text_message_final = ""
            self.last_raw = None
            self.last_committed = None
            self.stable_since = now
            self.sequence_changed = False
            self.repeat_active_digit = None
            self.repeat_next_time = 0.0
            self.ignore_input_until = now + POST_RESET_COOLDOWN_SECONDS
            self.reset0_fired = True
            return

        if total_fingers != 0:
            self.reset0_fired = False

        if now < self.ignore_input_until:
            self.last_committed = total_fingers
            return

        is_repeatable_digit = total_fingers in (1, 2, 3, 4)

        if self.last_committed != total_fingers:
            self._commit_digit(total_fingers, now, is_repeatable_digit)
        elif is_repeatable_digit and self.repeat_active_digit == total_fingers and now >= self.repeat_next_time:
            self.sequence_digits += str(total_fingers)
            self.sequence_changed = True
            self.repeat_next_time = now + (REPEAT_RATE_MS / 1000.0)

        if len(self.sequence_digits) > MAX_SEQUENCE_LENGTH:
            self.sequence_digits = self.sequence_digits[-MAX_SEQUENCE_LENGTH:]

    def _commit_digit(self, total_fingers: int, now: float, is_repeatable_digit: bool) -> None:
        if total_fingers == 5:
            self.sequence_digits += "5"
            self.repeat_active_digit = None
            self.repeat_next_time = 0.0
        elif total_fingers == 0:
            self.sequence_digits += "0"
            self.repeat_active_digit = None
            self.repeat_next_time = 0.0
        else:
            self.sequence_digits += str(total_fingers)
            if is_repeatable_digit:
                self.repeat_active_digit = total_fingers
                self.repeat_next_time = now + (REPEAT_DELAY_MS / 1000.0)
            else:
                self.repeat_active_digit = None
                self.repeat_next_time = 0.0

        self.last_committed = total_fingers
        self.sequence_changed = True

    def refresh_decoded_text(self) -> None:
        if self.sequence_changed:
            self.sequence_changed = False
            morse_code_finger = encode_gesture_sequence_to_morse(self.sequence_digits)
            self.text_message_final = decode_morse_to_text(
                morse_code_finger,
                last_valid=self.text_message_final,
            )


def run_gesture_runtime():
    capture = open_camera()
    overlay_list = load_overlay_images()
    engine = create_speech_engine(DEFAULT_SPEECH_RATE)

    previous_time = 0.0
    previous_debug = None
    last_print_time = 0.0
    recent_counts = []
    next_action = "quit"
    state = GestureSequenceState()

    with create_hand_landmarker() as landmarker:
        while True:
            success, frame_bgr = read_camera_frame(capture)
            if not success or frame_bgr is None:
                print("Camera frame unavailable")
                break

            timestamp_ms = int(time.time() * 1000)
            result = detect_hand_landmarks(landmarker, frame_bgr, timestamp_ms)

            landmark_debug = {"count": None, "handedness": None, "reason": "no_hand"}
            landmarks = get_primary_hand_landmarks(result)
            handedness_name = get_primary_handedness_name(result)

            if landmarks is not None:
                draw_hand_annotations(frame_bgr, landmarks)
                landmark_debug["handedness"] = handedness_name or "Unknown"
                landmark_debug["reason"] = "ok"

                count = count_fingers(landmarks, handedness_name or "Right")
                if SMOOTH_WINDOW and SMOOTH_WINDOW > 1:
                    count, recent_counts = smooth_finger_count(recent_counts, count, SMOOTH_WINDOW)

                landmark_debug["count"] = int(count)

            now = time.time()
            if DEBUG_PRINT and (now - last_print_time) >= DEBUG_PRINT_PERIOD:
                last_print_time = now
                if landmark_debug != previous_debug:
                    previous_debug = dict(landmark_debug)
                    print("mp:", landmark_debug)

            if landmark_debug["count"] is not None:
                total_fingers = int(landmark_debug["count"])
                draw_count_overlay(frame_bgr, overlay_list, total_fingers)
                state.update_from_count(total_fingers, now)
                state.refresh_decoded_text()

            current_time = time.time()
            fps = int(1.0 / max(current_time - previous_time, 1e-6))
            previous_time = current_time

            draw_status_text(
                frame_bgr,
                landmark_debug,
                state.sequence_digits,
                state.text_message_final,
                fps,
            )

            cv2.imshow("Image", frame_bgr)
            key = cv2.waitKey(10) & 0xFF

            if key == ord("q"):
                print("Close App")
                next_action = "quit"
                break

            if key == ord("s"):
                try:
                    speak_text(
                        str(state.text_message_final),
                        prefix="Your Message is ",
                        empty_message="Nothing to say right now",
                        rate=DEFAULT_SPEECH_RATE,
                        engine=engine,
                    )
                except Exception as exc:
                    print("TTS error:", exc)

            if key == ord("c"):
                state.clear()
                print("Buffer cleared")

            if key == ord("d"):
                print("Go Home")
                next_action = "home"
                break

            if key == ord("f"):
                print("reload capture")
                next_action = "reload"
                break

    release_camera(capture)
    cv2.destroyAllWindows()
    return next_action


def main() -> None:
    action = "reload"
    while action == "reload":
        action = run_gesture_runtime()


if __name__ == "__main__":
    main()
