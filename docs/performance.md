# Export performance

Each run rendered 96 frames of the bundled 640 × 360 sample with font size
10. These single-run Linux timings include Python startup, contrast sampling,
glyph construction and MP4 encoding. The environment used Python 3.12.16,
OpenCV 5.1.0, NumPy 2.5.5 and pygame-ce 2.5.9.

| Columns | Wall time | Frames processed per second |
| ---: | ---: | ---: |
| 60 | 1.48 s | 64.9 |
| 120 | 2.87 s | 33.4 |
| 180 | 4.79 s | 20.0 |

The saved video plays at 24 fps in all three cases. Processing speed varies
with fonts, CPU, video codec and input size. Increasing columns also
increases the row count, so doubling the width roughly quadruples the
number of cells.

## Reproduce

Run this command from the repository root with a fresh output filename
for each column count. Measure elapsed time and divide 96 by that value.

```sh
python ascii_video.py --headless --no-intro --cols 120 --save bench120.mp4
```

For longer clips the initial scan can take time because it advances through
the stream to collect up to 40 grayscale samples.
