"""Play a video as coloured ASCII or export a silent MP4."""

import argparse
from pathlib import Path

import cv2
import numpy as np
import pygame

ASCII_CHARS = " .:-=+*#%@"  # dark -> bright
INTRO_SECONDS = 2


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
        raise ValueError("No decodable frames")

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
    """Compose the RGB frame from cached glyph masks."""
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


def controls(paused):
    restart = False
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            return paused, False, False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                return paused, False, False
            if e.key == pygame.K_SPACE:
                paused = not paused
            if e.key == pygame.K_r:
                restart = True
    return paused, restart, True


def read_args():
    p = argparse.ArgumentParser(description="Play a video as ASCII art")
    p.add_argument(
        "video",
        nargs="?",
        default=str(Path(__file__).resolve().parent / "assets" / "sample.mp4"),
    )
    p.add_argument("--cols", type=int, default=140, help="characters per row")
    p.add_argument(
        "--font-size", type=int, default=10, help="font size in pixels (4–40)"
    )
    p.add_argument("--white", action="store_true", help="white instead of colour")
    p.add_argument("--no-intro", action="store_true", help="skip the flying intro")
    p.add_argument("--loop", action="store_true", help="repeat until ESC")
    p.add_argument("--save", metavar="OUT.mp4", help="also record to a video file")
    p.add_argument(
        "--headless", action="store_true", help="export without a playback window"
    )
    args = p.parse_args()
    if args.headless and (not args.save or args.loop):
        p.error("--headless requires --save without --loop")
    if not 10 <= args.cols <= 400:
        p.error("--cols must be between 10 and 400")
    if not 4 <= args.font_size <= 40:
        p.error("--font-size must be between 4 and 40")
    return args


def main():
    args = read_args()
    cap = writer = None
    try:
        cap = open_video(args.video)
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not 1 <= fps <= 120:
            fps = 30
        crop, lo, hi = study_video(cap)
        cap.release()
        cap = open_video(args.video)
        ok, frame = cap.read()
        if not ok:
            raise ValueError("No decodable frames")
        pygame.font.init()
        glyphs = make_glyphs(args.font_size)
        _, cell_h, cell_w = glyphs.shape
        h, w = frame[crop].shape[:2]
        cols = args.cols
        rows = max(1, int(cols * h / w * cell_w / cell_h))  # keep the proportions
        size = (cols * cell_w, rows * cell_h)

        if size[0] * size[1] > 16000000:
            raise ValueError("Reduce --cols or --font-size")
        if not args.headless:
            pygame.display.init()
            screen = pygame.display.set_mode(size)
            pygame.display.set_caption("ASCII Video Player")
            clock = pygame.time.Clock()
        if args.save:
            writer = open_writer(args.save, fps, size)
        rng = np.random.default_rng()
        start_x = rng.integers(0, size[0] - cell_w + 1, (rows, cols))
        start_y = rng.integers(0, size[1] - cell_h + 1, (rows, cols))
        intro_frames = 0 if args.no_intro else int(INTRO_SECONDS * fps)
        step = 0
        paused = False
        running = True

        while running:
            if not args.headless:
                paused, restart, running = controls(paused)
                if not running:
                    break
                if restart:
                    cap.release()
                    cap = open_video(args.video)
                    ok, frame = cap.read()
                    if not ok:
                        raise ValueError("Restart failed")
                    step = 0
                if paused:
                    clock.tick(fps)
                    continue
            chars, colours = frame_to_ascii(frame, crop, cols, rows, lo, hi, args.white)
            if step < intro_frames:
                image = draw_intro(
                    chars, colours, glyphs, start_x, start_y, step / intro_frames
                )
                step += 1
            else:
                image = draw_grid(chars, colours, glyphs)
                ok, frame = cap.read()
                if not ok and args.loop:
                    cap.release()
                    cap = open_video(args.video)
                    ok, frame = cap.read()

            if writer is not None:
                write_frame(writer, image)
            if not args.headless:
                screen.blit(
                    pygame.image.frombuffer(image.tobytes(), size, "RGB"), (0, 0)
                )
                pygame.display.flip()
                clock.tick(fps)
            if not ok:
                break
    except (ValueError, cv2.error, pygame.error, OSError) as error:
        raise SystemExit(str(error)) from error
    finally:
        if writer is not None:
            writer.release()
        if cap is not None:
            cap.release()
        pygame.quit()


if __name__ == "__main__":
    main()
