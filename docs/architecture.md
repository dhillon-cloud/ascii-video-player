# From video to text

1. The launcher calls `cli.main`. The CLI validates the grid and font sizes.
2. `video.study_video` samples grayscale frames, detects dark borders and computes
   the 5th and 95th percentiles. All frames use the same contrast range.
   A flat sample falls back to the full 0–255 range.
3. `converter.frame_to_ascii` downsamples the crop. Brightness selects an index
   into the character ramp in `config.py`. Colour comes from the resized RGB pixels.
4. `renderer.make_glyphs` rasterises each character once. The grid height accounts
   for the measured character width and height. NumPy combines masks and colours.
5. During the intro, glyphs move from random positions to the first frame.
   Normal playback advances one source frame per iteration. `controls.py`
   handles keyboard events in windowed mode.
6. `exporter.py` converts RGB to BGR and pads odd dimensions. The CLI releases
   the capture and writer even when playback stops early.
