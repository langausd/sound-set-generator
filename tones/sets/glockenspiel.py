"""Bright metal bars, clear and friendly."""

import numpy as np

from ..acoustic import arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme
from ..dsp import RATE

# Partials as measured on real bars. The higher the bar, the closer together: `height` is 0 at A5 and 1 a tenth above.
HEIGHTS = (0, 0.65, 1, 1.4)
PARTIALS = [  # (ratio, its change with the height, dB at HEIGHTS, time constant in seconds)
    (1, 0, (0, 0, 0, 0), 1.5),
    (3.17, -0.25, (-12, -12, -12, -12), 0.085),
    (6.55, -0.95, (2, 2, -13, -20), 0.034),
    (6.62, -0.95, (-1, -1, -15, -22), 0.030),
    (8.90, -0.30, (-17, -17, -17, -17), 0.07),
    (14.4, -1.70, (-18, -18, -18, -18), 0.14),
]
THEME_STARTS = (0, 0.15, 0.30, 0.50, 0.74)
STROKE_LEVELS = (0.8, 0.9, 0.78, 1, 0.45)
THEMES = [  # four notes that end like a question, and variations
    ["C6", "G6", "D6", "E6"],
    ["C6", "G6", "E6", "D6"],
    ["C6", "A6", "D6", "E6"],
    ["C6", "G6", "D6", "E6", "G6"],
    ["C6", "G6", "D6", "C6"],
]


def bar(freq, seconds, damping, hardness, rng):
    """One stroke. `damping` is the time constant of the hand on the bar, `hardness` (0 to 1) that of the mallet."""
    t = np.arange(int(RATE * seconds)) / RATE
    height = np.clip(np.log2(freq / 880) / 1.25, -0.2, 1.4)
    x = np.zeros(len(t))
    for i, (ratio, change, levels, decay) in enumerate(PARTIALS):
        ratio = ratio + change * height
        if freq * ratio < 18000:
            db = np.interp(height, HEIGHTS, levels) - (1 - hardness) * 14 * np.log2(ratio) / 2.7
            phase = rng.uniform(0, 6.28) if i else 0
            x += gain(db) * np.sin(2 * np.pi * freq * ratio * t + phase) * np.exp(-t * (1 / decay + 1 / damping))
    a = int(RATE * 0.0004)
    x[:a] *= np.linspace(0, 1, a)
    k = int(RATE * 0.0025)
    click = rng.standard_normal(k) * np.exp(-np.arange(k) / RATE / 0.0006)
    x[:k] += bandpass(click, 2500, 9000) * 0.5 * hardness
    return x


def strike(strokes, seconds, hardness=1.0, seed=1):
    """strokes = [(start in seconds, note, level, damping in seconds)]"""
    rng = np.random.default_rng(seed)
    parts = [(start, level, bar(hz(note), seconds - start, damping, hardness, rng))
             for start, note, level, damping in strokes]
    return fade(arrange(parts, seconds), 0.06)


def wake():
    return strike([(0, "C6", 0.75, 0.14), (0.048, "E6", 0.8, 0.14), (0.096, "G6", 0.85, 0.14), (0.144, "C7", 1, 0.13)],
                  0.56)


def end():
    return strike([(0, "C7", 0.8, 0.18), (0.07, "G6", 0.85, 0.19), (0.14, "E6", 0.85, 0.19), (0.21, "C6", 1, 0.19)],
                  0.95, 0.7, seed=2)


def ack():
    return strike([(0, "G6", 0.7, 0.09), (0.05, "E6", 0.7, 0.09), (0.135, "C7", 1, 0.15)], 0.62, 0.9, seed=11)


def nack():
    return strike([(0, "F6", 0.8, 0.055), (0.065, "D6", 1, 0.07), (0.25, "B5", 0.85, 0.055), (0.315, "Ab5", 1.05, 0.10)],
                  0.75, 0.6, seed=3)


def announce():  # two calm double strokes
    return fade(strike([(0, "C6", 0.85, 0.5), (0.004, "G6", 0.75, 0.45), (0.34, "E6", 0.9, 0.55),
                        (0.344, "C7", 0.9, 0.45)], 1.9, 0.7, seed=12), 0.5)


def thinking():
    notes = ["C6", "E6", "G6", "E6", "D6", "G6", "E6", "A6"]
    return strike([(i * 0.055, note, 0.8 + 0.03 * i, 0.075) for i, note in enumerate(notes)], 0.70, 0.4, seed=13)


def thinking_long(seconds=60.0):
    def play(variation, i):
        notes = THEMES[variation]
        last = len(notes) - 1
        strokes = [(THEME_STARTS[k], note, STROKE_LEVELS[k], 0.30 if k == last else 0.20) for k, note in enumerate(notes)]
        return fade(strike(strokes, THEME_STARTS[last] + 1.25, 0.7, seed=101 + i), 0.4)

    return recurring_theme(seconds, play, [0, 0, 1, 0, 2, 3, 0, 4])


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
