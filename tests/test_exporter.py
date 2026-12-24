import subprocess
import sys

import cv2
import pytest

from ascii_pixel.exporter import open_writer


def test_existing(tmp_path):
    path = tmp_path / "old.mp4"
    path.write_bytes(b"original")
    with pytest.raises(ValueError):
        open_writer(path, 24, (40, 40))
    assert path.read_bytes() == b"original"


def test_format(tmp_path):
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
