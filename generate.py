#!/usr/bin/env python3
"""Generate the sound sets as WAV files (mono, 16 bit)."""

import argparse
import os
from pathlib import Path

import numpy as np

from tones import EVENTS, SETS, description, sounds
from tones.dsp import RATE, to_16k, write_wav
from tones.preview import pages

ROOT = Path(__file__).resolve().parent
SPEAKER_PEAK = 10 ** (-0.2 / 20)


def save(path, x, rate=RATE):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_wav(path, x, rate)
    print(f"{os.path.relpath(path)}  {len(x) / rate:.2f} s, peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")


def generate(name, out, thinking_seconds):
    small = {}
    for event, build in sounds(name):
        endless = EVENTS[event].endless
        x = build(seconds=thinking_seconds) if endless else build()
        save(out / name / f"{name}_{event}.wav", x)
        if not endless:
            small[event] = to_16k(x)
    # 16 kHz files for small speakers: as loud as possible, one gain per set keeps the balance between the sounds
    gain = SPEAKER_PEAK / max(np.abs(x).max() for x in small.values())
    for event, x in small.items():
        save(out / "16k" / f"{name}_{event}_16k.wav", x * gain, 16000)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sets", nargs="*", metavar="SET", help=f"{', '.join(SETS)} (default: all)")
    parser.add_argument("-l", "--list", action="store_true", help="list the sets and exit")
    parser.add_argument("-o", "--out", type=Path,
                        help="target folder (default: sounds/, also updates the listening pages)")
    parser.add_argument("--thinking-seconds", type=float, default=60.0, help="length of thinking_long (default: 60)")
    args = parser.parse_args()
    if args.list:
        width = max(map(len, SETS))
        for name in SETS:
            print(f"{name:{width}}  {description(name)}")
        return
    unknown = set(args.sets) - set(SETS)
    if unknown:
        parser.error(f"unknown set: {', '.join(sorted(unknown))}")
    if args.thinking_seconds < 2:
        parser.error("--thinking-seconds must be at least 2")

    for name in args.sets or SETS:
        generate(name, args.out or ROOT / "sounds", args.thinking_seconds)
    if not args.out:
        for name, content in pages().items():
            (ROOT / name).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
