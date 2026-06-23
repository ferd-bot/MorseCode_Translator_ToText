from __future__ import annotations


def count_fingers(landmarks, handedness_name: str) -> int:
    fingers = 0

    if handedness_name.lower() == "right":
        fingers += 1 if landmarks[4].x > landmarks[3].x else 0
    else:
        fingers += 1 if landmarks[4].x < landmarks[3].x else 0

    for tip, pip in [(8, 6), (12, 10), (16, 14), (20, 18)]:
        fingers += 1 if landmarks[tip].y < landmarks[pip].y else 0

    return int(max(0, min(5, fingers)))


def median_int(values):
    if not values:
        return None
    sorted_values = sorted(values)
    return sorted_values[len(sorted_values) // 2]


def smooth_finger_count(recent_counts, new_count: int, window_size: int):
    recent_counts.append(new_count)
    recent_counts = recent_counts[-window_size:]
    return median_int(recent_counts), recent_counts
