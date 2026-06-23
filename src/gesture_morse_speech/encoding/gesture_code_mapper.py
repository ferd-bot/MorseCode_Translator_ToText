from gesture_morse_speech.encoding.finger_morse_dictionary import MORSE_CODE_DICT
from gesture_morse_speech.encoding.text_to_morse import encryptor as encode_text_to_morse


def get_finger_number_code(plain_text):
    text_morse_code = encode_text_to_morse(plain_text.upper())

    key_list = list(MORSE_CODE_DICT.keys())
    val_list = list(MORSE_CODE_DICT.values())

    code_number_fingers = ""

    for letter in text_morse_code:
        code_number_fingers = code_number_fingers + key_list[val_list.index(letter)]

    print("FINGERS NUMBER CODE : " + code_number_fingers)

    if not code_number_fingers:
        print("FINGERS NUMBER CODE FINAL : ")
        return ""

    result = ""
    current_digit = code_number_fingers[0]
    current_sum = 0

    for digit in code_number_fingers:
        if digit != current_digit:
            result += str(current_sum)
            current_digit = digit
            current_sum = int(digit)
        else:
            current_sum += int(digit)

    result += str(current_sum)

    print("FINGERS NUMBER CODE FINAL : " + result[:-1])
    return result[:-1]


get_code_fingerN = get_finger_number_code
