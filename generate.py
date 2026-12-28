#!/usr/bin/env python3
"""Generate the sound sets as WAV files (mono, 16 bit)."""

import argparse
from pathlib import Path

import numpy as np

from tones import SETS
from tones.dsp import RATE, to_16k, write_wav

SPEAKER_PEAK = 10 ** (-0.2 / 20)


def save(path, x, rate=RATE):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_wav(path, x, rate)
    print(f"{path}  {len(x) / rate:.2f} s, peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sets", nargs="*", metavar="SET", help=f"{', '.join(SETS)} (default: all)")
    parser.add_argument("-o", "--out", type=Path, default=Path("sounds"), help="target folder (default: sounds)")
    parser.add_argument("--thinking-seconds", type=float, default=60.0, help="length of thinking_long (default: 60)")
    args = parser.parse_args()
    unknown = set(args.sets) - set(SETS)
    if unknown:
        parser.error(f"unknown set: {', '.join(sorted(unknown))}")
    if args.thinking_seconds < 2:
        parser.error("--thinking-seconds must be at least 2")

    for name in args.sets or SETS:
        short = {}
        for event, build in SETS[name].SOUNDS.items():
            x = build(args.thinking_seconds) if event == "thinking_long" else build()
            save(args.out / name / f"{name}_{event}.wav", x)
            if not event.startswith("thinking"):
                short[event] = to_16k(x)
        # 16 kHz files for small speakers: as loud as possible, one gain per set keeps the balance between the sounds
        gain = SPEAKER_PEAK / max(np.abs(x).max() for x in short.values())
        for event, x in short.items():
            save(args.out / "16k" / f"{name}_{event}_16k.wav", x * gain, 16000)


if __name__ == "__main__":
    main()
