---
name: launch-video-edit
description: Edit a founder launch film from camera footage, a demo recording and optional transcript. Select whole takes, build a local rough cut, plan timed overlays, and check the final exports.
---

# Founder video workflow

Work on a copy. Ask which claim the viewer should be able to check and what action to take. Keep all raw files local. Confirm rights to footage, logos, fonts and music. Use a test account with synthetic records. Do not upload or post anything as part of an edit.

## 1. Listen before you cut

Inspect frame rate, rotation, audio tracks and duration with ffprobe. Play ten seconds in headphones. A lav can feed only one channel. If only the right channel carries clean speech on a stereo source, use the following on a fresh output. Use c0 for the left channel.

```sh
ffmpeg -n -i camera.mov -map 0:v:0 -map 0:a:0 -c:v copy -af 'pan=mono|c0=c1' -c:a pcm_s16le voice.mov
```

Make a source-time transcript. An optional local Whisper install can run `whisper voice.mov --model small --word_timestamps True --output_format json`. It may download model weights on first use. Keep names and numbers faithful to the audio. Mark false starts and alternate openings in a separate table.

## 2. Pick the sentences

Keep one complete reading of each thought. Listen to the breath on both sides. Keep short pauses where the viewer has to read a result. Give the founder a numbered preview of competing hooks. Get the choice before polishing.

Create a CSV with header `in,out,caption`. One row could be `1.2,3.6,"I closed the laptop."`. The next could be `8.0,10.0,"The job finished here."`. Check that the words are actually spoken. From this skill folder run `python3 cut.py path/to/voice.mov path/to/takes.csv path/to/review-v1.mp4`. Use new paths for new cuts. Compare the first and last word on the timeline.

## 3. Build a proof shot

For each selected line record the spoken noun, source time, cut time, asset, entrance and exit. Cut time equals prior kept duration plus the offset into the selected take. Use a simple overlay track in your available editor.

| Cue | Picture | Check |
| --- | --- | --- |
| “closed” | Stay on the founder as the lid closes | Leave room at the bottom for captions |
| “job” | Cut to the exact demo job with its test ID | The ID matches the first frame |
| “finished” | Crop in on the saved result and hold for a beat | The file opens and is readable on a phone |

If using Remotion, convert each edit time to the nearest frame at the composition rate. Start a Sequence at that frame. Keep inserts clear of the face, use a small scale change on emphasis, and avoid animating every word. Replace sentence cues with corrected word timings only when a transcript supports them. Never imply a faster task by hiding a wait. Label time cuts.

## 4. Review and export

Check stills at each overlay entrance, midpoint and exit. Compare the first and last consonants with the lips. Play once muted at phone size, then with headphones. Confirm the mix in both ears. Copyedit names and captions. Scan the whole screen for notifications, secrets and real customer data. Remove any unapproved claim.

Keep a source-resolution master. Render a 1080p distribution copy if the source supports it. Reframe vertical clips shot by shot. Provide the playable MP4, SRT, cut list and a list of unresolved rights or factual checks. Keep the previous version until approval.
