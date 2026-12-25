# generador-de-videos

Short-form videos (YouTube Shorts, 1080×1920) for a Dash 8-400 channel, built at zero cost with Python, Pillow, NumPy and ffmpeg. No paid AI-video service is used.

## Short 1: "Why the Q400 Lost Its Q"

English, 41 s, with voice-over. Build it with:

```bash
sudo apt-get install -y ffmpeg fonts-inter
pip install pillow numpy
./build_short1.sh en
```

The result is `build/short1_en.mp4`. `./build_short1.sh es` builds the earlier Spanish draft, which has no voice-over.

Title, description, hashtags, script and sources are in [`docs/short1.md`](docs/short1.md).

## Layout

| Path | Contents |
|---|---|
| `assets/q400/photos/` | Aircraft photos used in Short 1 |
| `assets/q400/video/` | Takeoff clip (low resolution, 368×624) |
| `assets/q400/audio/` | Voice-over (`q400_why.mp3` is the one used; `q400_colled_400.mp3` is an earlier take) |
| `scripts/render_short1_en.py` | Renders the English Short; scenes are timed to the voice-over |
| `scripts/render_short1_es.py` | Spanish draft |
| `scripts/styleframe.py` | The single sample frame that was approved before rendering |
| `scripts/legacy/` | First experiments (code-drawn graphics), kept for reference |

Run scripts from the repository root. Output goes to `build/`, which git ignores.

## Style

- Real photos with a slow zoom, a cool-shadow / warm-highlight colour grade, a vignette and film grain.
- Wide photos are shown whole on a blurred copy of themselves.
- Inter typeface with an amber accent and a timeline along the bottom.
- Text fades in on a transparent overlay.
- Text stays within about 900 px of the frame width, clear of the Shorts buttons.
- Scenes are timed to the pauses in the voice-over, measured with `ffmpeg silencedetect`.

## Workflow

1. Write the script and get it approved.
2. Render one sample frame and get it approved.
3. Render the full video once.
4. Check a contact sheet of frames.
