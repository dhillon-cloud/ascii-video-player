from unittest.mock import Mock

import cv2
import numpy as np
import pytest

from ascii_pixel.video import open_video, study_video


def test_missing(tmp_path):
    with pytest.raises(ValueError):
        open_video(tmp_path / "missing.mp4")


def test_sample():
    cap = open_video("assets/sample.mp4")
    try:
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT) == 96
        _, lo, hi = study_video(cap)
        assert hi > lo
    finally:
        cap.release()


def test_bars():
    cap = Mock()
    frame = np.zeros((6, 8, 3), np.uint8)
    frame[1:-1] = 200
    cap.get.return_value = 1
    cap.grab.side_effect = [True, False]
    cap.retrieve.return_value = (True, frame)
    crop, lo, hi = study_video(cap)
    assert frame[crop].shape == (4, 8, 3)
    assert (lo, hi) == (0, 255)
