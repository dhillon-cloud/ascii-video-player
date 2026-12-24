import cv2
import numpy as np


def open_video(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        cap.release()
        raise ValueError(f"Cannot open video {path}")
    return cap


def study_video(cap):
    """Look at sample frames to find the black bars and the contrast range."""
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, total // 30)
    samples = []
    n = 0
    while len(samples) < 40 and cap.grab():
        if n % step == 0:
            ok, frame = cap.retrieve()
            if ok:
                samples.append(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        n += 1
    if not samples:
        raise ValueError("Error: no frames found in video!")

    # Rows and columns that stay dark on average are black bars
    samples = np.stack(samples)
    average = samples.mean(axis=0)
    ys = np.where(average.mean(axis=1) > 16)[0]
    xs = np.where(average.mean(axis=0) > 16)[0]
    if len(ys) and len(xs):
        crop = (slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1))
    else:
        crop = (slice(None), slice(None))

    # One range for the whole video, so the picture does not flicker
    lo, hi = np.percentile(samples[(slice(None),) + crop], (5, 95))
    if hi <= lo:
        return crop, 0, 255
    return crop, lo, hi
