from gesture_morse_speech.encoding.morse_dictionary import MORSE_CODE_DICT


_MORSE_TO_CHAR = {value: key for key, value in MORSE_CODE_DICT.items()}


def decode_morse_to_text(text, last_valid=""):
    """Decode Morse code into plain text."""
    if text is None:
        return last_valid

    text = text + " "
    morse_code = ""
    plain_text = ""
    space_found = 0

    for character in text:
        if character != " ":
            morse_code += character
            space_found = 0
        else:
            space_found += 1
            if space_found == 2:
                plain_text += " "
            elif morse_code:
                decoded = _MORSE_TO_CHAR.get(morse_code)
                if decoded is not None:
                    plain_text += decoded
                morse_code = ""

    plain_text = plain_text.rstrip()

    if plain_text.strip() == "":
        return last_valid

    return plain_text


decryptor = decode_morse_to_text
