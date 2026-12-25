#!/usr/bin/env bash
# Builds Short 1 ("Why the Q400 Lost Its Q") from the files in assets/.
# Usage: ./build_short1.sh en   (English, with voice-over — the published version)
#        ./build_short1.sh es   (Spanish draft, no voice-over)
# Needs: python3 with Pillow + numpy, ffmpeg, Inter fonts (apt install fonts-inter).
set -euo pipefail
cd "$(dirname "$0")"
LANG_CODE="${1:-en}"
A=assets/q400
mkdir -p build/vf
rm -f build/vf/*.png
# 7 s of the takeoff clip (from second 2) as 30 fps frames, plus its sound
ffmpeg -loglevel error -y -ss 2 -t 7 -i "$A/video/q400_wf_despegue.mp4" -vf fps=30 build/vf/%04d.png
ffmpeg -loglevel error -y -ss 2 -t 7 -i "$A/video/q400_wf_despegue.mp4" -vn -ac 2 -ar 48000 build/clip.wav
if [ "$LANG_CODE" = "en" ]; then
  python3 scripts/render_short1_en.py
  # voice at full level; takeoff sound at 0.3 under it, starting at 26.55 s (the 2019 scene)
  ffmpeg -loglevel error -y -i build/video_en.mp4 -i "$A/audio/q400_why.mp3" -i build/clip.wav \
    -filter_complex "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[v];[2:a]afade=t=in:d=0.5,afade=t=out:st=4.8:d=0.7,volume=0.3,adelay=26550|26550,apad[s];[v][s]amix=inputs=2:duration=first:normalize=0[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t 41 build/short1_en.mp4
  echo "Done: build/short1_en.mp4"
else
  python3 scripts/render_short1_es.py
  # takeoff sound at 0.7 in the 2019 scene (28 s)
  ffmpeg -loglevel error -y -i build/video_es.mp4 -i build/clip.wav \
    -filter_complex "[1:a]afade=t=in:d=0.5,afade=t=out:st=6.3:d=0.7,volume=0.7,adelay=28000|28000,apad[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t 40 build/short1_es.mp4
  echo "Done: build/short1_es.mp4"
fi
