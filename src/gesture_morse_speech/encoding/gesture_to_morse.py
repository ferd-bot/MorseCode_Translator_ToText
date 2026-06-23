from gesture_morse_speech.encoding.finger_morse_dictionary import MORSE_CODE_DICT


def validate_gesture_sequence(text):
    unsupported = sorted({letter for letter in text if letter != " " and letter not in MORSE_CODE_DICT})
    if unsupported:
        unsupported_text = ", ".join(unsupported)
        raise ValueError(f"Unsupported gesture digit(s) for Morse conversion: {unsupported_text}")


def encode_gesture_sequence_to_morse(text):
    validate_gesture_sequence(text)
    encrypted_text = ""
    for letter in text:
        if letter != " ":
            encrypted_text = encrypted_text + MORSE_CODE_DICT[letter]
        else:
            encrypted_text += " "
    return encrypted_text


encryptor = encode_gesture_sequence_to_morse
