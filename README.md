# Launch video edit

The [Maritime](https://maritime.sh) team films each line a few times. We pick one whole take of each sentence, cut the gaps, then time the product screenshots to the words. This skill gives an editing agent our shot planning, review and export process. A small local tool turns the selected takes from one camera into an MP4 with switchable captions and a separate SRT file.

[Watch our launch](https://www.youtube.com/watch?v=TnGXH9H0cTw) · [Editing instructions](skills/launch-video-edit/SKILL.md) · [Example cut list](examples/takes.csv)

## Try a cut in a minute

Use Python 3.10+ and FFmpeg with ffprobe, libx264 and AAC. On macOS with Homebrew run `brew install ffmpeg python`. On Debian or Ubuntu use the ffmpeg and python3 packages.

```sh
git clone https://github.com/maritime-sh/launch-video-edit.git
cd launch-video-edit
sh examples/demo.sh
```

Open `output/demo.mp4`, enable subtitles and lower the volume first. The test pattern has a steady tone. Two takes from a five second source give three seconds of picture and audio. The second caption starts at 1.5 seconds. The demo expects a fresh output directory.

## Install as a project skill

From this checkout, set PROJECT to your own editing project. Choose the directory your agent reads. For Claude Code use .claude/skills in place of .agents/skills.

```sh
PROJECT="$HOME/my-film"
mkdir -p "$PROJECT/.agents/skills"
test ! -e "$PROJECT/.agents/skills/launch-video-edit" && cp -R skills/launch-video-edit "$PROJECT/.agents/skills/"
```

Ask your agent to **use launch-video-edit on camera.mov and screen.mp4, give me two openings, then wait for my choice before the final render**. Keep source files out of version control. The skill also works as a manual checklist.

## Cut a real recording

Copy the example CSV and replace each row with the start and end time in source seconds and the words you want on screen. Quote text that contains a comma. Each row is a cut and a caption. Arrange rows in playback order. Use a second, new output name for each revision.

```sh
python3 skills/launch-video-edit/cut.py camera.mov takes.csv review-v1.mp4
```

Use a constant frame rate, even pixel dimensions and one synchronized video/audio pair. Trim on frame boundaries. The program reads the first video and audio streams, normalizes speech, and keeps the source aspect ratio. Small frame rounding errors can accumulate, so compare the last spoken word with its cue. Check both ears first. A one-sided lav needs a mono mix from the good channel before cutting. The MP4 uses selectable subtitles. Upload the SRT separately where required.

The script only makes the rough cut. Take selection, transcription, overlays and final quality checks are separate steps in the skill. The demo uses no cloud service or model. Review your agent's data settings before giving it private footage.
