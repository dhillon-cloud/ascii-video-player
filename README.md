# ASCII Video Player

![ASCII Video Player banner](assets/banner.png)

Watch a video turn into moving text. Characters fly into place on the first
frame, then follow the colours and brightness of the original footage.
Play it in a window or export a silent MP4.

![A moving loop drawn with violet and turquoise text](assets/ascii-demo.gif)

## Run the demo

Use Python 3.10–3.12. From the project directory, create a virtual environment.

```sh
python -m venv .venv
```

Activate with `source .venv/bin/activate` on macOS or Linux, or
`.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run

```sh
python -m pip install -r requirements.txt
python ascii_video.py --loop
```

**Space** pauses or resumes playback. **R** restarts the video and intro.
**Esc** exits and finishes any open recording.

## Use your own video

```sh
python ascii_video.py "my video.mp4" --cols 180
python ascii_video.py "my video.mp4" --white --font-size 8
python ascii_video.py "my video.mp4" --headless --no-intro --save art.mp4
```

| Option | Behaviour |
| --- | --- |
| `--cols` | Characters across the frame, 10–400. Default 140. |
| `--font-size` | Font size, 4–40. Default 10. |
| `--white` | Draw white text on black. |
| `--loop` | Repeat playback until you quit. |
| `--no-intro` | Start at the first video frame without the two-second intro. |
| `--save out.mp4` | Record to a new MP4 file. Existing files are protected. |
| `--headless` | Export without opening a window. Requires `--save` and excludes `--loop`. |

The player uses video frames only. Audio is omitted from playback and exports.
For smoother playback, try `--cols 80`. If the window is too large, reduce
`--font-size`. Very dark scenes can be mistaken for black borders.

## How it works

![Cropped sample on the left and its ASCII rendering on the right](assets/comparison.png)

OpenCV estimates the crop and contrast across the clip. Each resized pixel
selects a character from ` .:-=+*#%@`. Pygame CE draws the glyphs once.
NumPy applies the original colours and assembles each frame from the cached shapes.

Read the [processing pipeline](docs/architecture.md) and
[export benchmarks](docs/performance.md).

## Development

Run `python -m pip install -e .` to install the `ascii-video` command.
See [contributing](CONTRIBUTING.md) for tests and [changes](CHANGELOG.md)
for recent updates. Future ideas include custom character palettes, seeking
and webcam input.

## Credits

Inspired by [avishek-coding/Ascii-Pixel](https://github.com/avishek-coding/Ascii-Pixel).
The default demo uses a procedurally generated colour loop.
See the [rights notice](LICENSE).
