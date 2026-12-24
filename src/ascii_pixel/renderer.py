import numpy as np
import pygame

from .config import ASCII_CHARS


def make_glyphs(font_size):
    """Draw each character once. Result: glyphs[char, y, x] from 0.0 to 1.0."""
    font = pygame.font.SysFont(
        "couriernew,consolas,menlo,dejavusansmono", font_size, bold=True
    )
    w, h = font.size("A")
    glyphs = np.zeros((len(ASCII_CHARS), h, w), np.float32)
    for i, char in enumerate(ASCII_CHARS):
        cell = pygame.Surface((w, h))
        cell.blit(font.render(char, True, (255, 255, 255)), (0, 0))
        # pygame arrays are [x, y], so swap to [y, x]
        glyphs[i] = pygame.surfarray.array3d(cell)[:, :, 0].T / 255
    return glyphs


def draw_grid(chars, colours, glyphs):
    """Build the whole picture at once (much faster than one blit per char)."""
    rows, cols = chars.shape
    _, h, w = glyphs.shape
    shape = glyphs[chars]  # rows, cols, h, w
    image = shape[..., None] * colours[:, :, None, None, :]
    image = image.transpose(0, 2, 1, 3, 4)  # rows, h, cols, w, 3
    return image.reshape(rows * h, cols * w, 3).astype(np.uint8)


def draw_intro(chars, colours, glyphs, start_x, start_y, t):
    """t = 0: characters scattered.  t = 1: every character is in its cell."""
    rows, cols = chars.shape
    _, h, w = glyphs.shape
    t = t * t * (3 - 2 * t)  # slow - fast - slow
    row, col = np.nonzero(chars)  # skip the spaces
    x = (start_x[row, col] * (1 - t) + col * w * t).astype(int)
    y = (start_y[row, col] * (1 - t) + row * h * t).astype(int)

    shape = glyphs[chars[row, col]]
    n, gy, gx = np.nonzero(shape > 0.2)  # the lit pixels
    image = np.zeros((rows * h, cols * w, 3), np.uint8)
    light = shape[n, gy, gx][:, None]
    image[y[n] + gy, x[n] + gx] = light * colours[row[n], col[n]]
    return image
