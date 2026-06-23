from __future__ import annotations

import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from gesture_morse_speech.encoding.finger_morse_dictionary import MORSE_CODE_DICT as FINGER_MORSE_DICT
from gesture_morse_speech.encoding.gesture_code_mapper import get_finger_number_code
from gesture_morse_speech.encoding.gesture_to_morse import encode_gesture_sequence_to_morse
from gesture_morse_speech.encoding.morse_dictionary import MORSE_CODE_DICT as MORSE_DICT
from gesture_morse_speech.encoding.morse_to_text import decode_morse_to_text
from gesture_morse_speech.encoding.text_to_morse import encode_text_to_morse


class EncodingTests(unittest.TestCase):
    def test_text_to_morse_simple_text(self):
        self.assertEqual(encode_text_to_morse("AB"), "...- -... ")

    def test_text_to_morse_unsupported_character_raises(self):
        with self.assertRaises(ValueError):
            encode_text_to_morse("A@")

    def test_morse_to_text_simple_text(self):
        self.assertEqual(decode_morse_to_text("...- -... "), "AB")

    def test_morse_to_text_returns_last_valid_when_empty(self):
        self.assertEqual(decode_morse_to_text(" ", last_valid="HELLO"), "HELLO")

    def test_gesture_to_morse_simple_sequence(self):
        self.assertEqual(encode_gesture_sequence_to_morse("12340"), "..........-")

    def test_gesture_to_morse_unsupported_digit_raises(self):
        with self.assertRaises(ValueError):
            encode_gesture_sequence_to_morse("6")

    def test_gesture_code_mapper_single_letter(self):
        self.assertEqual(get_finger_number_code("E"), "1")

    def test_gesture_code_mapper_two_dots_collapse_to_two(self):
        self.assertEqual(get_finger_number_code("I"), "2")


class DictionaryValidationTests(unittest.TestCase):
    def test_morse_dictionary_has_no_empty_keys_or_values(self):
        self.assertTrue(all(key for key in MORSE_DICT.keys()))
        self.assertTrue(all(value for value in MORSE_DICT.values()))

    def test_morse_dictionary_values_are_unique_for_reverse_decoding(self):
        self.assertEqual(len(MORSE_DICT.values()), len(set(MORSE_DICT.values())))

    def test_finger_dictionary_has_expected_keys(self):
        self.assertEqual(set(FINGER_MORSE_DICT.keys()), {"0", "1", "2", "3", "4", "5"})

    def test_finger_dictionary_has_no_empty_values(self):
        self.assertTrue(all(value is not None for value in FINGER_MORSE_DICT.values()))


if __name__ == "__main__":
    unittest.main()
