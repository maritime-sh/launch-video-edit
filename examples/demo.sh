#!/bin/sh
# Generates a local test clip and checks the length of the two selected takes.
set -eu
cd "$(dirname "$0")/.."
mkdir -p output
ffmpeg -v error -nostdin -n -f lavfi -i 'testsrc2=s=640x360:r=30:d=5' -f lavfi -i 'sine=f=440:d=5' -c:v libx264 -c:a aac output/source.mp4
python3 skills/launch-video-edit/cut.py output/source.mp4 examples/takes.csv output/demo.mp4
ffprobe -v error -show_entries stream=codec_name,duration -of csv output/demo.mp4
grep -q '00:00:01,500 --> 00:00:03,000' output/demo.srt
