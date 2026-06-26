#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Silence:
    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start

    @property
    def midpoint(self) -> float:
        return (self.start + self.end) / 2


def run(cmd: list[str], *, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def ffprobe_duration(path: Path) -> float:
    proc = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        capture=True,
    )
    return float(proc.stdout.strip())


def detect_silences(path: Path, noise: str, min_silence: float) -> list[Silence]:
    proc = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            "-af",
            f"silencedetect=noise={noise}:d={min_silence}",
            "-f",
            "null",
            "-",
        ],
        text=True,
        capture_output=True,
    )
    text = proc.stderr
    starts: list[float] = []
    intervals: list[Silence] = []
    for line in text.splitlines():
        m = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m:
            starts.append(float(m.group(1)))
            continue
        m = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m and starts:
            intervals.append(Silence(starts.pop(0), float(m.group(1))))
    return intervals


def choose_segment(silences: list[Silence], min_duration: float, max_duration: float, target_duration: float) -> tuple[float, float]:
    choices: list[tuple[float, float, float]] = []
    for i, start_silence in enumerate(silences):
        if start_silence.duration < 0.12:
            continue
        for end_silence in silences[i + 1 :]:
            if end_silence.duration < 0.12:
                continue
            start = start_silence.midpoint
            end = end_silence.midpoint
            duration = end - start
            if min_duration <= duration <= max_duration:
                score = abs(duration - target_duration) + start * 0.002
                choices.append((score, start, end))
    if not choices:
        raise SystemExit(
            "No silence-bounded segment matched the requested duration. "
            "Try lowering --min-duration, raising --max-duration, or using --start/--end manually."
        )
    _, start, end = min(choices, key=lambda item: item[0])
    return start, end


def cut_audio(input_path: Path, output_path: Path, start: float, end: float, channel: str) -> None:
    if end <= start:
        raise SystemExit("--end must be greater than --start")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{start:.3f}",
        "-to",
        f"{end:.3f}",
        "-i",
        str(input_path),
        "-map_metadata",
        "-1",
    ]
    if channel == "left":
        cmd += ["-af", "pan=mono|c0=c0"]
    elif channel == "right":
        cmd += ["-af", "pan=mono|c0=c1"]
    else:
        cmd += ["-ac", "1"]
    cmd += ["-ar", "44100", "-c:a", "pcm_s16le", str(output_path)]
    run(cmd)


def main() -> int:
    parser = argparse.ArgumentParser(description="Cut a mono WAV segment whose boundaries fall inside detected silence.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=float)
    parser.add_argument("--end", type=float)
    parser.add_argument("--min-duration", type=float, default=10.0)
    parser.add_argument("--max-duration", type=float, default=20.0)
    parser.add_argument("--target-duration", type=float, default=17.0)
    parser.add_argument("--noise", default="-35dB")
    parser.add_argument("--min-silence", type=float, default=0.2)
    parser.add_argument("--channel", choices=["mix", "left", "right"], default="mix")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"input not found: {args.input}")

    silences = detect_silences(args.input, args.noise, args.min_silence)
    if args.start is None or args.end is None:
        if len(silences) < 2:
            raise SystemExit("Not enough silence intervals detected. Try --noise -30dB or provide --start/--end.")
        start, end = choose_segment(silences, args.min_duration, args.max_duration, args.target_duration)
    else:
        start, end = args.start, args.end

    cut_audio(args.input, args.output, start, end, args.channel)
    duration = ffprobe_duration(args.output)
    output_silences = detect_silences(args.output, args.noise, 0.12)

    print(f"input={args.input}")
    print(f"output={args.output}")
    print(f"start={start:.3f}")
    print(f"end={end:.3f}")
    print(f"duration={duration:.3f}")
    if output_silences:
        print("silences=" + ", ".join(f"{s.start:.3f}-{s.end:.3f}" for s in output_silences[:12]))
    else:
        print("warning=no silence detected in output with current threshold", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
