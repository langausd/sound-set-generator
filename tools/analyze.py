"""Measure a recording: where are the sounds in it, which partials do they have, how do they change?

python3 -m tools.analyze recording.wav                        list the sounds in it
python3 -m tools.analyze recording.wav --start 1.2            measure the one that starts at 1.2 s
python3 -m tools.analyze recording.wav --start 1.2 --seconds 0.3 --base 440

Reads WAV files with whole numbers (PCM). Convert everything else first: ffmpeg -i recording.mp3 recording.wav
"""

import argparse
import wave

import numpy as np

from tones.acoustic import a_weighted, gain, smooth
from tones.dsp import RATE


def read(path):
    """Samples of a WAV file, mixed to mono and resampled to 48 kHz."""
    with wave.open(str(path)) as w:
        channels, width, rate, frames = w.getparams()[:4]
        raw = np.frombuffer(w.readframes(frames), np.uint8).reshape(-1, width)
    padded = np.zeros((len(raw), 4), np.uint8)
    padded[:, 4 - width:] = raw
    x = padded.view("<i4")[:, 0].reshape(-1, channels).mean(axis=1) / 2 ** 31
    if rate == RATE:
        return x
    size = round(len(x) * RATE / rate)
    return np.fft.irfft(np.fft.rfft(x), size) * size / len(x)


def decibels(x, step):
    """Level in dB(A) for every `step` seconds."""
    n = int(RATE * step)
    blocks = a_weighted(x)[:len(x) // n * n].reshape(-1, n)
    return 10 * np.log10((blocks ** 2).mean(axis=1) + 1e-12)


def onsets(x, step=0.01, rise=10, depth=35):
    """(start, level, seconds until it is 15 dB quieter) of every sound that rises by `rise` dB within 40 ms."""
    level = decibels(x, step)
    found, i = [], 0
    while i < len(level):
        before = level[max(0, i - 4):i].min() if i else level.min()
        if level[i] - before >= rise and level[i] > level.max() - depth:
            top = i + level[i:i + 8].argmax()
            quiet = np.flatnonzero(level[top:] < level[top] - 15)
            length = (top + quiet[0] if len(quiet) else len(level)) - i
            found.append((max(0, i - 1) * step, level[top], length * step))
            i = top + 5
        i += 1
    return found


def partials(x, count=8, depth=40):
    """(Hz, dB, time constant in seconds) of the strongest partials.

    Searches the whole sound and its beginning, because partials that fade quickly get lost in a long window.
    Whatever is gone within 10 ms is left out, that is the noise of the stroke.
    """
    x = x[max(0, np.abs(x[:RATE // 5]).argmax() - RATE // 500):]     # begin with the stroke
    f = np.fft.rfftfreq(2 ** 18, 1 / RATE)
    found = []
    for seconds in (len(x) / RATE, 0.2, 0.06):
        part = x[:int(RATE * seconds)]
        window = np.hanning(len(part))
        spectrum = np.abs(np.fft.rfft(part * window, 2 ** 18))
        floor = spectrum[(f > 50) & (f < 18000)].max() * gain(-depth)
        peaks = 1 + np.flatnonzero((spectrum[1:-1] > spectrum[:-2]) & (spectrum[1:-1] >= spectrum[2:]))
        peaks = [i for i in peaks if spectrum[i] > floor and 50 < f[i] < 18000]
        for i in sorted(peaks, key=lambda i: -spectrum[i]):
            if all(abs(f[i] - freq) > max(30, 5 / seconds) for freq, _, _ in found):
                decay = fading(x, f[i], min(0.04, seconds / 3))
                if decay < max(0.01, seconds / 15):     # noise, or a case for the next, shorter window
                    continue
                t = np.arange(len(part)) / RATE
                level = 20 * np.log10(2 * spectrum[i] / (window * np.exp(-t / decay)).sum())    # when it began
                found.append((f[i], level, decay))
    found = sorted(found, key=lambda p: -p[1])[:count]
    return sorted(p for p in found if p[1] > found[0][1] - depth)


def fading(x, freq, window):
    """Time constant of one partial: shift it to 0 Hz, smooth everything else away, fit a line to its level."""
    shifted = x * np.exp(-2j * np.pi * freq * np.arange(len(x)) / RATE)
    level = 20 * np.log10(np.abs(smooth(shifted.real, window) + 1j * smooth(shifted.imag, window)) + 1e-9)
    level = level[int(RATE * window / 2):]      # the smoothing needs half its length to settle
    top = level[:len(level) // 2].argmax()
    below = np.flatnonzero(level[top:] < level[top] - 20)
    part = level[top:top + (below[0] if len(below) else len(level))]
    slope = np.polyfit(np.arange(len(part)) / RATE, part, 1)[0] if len(part) > 100 else -9999
    return -8.686 / min(slope, -0.1)


def course(x, step):
    """(time, dB(A), strongest frequency, centroid) for every `step` seconds: what glides, swells or gets darker?"""
    n = int(RATE * step)
    size = max(8192, n)
    f = np.fft.rfftfreq(size, 1 / RATE)
    rows = []
    for i, level in enumerate(decibels(x, step)):
        spectrum = np.abs(np.fft.rfft(a_weighted(x[i * n:(i + 1) * n]) * np.hanning(n), size)) ** 2
        rows.append((i * step, level, f[spectrum.argmax()], (f * spectrum).sum() / (spectrum.sum() + 1e-20)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("recording")
    parser.add_argument("--start", type=float, help="where the sound begins, in seconds")
    parser.add_argument("--seconds", type=float, default=0.8, help="how much of it to measure (default: 0.8)")
    parser.add_argument("--base", type=float, help="frequency for the ratios (default: the strongest partial)")
    args = parser.parse_args()
    x = read(args.recording)
    if args.start is None:
        print(f"{len(x) / RATE:.2f} s\n   start    dB(A)   15 dB quieter after")
        for start, level, length in onsets(x):
            print(f"{start:6.2f} s  {level:6.1f}   {length:.2f} s")
        return
    x = x[int(RATE * args.start):int(RATE * (args.start + args.seconds))]
    found = partials(x)
    strongest, loudest, _ = max(found, key=lambda p: p[1])
    base = args.base or strongest
    print("      Hz   ratio     dB   time constant")
    for freq, level, decay in found:
        print(f"{freq:8.1f}  {freq / base:6.2f}  {level - loudest:5.1f}   {decay:.3f} s")
    print("\n    time    dB(A)   strongest   centroid")
    for time, level, freq, centroid in course(x, args.seconds / 16):
        print(f"{time:6.3f} s  {level:6.1f}   {freq:6.0f} Hz  {centroid:6.0f} Hz")


if __name__ == "__main__":
    main()
