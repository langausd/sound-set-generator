"""Set "clean": soft sine notes with a slightly detuned second voice, short echoes and a hint of room."""

import numpy as np

from .dsp import (ANNOUNCE, RATE, RMS_END, RMS_THINKING, RMS_WAKE, STREAM, STREAM_NOTE, THINKING, THINKING_NOTE,
                  announcement, fade_out, level, pitches, thinking_stream)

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


def build(letters, note=NOTE):
    return room(melody(pitches(letters), note))


def wake():
    return level(build("abacdce"), RMS_WAKE)


def end():
    return level(build("ecba"), RMS_END)


def announce():
    x = build(ANNOUNCE)
    return announcement(x, x, NOTE)


def thinking():
    return level(build(THINKING, THINKING_NOTE), RMS_THINKING)


def thinking_long(seconds=60.0):
    return thinking_stream(lambda letters, seed: build(letters, STREAM_NOTE), STREAM, STREAM_NOTE, seconds)


SOUNDS = {"wake": wake, "end": end, "announce": announce, "thinking": thinking, "thinking_long": thinking_long}
