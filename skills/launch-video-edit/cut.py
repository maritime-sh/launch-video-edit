"""Builds a captioned rough cut from selected takes on a single recording."""

import argparse
import csv
import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

MS_PER_SECOND = 1000
SECONDS_PER_HOUR = 3600
SECONDS_PER_MINUTE = 60
CAPTION_FIELDS = ["in", "out", "caption"]
AUDIO_RATE = "48000"
TARGET_LOUDNESS = "I=-16:TP=-1.5:LRA=11"
VIDEO_QUALITY = "18"


@dataclass(frozen=True)
class Take:
    """One selection in original recording seconds, in playback order."""

    start: float
    stop: float
    caption: str


def duration(source: Path) -> float:
    """Reads the media duration in seconds using ffprobe."""
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(source.resolve())
    ], text=True)
    return float(data)


def selects(sheet: Path, limit: float) -> list[Take]:
    """Loads a UTF-8 CSV and rejects empty captions and invalid time ranges."""
    result: list[Take] = []
    with sheet.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != CAPTION_FIELDS:
            raise ValueError("Use the header in,out,caption")
        for number, row in enumerate(rows, start=1):
            if len(row) != len(CAPTION_FIELDS):
                raise ValueError(f"Selection {number} needs three fields")
            begin, end, caption = row
            start, stop = float(begin), float(end)
            if not math.isfinite(stop) or not 0 <= start < stop <= limit:
                raise ValueError(f"Selection {number} outside the recording")
            label = " ".join(caption.split())
            if not label or round((stop - start) * MS_PER_SECOND) < 1:
                raise ValueError(f"Missing text or duration at selection {number}")
            result.append(Take(start, stop, label))
    if not result:
        raise ValueError("Select at least one take")
    return result


def timecode(seconds: float) -> str:
    """Formats an elapsed timestamp for an SRT caption."""
    whole, millis = divmod(round(seconds * MS_PER_SECOND), MS_PER_SECOND)
    hours, rest = divmod(whole, SECONDS_PER_HOUR)
    minutes, secs = divmod(rest, SECONDS_PER_MINUTE)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def subtitles(takes: list[Take]) -> str:
    """Returns sentence cues in cut order, relative to the first frame."""
    cues: list[str] = []
    elapsed = 0.0
    for index, take in enumerate(takes, start=1):
        end = elapsed + (take.stop - take.start)
        cues.append(f"{index}\n{timecode(elapsed)} --> {timecode(end)}\n{take.caption}\n")
        elapsed = end
    return "\n".join(cues)


def timeline(takes: list[Take]) -> str:
    """Creates a sync-preserving FFmpeg filter graph for a camera with audio."""
    filters: list[str] = []
    streams: list[str] = []
    for index, take in enumerate(takes):
        timing = f"start={take.start}:end={take.stop}"
        filters.append(f"[0:v:0]trim={timing},setpts=PTS-STARTPTS[v{index}]")
        filters.append(f"[0:a:0]atrim={timing},asetpts=PTS-STARTPTS[a{index}]")
        streams.append(f"[v{index}][a{index}]")
    filters.append("".join(streams) + f"concat=n={len(takes)}:v=1:a=1[v][mix]")
    filters.append(f"[mix]loudnorm={TARGET_LOUDNESS}[a]")
    return ";".join(filters)


def render(source: Path, sheet: Path, output: Path) -> None:
    """Renders a new MP4 and matching SRT without replacing existing edits."""
    captions = output.with_suffix(".srt")
    if output.suffix.lower() != ".mp4" or output.exists() or captions.exists():
        raise ValueError("Choose a new .mp4 name with no existing .srt")
    takes = selects(sheet, duration(source))
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        title = Path(temporary) / "captions.srt"
        title.write_text(subtitles(takes), encoding="utf-8")
        movie = Path(temporary) / "edit.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(source.resolve()),
            "-i", str(title), "-filter_complex", timeline(takes),
            "-map", "[v]", "-map", "[a]", "-map", "1:s:0",
            "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-crf", VIDEO_QUALITY, "-c:a", "aac",
            "-ar", AUDIO_RATE, "-c:s", "mov_text", "-movflags", "+faststart", str(movie)
        ], check=True)
        output.hardlink_to(movie)
        captions.hardlink_to(title)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    render(options.source, options.sheet, options.output)
