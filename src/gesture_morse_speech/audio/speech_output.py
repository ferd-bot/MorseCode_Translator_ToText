"""Text-to-speech helpers."""

from __future__ import annotations

import pyttsx3


def create_speech_engine(rate: int = 110):
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    return engine


def speak_text(
    message: str,
    *,
    prefix: str = "",
    empty_message: str = "Nothing to say right now",
    rate: int = 110,
    engine=None,
) -> str:
    owns_engine = engine is None
    speaker = engine or create_speech_engine(rate)
    speaker.setProperty("rate", rate)

    if message:
        speaker.stop()
        text_to_speak = f"{prefix}{message}"
    else:
        text_to_speak = empty_message

    speaker.say(text_to_speak)
    speaker.runAndWait()

    if owns_engine:
        try:
            speaker.stop()
        except Exception:
            pass

    return text_to_speak
