import subprocess
import sys
from unittest.mock import Mock

import cv2
import numpy as np
import pytest

from ascii_video import (
    ASCII_CHARS,
    draw_grid,
    frame_to_ascii,
    open_video,
    open_writer,
    study_video,
)


def test_brightness():
    frame = np.arange(256, dtype=np.uint8)[None, :, None].repeat(3, axis=2)
    ids, colours = frame_to_ascii(frame, np.s_[:, :], 256, 1, 0, 255, True)
    assert ids[0, 0] == 0 and ids[0, -1] == len(ASCII_CHARS) - 1
    assert (np.diff(ids) >= 0).all()
    assert (colours == 255).all()


def test_rgb():
    _, rgb = frame_to_ascii(
        np.array([[[1, 2, 3]]], np.uint8), np.s_[:, :], 1, 1, 0, 255, False
    )
    assert rgb.tolist() == [[[3, 2, 1]]]


def test_grid():
    glyphs = np.array([np.zeros((3, 2)), np.ones((3, 2))])
    out = draw_grid(np.array([[0, 1]]), np.full((1, 2, 3), 173), glyphs)
    assert out.shape == (3, 4, 3)
    assert not out[:, :2].any()
    assert (out[:, 2:] == 173).all()


def test_existing_output_is_preserved(tmp_path):
    path = tmp_path / "old.mp4"
    path.write_bytes(b"original")
    with pytest.raises(ValueError):
        open_writer(path, 24, (40, 40))
    assert path.read_bytes() == b"original"


def test_non_mp4_output_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        open_writer(tmp_path / "bad.txt", 24, (40, 40))


def test_export(tmp_path):
    out = tmp_path / "render.mp4"
    subprocess.run(
        [
            sys.executable,
            "ascii_video.py",
            "--headless",
            "--no-intro",
            "--cols",
            "31",
            "--save",
            str(out),
        ],
        check=True,
        timeout=60,
    )
    cap = cv2.VideoCapture(str(out))
    try:
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT) == 96
        assert cap.get(cv2.CAP_PROP_FPS) == pytest.approx(24)
        assert cap.read()[0]
    finally:
        cap.release()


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


def test_crop_black_bars():
    cap = Mock()
    frame = np.zeros((6, 8, 3), np.uint8)
    frame[1:-1] = 200
    cap.get.return_value = 1
    cap.grab.side_effect = [True, False]
    cap.retrieve.return_value = (True, frame)
    crop, lo, hi = study_video(cap)
    assert frame[crop].shape == (4, 8, 3)
    assert (lo, hi) == (0, 255)
