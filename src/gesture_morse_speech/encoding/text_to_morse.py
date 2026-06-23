from gesture_morse_speech.encoding.morse_dictionary import MORSE_CODE_DICT


def validate_text_characters(text):
    unsupported = sorted({letter for letter in text if letter != " " and letter not in MORSE_CODE_DICT})
    if unsupported:
        unsupported_text = ", ".join(unsupported)
        raise ValueError(f"Unsupported character(s) for Morse encoding: {unsupported_text}")


def encode_text_to_morse(text):
    validate_text_characters(text)
    encrypted_text = ""
    for letter in text:
        if letter != " ":
            encrypted_text = encrypted_text + MORSE_CODE_DICT[letter] + " "
        else:
            encrypted_text += " "
    print("The morse code is : ", encrypted_text)
    return encrypted_text


encryptor = encode_text_to_morse
