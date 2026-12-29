"""Distant whale song with underwater reverb."""

from dataclasses import dataclass

import numpy as np

from ..acoustic import (arrange, bandpass, fade, gain, instrument_set, loudness, mean_loudness, reverb, smooth,
                        steep_lowpass, unit, waves)
from ..dsp import RATE

# Pitch curves: (part of the call, multiple of its base frequency)
RISE = [(0, 1.0), (0.25, 1.04), (0.75, 1.75), (1, 1.68)]
HOOK = [(0, 1.0), (0.3, 0.86), (0.55, 1.0), (0.88, 1.9), (1, 1.95)]
FALL = [(0, 1.45), (0.2, 1.6), (0.65, 1.02), (1, 0.74)]
GRUNTS = [(0, 1.12), (0.3, 1.2), (1, 1.0)], [(0, 0.86), (0.2, 0.92), (1, 0.64)]
ARCHES = [(0, 0.9), (0.3, 1.1), (0.5, 1.65), (0.75, 1.6), (1, 1.0)], [(0, 1.2), (0.35, 1.6), (0.7, 1.5), (1, 1.1)]
QUESTION = [(0, 1.0), (0.3, 1.12), (0.6, 1.3), (1, 1.0)]
SONG = [  # arch, moan, fall
    [(0, 1), (0.3, 1.08), (0.5, 1.6), (0.72, 1.5), (1, 0.85)],
    [(0, 1.0), (0.2, 1.06), (0.8, 0.98), (1, 0.86)],
    [(0, 1.5), (0.15, 1.58), (0.6, 1.05), (1, 0.8)],
]
ECHOES = [(0.13, -9), (0.29, -13), (0.47, -18)]     # (seconds, dB)


@dataclass(frozen=True)
class Voice:
    """The numbers were found by a search: a sound classifier had to hear whale calls."""
    vibrato: tuple      # (Hz, cents)
    drift: float        # cents, random wandering of the pitch
    slope: float        # dB, how fast the overtones get weaker
    formant: tuple      # (Hz, dB), emphasized region
    growl: tuple        # (depth, n), every n-th vibration stands out
    water: float        # dB, noise against the tone


def bent(curve, amount):
    """Stretch (above 1) or flatten (below 1) a pitch curve."""
    return [(part, 1 + (ratio - 1) * amount) for part, ratio in curve]


def sing(curve, seconds, voice, seed):
    """One call without reverb. curve = [(seconds, Hz)]"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    octaves = np.interp(t, [s for s, _ in curve], np.log2([f for _, f in curve]))
    octaves = smooth(octaves, max(0.05, seconds * 0.12))
    rate, depth = voice.vibrato
    knots = np.arange(0, seconds + 0.12, 0.05)
    cents = depth * np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)) * np.clip(t / seconds * 2, 0, 1)
    cents += np.interp(t, knots, rng.normal(0, voice.drift, len(knots)))
    octaves += cents / 1200
    phase = 2 * np.pi * np.cumsum(2 ** octaves) / RATE

    x = np.zeros(len(t))
    formant, boost = voice.formant
    for k in range(1, 13):
        f = k * 2 ** octaves
        db = -voice.slope * (k - 1) ** 0.7
        if k > 1:
            db = db + boost * np.exp(-(np.log2(f / formant) / 0.4) ** 2)
        waver = np.interp(t, knots, 1 + rng.normal(0, 0.15, len(knots)))
        x += np.where(f < 5000, gain(db), 0) * waver * np.sin(k * phase + rng.uniform(0, 6.28))
    depth, n = voice.growl
    x *= 1 + depth * np.sin(phase / n) * np.interp(t, [0, seconds * 0.4, seconds], [1, 0.4, 1])
    water = unit(bandpass(rng.standard_normal(len(t)), 250, 1600))
    points = [(0, 0), (0.21, 0.55), (0.45, 1), (0.75, 0.7), (1, 0)]
    volume = np.interp(t, [part * seconds for part, _ in points], [level for _, level in points])
    return (unit(x) + water * gain(voice.water)) * smooth(volume, 0.05, "constant")


def call(freq, parts, tail, tail_db, voice, seed):
    """parts = [(start in seconds, seconds, level, curve)], `tail` is the length of the reverb in seconds."""
    x = arrange([(start, level, sing([(part * seconds, freq * ratio) for part, ratio in curve], seconds, voice, seed + i))
                 for i, (start, seconds, level, curve) in enumerate(parts)],
                max(start + seconds for start, seconds, _, _ in parts))
    return fade(reverb(x, tail, tail_db, ECHOES, (180, 1500), 1900, seed + 9), tail * 0.45)


def wake():
    voice = Voice((6.5, 14), 8, 12, (1220, 14), (0.37, 2), -31)
    return call(254, [(0, 0.55, 1, bent(RISE, 0.83))], 0.95, -8.4, voice, seed=67)


def end():
    voice = Voice((6.0, 18), 16, 12, (1260, 13), (0.38, 3), -26)
    return call(226, [(0, 1.0, 1, FALL)], 1.2, -11.8, voice, seed=61)


def ack():
    voice = Voice((5.7, 23), 18, 14, (1040, 14), (0.30, 3), -29)
    return call(329, [(0, 0.46, 1, bent(HOOK, 0.81))], 0.68, -10.2, voice, seed=68)


def nack():
    voice = Voice((6.9, 16), 18, 17, (1060, 11), (0.17, 5), -24)
    first, second = (bent(curve, 1.06) for curve in GRUNTS)
    return call(454, [(0, 0.34, 1, first), (0.43, 0.55, 1, second)], 1.18, -9.6, voice, seed=71)


def announce():  # a call and a distant answer
    voice = Voice((6.2, 25), 13, 16, (1100, 9), (0.40, 2), -26)
    first, second = (bent(curve, 1.1) for curve in ARCHES)
    return call(271, [(0, 1.15, 1, first), (1.25, 0.95, 0.5, second)], 1.23, -6.7, voice, seed=72)


def thinking():
    voice = Voice((5.5, 25), 15, 16, (1100, 16), (0.37, 3), -26)
    return call(359, [(0, 0.62, 1, bent(QUESTION, 0.75))], 0.56, -9.6, voice, seed=73)


def thinking_long(seconds=60.0):
    """One clear call, then distant ones with pauses in between. Without the pauses it sounds like a siren."""
    voice = Voice((5.7, 14), 18, 15, (1000, 11), (0.30, 3), -32)

    def distant(freq, length, curve, seed):
        return steep_lowpass(call(freq, [(0, length, 1, bent(curve, 0.55))], 2.0, -5.5, voice, seed), 1000)

    rng = np.random.default_rng(73)
    n = int(RATE * seconds)
    x = np.zeros(n + 5 * RATE)
    last = -1
    for i, (start, length, level) in enumerate(waves(n, 1.07, 1.9, 3.4, 0, -12)[1]):
        last = int(rng.choice([k for k in range(len(SONG)) if k != last]))
        length *= rng.uniform(0.50, 0.62)
        y = distant(300 * rng.uniform(0.72, 1.05), length, SONG[last], 300 + i)
        k = int(RATE * start)
        y = y[:len(x) - k]
        x[k:k + len(y)] += y * level * gain(-loudness(y)) * rng.uniform(0.75, 1)
    x = fade(x[:n], 0.4)
    x *= gain(-55 - mean_loudness(x))
    first = distant(300, 0.75, SONG[0], 73)[:n]
    x[:len(first)] += first * gain(-37.5 - loudness(first))
    return fade(x, 0.05)


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
