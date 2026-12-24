import argparse
from pathlib import Path

import cv2
import numpy as np
import pygame

from .config import INTRO_SECONDS
from .controls import controls
from .converter import frame_to_ascii
from .exporter import open_writer, write_frame
from .renderer import draw_grid, draw_intro, make_glyphs
from .video import open_video, study_video


def sample_path():
    local = Path(__file__).resolve().parents[2] / "assets" / "sample.mp4"
    if local.is_file():
        return local
    return Path(__file__).with_name("sample.mp4")


def read_args():
    p = argparse.ArgumentParser(description="Play a video as ASCII art")
    p.add_argument(
        "video",
        nargs="?",
        default=str(sample_path()),
    )
    p.add_argument("--cols", type=int, default=140, help="characters per row")
    p.add_argument("--font-size", type=int, default=10)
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
            pygame.display.set_caption("ASCII Pixel")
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
