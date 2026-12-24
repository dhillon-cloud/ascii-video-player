import numpy as np

from ascii_pixel.config import ASCII_CHARS
from ascii_pixel.converter import frame_to_ascii
from ascii_pixel.renderer import draw_grid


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
