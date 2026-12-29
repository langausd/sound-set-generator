"""Japanese garden with water drops, bamboo and a singing bowl."""

import numpy as np

from ..acoustic import arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme, smooth, unit
from ..dsp import RATE

# The buried jar of a water harp (suikinkutsu) has a few fixed resonances, and each drop wakes up one of them most.
# In a real one they were 2.5 to 3.3, 5, 7.3, 10.1 and 10.8 semitones above the lowest, nearly a pentatonic scale.
JAR = ("D6", "F6", "G6", "A6", "C7", "D7")
# Bamboo tube on a stone, as measured: (ratio to the main vibration, dB, time constant in seconds)
# With more noise it sounds like clapping hands, with a longer main tone like a xylophone.
BAMBOO = [(1, 0, 0.027), (1.48, -3, 0.012), (1.60, -11, 0.014), (1.87, -4.5, 0.016), (2.45, -13, 0.008),
          (2.90, -10, 0.007), (3.32, -12, 0.008), (5.20, -20, 0.004)]
BOWL = [(1, 0), (2.66, -12), (4.8, -8), (7.4, -16), (10.6, -23)]


def drop(note, seconds, seed):
    """A drop falls into the jar: its bubble goes "plop" with a rising pitch, and the jar rings along."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    x = np.zeros(len(t))
    for name in JAR:
        level = 0 if name == note else rng.uniform(-23, -13)
        ring = 0.1 * (1200 / hz(name)) ** 0.4
        for share, detune in ((0.85, 1), (0.15, 1.003)):        # a jar is never quite round
            tone = np.sin(2 * np.pi * hz(name) * detune * t + rng.uniform(0, 6.28))
            x += share * gain(level - 6) * tone * np.exp(-t / ring)
    x *= 1 - np.exp(-t / 0.004)
    bubble = hz(note) * (0.375 + 0.11 * np.clip((t - 0.017) / 0.041, 0, 1.3))
    x += np.sin(2 * np.pi * np.cumsum(bubble) / RATE) * np.exp(-t / 0.032) * np.minimum(1, t / 0.0025)
    return x + gain(-28) * unit(bandpass(rng.standard_normal(len(t)), 2500, 8000)) * np.exp(-t / 0.004)


def plop(low, high, swell, seconds, seed):
    """A drop falls into still water. The bubble it leaves starts softly, swells while its pitch climbs, and bursts.

    low, high   pitch in Hz at the start and at the loudest moment
    swell       seconds until then. A bubble that is loudest right at the start sounds like a shot.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    part = t / swell
    pitch = low * (high / low) ** (np.minimum(part, 1.15) ** 2.2)
    level = (0.3 + 0.7 * np.minimum(part, 1) ** 1.5) * np.sin(np.pi / 2 * np.minimum(1, t / min(0.01, swell / 3))) ** 2
    level = smooth(level * np.exp(-(t - swell).clip(0) / 0.007), 0.006)
    splash = unit(bandpass(rng.standard_normal(len(t)), 1500, 6000))
    return (np.sin(2 * np.pi * np.cumsum(pitch) / RATE) + gain(-44) * splash) * level


def knock(freq, seconds, seed):
    """A bamboo tube tips over and hits a stone: "tock"."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    x = gain(-8) * unit(bandpass(rng.standard_normal(len(t)), 900, 4500)) * np.exp(-t / 0.006)
    for ratio, db, ring in BAMBOO:
        x += gain(db) * np.sin(2 * np.pi * freq * ratio * t + rng.uniform(0, 6.28)) * np.exp(-t / ring)
    return fade(x * np.minimum(1, t / 0.0006), 0.05)


def bowl(note, seconds, seed):
    """A singing bowl on a cushion, struck with a felt mallet."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    x = gain(-22) * unit(bandpass(rng.standard_normal(len(t)), 150, 900)) * np.exp(-t / 0.012)
    for i, (ratio, db) in enumerate(BOWL):
        for share, beat in ((0.86, 0), (0.14, 2.4 + i)):
            tone = np.sin(2 * np.pi * (hz(note) * ratio + beat) * t + rng.uniform(0, 6.28))
            x += share * gain(db) * tone * np.exp(-t / (1.1 / ratio ** 0.55))
    return x * np.minimum(1, t / 0.006)


def water(drops, seconds, seed, tail=0.12):
    """Drops that fall into the jar. drops = [(start in seconds, note, level)]"""
    parts = [(start, level, drop(note, seconds - start, seed + i)) for i, (start, note, level) in enumerate(drops)]
    return fade(arrange(parts, seconds), tail)


def low(seed):
    return plop(420, 740, 0.06, 0.2, seed)


def high(seed):
    return plop(680, 930, 0.04, 0.2, seed)


def wake():
    return arrange([(0, 0.62, low(1)), (0.12, 1, high(2))], 0.40)


def end():
    return arrange([(0, 0.62, high(11)), (0.10, 1, low(12))], 0.40)


def ack():
    """Bamboo first: with two drops it was too easily taken for `wake`."""
    return arrange([(0, 0.9, knock(860, 0.3, 21)), (0.10, 1, knock(740, 0.3, 22)), (0.21, 1.1, high(23))], 0.45)


def nack():
    beats = [(0, 0.8, 760), (0.085, 0.9, 640), (0.265, 1, 480)]
    parts = [(start, level, knock(freq, 0.4, 31 + i)) for i, (start, level, freq) in enumerate(beats)]
    return fade(arrange(parts, 0.60), 0.1)


def announce():
    return fade(bowl("C4", 2.2, 41), 0.9)


def thinking():
    return water([(0, "A6", 0.8), (0.13, "G6", 0.8), (0.31, "C7", 1), (0.42, "A6", 0.7)], 0.80, 51)


THEMES = [
    [(0, "A6", 0.9), (0.21, "G6", 0.8), (0.52, "D6", 0.9), (0.70, "F6", 1)],
    [(0, "A6", 0.9), (0.21, "G6", 0.8), (0.52, "F6", 1)],
    [(0, "C7", 0.8), (0.17, "A6", 0.9), (0.55, "D6", 0.9), (0.73, "F6", 1)],
]


def thinking_long(seconds=60.0):
    def entry(variation, i):
        x = water(THEMES[variation % 10], 1.6, 100 + 10 * i, 0.3)
        if variation >= 10:             # now and then the bamboo tube is full of water and tips over
            x += arrange([(1.05, 0.5, knock(640, 0.4, 100 + i))], 1.6)
        return x

    return recurring_theme(seconds, entry, [0, 1, 10, 2, 0, 11, 2, 0, 11], first=-33)


SOUNDS = instrument_set(thinking_long, softer=dict(wake=2.5, end=2.5, ack=1, nack=2), wake=wake, end=end, ack=ack,
                        nack=nack, announce=announce, thinking=thinking)
