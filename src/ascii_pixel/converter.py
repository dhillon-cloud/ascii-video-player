import cv2
import numpy as np

from .config import ASCII_CHARS


def frame_to_ascii(frame, crop, cols, rows, lo, hi, white):
    """Return the character number and the RGB colour of every cell."""
    small = cv2.resize(frame[crop], (cols, rows), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    level = np.clip((gray - lo) / (hi - lo), 0, 1)
    chars = (level * (len(ASCII_CHARS) - 1)).astype(int)
    if white:
        colours = np.full((rows, cols, 3), 255, np.uint8)
    else:
        colours = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    return chars, colours
