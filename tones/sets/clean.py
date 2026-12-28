"""Plain soft sine notes with a little echo."""

import numpy as np

from ..dsp import RATE, fade_out, pitches
from ..patterns import standard_set

NOTE = 0.026  # seconds per note


def voice(f, detune):
    phase = 2 * np.pi * np.cumsum(f * detune) / RATE
    return np.sin(phase) + 0.15 * np.sin(2 * phase) + 0.07 * np.sin(3 * phase)


def melody(freqs, note=NOTE, glide=0.003):
    n = int(RATE * note)
    f = np.concatenate([np.full(n, x, dtype=float) for x in freqs])
    k = max(1, int(RATE * glide))  # short glide between the notes
    f = np.convolve(np.concatenate([np.full(k, freqs[0], dtype=float), f]), np.ones(k) / k, mode="valid")[: len(f)]
    pos = (np.arange(len(f)) % n) / n
    envelope = np.minimum(1, pos * n / (RATE * 0.003)) * (1 - 0.35 * pos)
    x = (voice(f, 1.0) + 0.4 * voice(f, 1.010)) / 1.4 * envelope  # 1 % detuned: beating
    a = int(RATE * 0.003)
    x[:a] *= np.linspace(0, 1, a)
    return fade_out(x, 0.006)


def room(x):
    out = np.concatenate([x, np.zeros(int(RATE * 0.15))])
    for delay, gain in ((0.021, 0.35), (0.037, 0.25), (0.058, 0.16)):
        k = int(RATE * delay)
        out[k:k + len(x)] += gain * x
    for i, delay in enumerate(np.linspace(0.07, 0.15, 6)):
        k = int(RATE * delay)
        out[k:k + len(x)] += 0.08 * np.exp(-i * 0.55) * x
    return fade_out(out, 0.04, power=2)


def build(letters, counter_freqs, note, seed):
    return room(melody(pitches(letters), note))


SOUNDS = standard_set(build, NOTE)
