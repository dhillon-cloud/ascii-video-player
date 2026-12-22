# ASCII Video Player

Turns any video into a moving picture made of text characters, in its original colours.
The characters start scattered and fly together to form the first frame.

![Demo](assets/demo.gif)

## Run it

You need Python 3.10 or newer.

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
python -m pip install -r requirements.txt
python ascii_video.py
```

| Command | Result |
|---|---|
| `python ascii_video.py` | the included `sample.mp4` in colour |
| `python ascii_video.py my.mp4 --cols 180` | your own video, more detail |
| `python ascii_video.py --white` | white characters |
| `python ascii_video.py --font-size 7` | smaller window |
| `python ascii_video.py --loop` | repeat until Esc |
| `python ascii_video.py --no-intro` | skip the flying characters |
| `python ascii_video.py --save out.mp4` | also record the result (no sound) |

Keys: **Space** pause, **R** restart, **Esc** quit.

## How it works

1. OpenCV reads a frame, and black bars are cropped off.
2. The frame is shrunk so that one pixel equals one character.
3. The pixel's brightness picks a character from `" .:-=+*#%@"`.
4. The character is drawn in the pixel's original colour.

NumPy builds each frame in one step instead of drawing characters one by one,
which keeps playback smooth.

## Built with

Python, OpenCV, NumPy and pygame-ce.

## Credit

Inspired by [avishek-coding/Ascii-Pixel](https://github.com/avishek-coding/Ascii-Pixel).
