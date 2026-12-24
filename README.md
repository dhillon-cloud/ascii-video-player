# ASCII Video Player

Play a video as coloured text or export it as a silent MP4. Each character
takes its colour from the source frame and its shape from the brightness
of the corresponding pixels.

![A moving ring rendered in coloured ASCII characters](assets/ascii-demo.gif)

## Run

Use Python 3.10 or later. From the project directory, run

```sh
python -m pip install -r requirements.txt
python ascii_video.py --loop
```

Omit the video path to play the bundled sample. Press **Space** to pause
or resume, **R** to restart and **Esc** to quit.

## Examples

```sh
python ascii_video.py clip.mp4 --cols 180
python ascii_video.py clip.mp4 --white --font-size 8
python ascii_video.py clip.mp4 --headless --no-intro --save output.mp4
```

Increase `--cols` for finer detail or reduce it for smoother playback.
Use `--font-size` to change the window size.

`--save` records playback, including the two-second intro. Choose a new
filename to avoid overwriting an existing file. Use `--headless` to export
without a window and `--no-intro` to keep the original frame count.
Playback and export both omit audio.

## Tests

```sh
python -m pip install pytest
python -m pytest -q
```
