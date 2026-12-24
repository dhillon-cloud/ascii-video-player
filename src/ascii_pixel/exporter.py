from pathlib import Path

import cv2


def open_writer(path, fps, size):
    out = Path(path)
    if out.suffix.lower() != ".mp4":
        raise ValueError("Choose an MP4 output file")
    if out.exists():
        raise ValueError(f"Refusing to overwrite {out}")
    if not out.parent.is_dir():
        raise ValueError("Output directory does not exist")
    padded = tuple(x + x % 2 for x in size)
    writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), fps, padded)
    if not writer.isOpened():
        writer.release()
        raise ValueError(f"Cannot write {out}")
    return writer


def write_frame(writer, image):
    h, w = image.shape[:2]
    bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    writer.write(cv2.copyMakeBorder(bgr, 0, h % 2, 0, w % 2, cv2.BORDER_CONSTANT))
