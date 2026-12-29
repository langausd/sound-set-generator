"""Sliding notes and a plunger mute, with a wink."""

import numpy as np

from ..acoustic import arrange, bandpass, gain, hz, instrument_set, recurring_theme, smooth, unit
from ..dsp import RATE

# Level over frequency as measured on a real trombone, played loud and at medium volume. Louder is brighter.
CURVE_OCTAVES = np.log2([100, 200, 350, 525, 700, 850, 1050, 1400, 1750, 2100, 2500, 2800, 3500, 4200, 4700, 6000, 8000,
                         16000])
LOUD = np.array([-10, -7, -4.5, -2, 0, -1.5, -3, -5, -5.5, -7.5, -10, -11.5, -14.5, -18, -20, -26, -34, -56])
MEDIUM = np.array([-10, -7, -3, -2, 0, -2.5, -4.5, -9, -14, -19.5, -24, -28.5, -38, -46, -50, -60, -72, -96])
MUTE_CLOSED, MUTE_OPEN = 380, 1700         # Hz, resonance of the plunger mute
SYLLABLE = 0.31                            # seconds per syllable of the muttering theme
THEMES = [("C4", "F4", "Bb3"), ("C4", "F4", "C4"), ("C4", "F4", "D4"), ("C4", "C4", "F4")]


def slide(points, t):
    """Pitch in octaves from [(seconds, note)]: the slide moves smoothly from one note to the next."""
    points = [(s, np.log2(hz(note))) for s, note in points]
    pitch = np.full(len(t), points[0][1])
    for (start, a), (end, b) in zip(points, points[1:]):
        x = np.clip((t - start) / (end - start), 0, 1)
        pitch += (b - a) * x * x * (3 - 2 * x)
    return pitch


def breath(pitch, volume, seconds, brightness=1.0, mute=None, vibrato=None, seed=1):
    """Everything the player does in one breath.

    pitch    [(seconds, note)], see `slide`
    volume   [(seconds, 0 to 1)]
    mute     [(seconds, 0 to 1)] closed to open: "wah"
    vibrato  (start in seconds, Hz, cents)
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    knots = np.arange(0, seconds + 0.08, 0.04)
    cents = 20 * np.exp(-t / 0.02) + np.interp(t, knots, rng.normal(0, 6, len(knots)))
    if vibrato:
        start, rate, depth = vibrato
        cents += depth * np.clip((t - start) / 0.12, 0, 1) * np.sin(2 * np.pi * rate * (t - start))
    octaves = slide(pitch, t) + cents / 1200
    phase = 2 * np.pi * np.cumsum(2 ** octaves) / RATE
    volume = smooth(np.interp(t, *zip(*volume)), 0.008)
    volume *= np.minimum(1, t / 0.004) * np.minimum(1, (t[-1] - t) / 0.012)
    bright = brightness * np.clip(1 + 20 * np.log10(volume + 1e-6) / 9, -0.9, 1)
    opening = np.interp(t, *zip(*mute)) if mute else None

    x = np.zeros(len(t))
    knots = np.arange(0, seconds + 0.05, 0.022)
    for k in range(1, int(15000 / 2 ** octaves.min()) + 1):
        at = octaves + np.log2(k)
        medium = np.interp(at, CURVE_OCTAVES, MEDIUM)
        db = medium + bright * (np.interp(at, CURVE_OCTAVES, LOUD) - medium)
        level = np.where(2 ** at < 16000, gain(db), 0)
        if mute:
            ratio = 2 ** at / (MUTE_CLOSED * (MUTE_OPEN / MUTE_CLOSED) ** opening)
            level = level / np.sqrt((1 - ratio * ratio) ** 2 + (ratio / (2.2 - 0.9 * opening)) ** 2)
        # every overtone wavers on its own, without this it sounds like a synthesizer
        waver = gain(np.interp(t, knots, rng.normal(0, min(2.2, 0.5 + 0.12 * k), len(knots))))
        x += level * waver * np.sin(k * phase + 0.35 * np.sin(k * 1.7))
    air = unit(bandpass(rng.standard_normal(len(t)), 700, 4000))
    tongue = gain(-24) * np.exp(-t / 0.010) * np.minimum(1, t / 0.002)
    return unit(x * volume) + air * (gain(-36) * volume + tongue)


def note(name, seconds, seed, brightness=1.0, start=None):
    """A short single note, optionally sliding in from the note `start`."""
    return breath([(0, start or name), (0.035, name)],
                  [(0, 0.3), (0.02, 0.75), (0.05, 1), (seconds * 0.72, 0.8), (seconds, 0)],
                  seconds, brightness, seed=seed)


def mutter(notes, volumes, openings, seed):
    """Two syllables behind an almost closed mute that opens a little for each of them."""
    first, second, last = notes
    s = SYLLABLE
    return breath([(0, first), (s * 0.3, second), (s + 0.02, second), (s * 1.45, last)],
                  [(0, 0), (s * 0.35, volumes[0]), (s * 0.97, 0.5), (s * 1.35, volumes[1]), (s * 1.97, 0)], 2 * s, 0.55,
                  [(0, 0.02), (s * 0.4, openings[0]), (s * 0.96, 0.04), (s * 1.4, openings[1]), (s * 1.96, 0.04)],
                  seed=seed)


def wake():
    return breath([(0.07, "C4"), (0.25, "F4")],
                  [(0, 0.2), (0.03, 0.38), (0.08, 0.55), (0.16, 0.78), (0.26, 1), (0.38, 0.95), (0.45, 0)], 0.45, seed=4)


def end():
    return breath([(0.08, "F4"), (0.32, "C4")],
                  [(0, 0.2), (0.03, 0.42), (0.08, 0.75), (0.13, 1), (0.22, 0.92), (0.38, 0.55), (0.50, 0)], 0.50, 0.8,
                  seed=5)


def ack():  # "ba-dap"
    return arrange([(0, 0.85, note("C4", 0.095, 14, 0.8)), (0.115, 1, note("F4", 0.19, 15, start="E4"))], 0.31)


def nack():  # "wah-wah"
    first = breath([(0.04, "Eb4"), (0.20, "D4")], [(0, 0.25), (0.03, 0.6), (0.08, 1), (0.15, 0.8), (0.21, 0)], 0.21,
                   mute=[(0, 0.05), (0.09, 1), (0.13, 0.95), (0.21, 0.2)], seed=6)
    second = breath([(0.10, "C4"), (0.40, "Bb3")], [(0, 0.25), (0.03, 0.6), (0.09, 1), (0.24, 0.85), (0.42, 0)], 0.42,
                    mute=[(0, 0.05), (0.12, 1), (0.22, 0.9), (0.42, 0.15)], vibrato=(0.12, 6, 28), seed=7)
    return np.concatenate([first, np.zeros(int(RATE * 0.045)), second])


def announce():  # a small fanfare with a chord at the end
    def held(name, seed):
        return breath([(0, name)], [(0, 0.3), (0.03, 0.7), (0.08, 0.9), (0.30, 1), (0.50, 0.8), (0.68, 0)], 0.68,
                      vibrato=(0.22, 5.6, 14), seed=seed)

    run = [(0, 0.8, note("C4", 0.115, 16)), (0.13, 0.85, note("F4", 0.115, 17)), (0.26, 0.9, note("A4", 0.115, 18))]
    chord = [(0.39, 0.62, held("C5", 19)), (0.39, 0.5, held("A4", 20)), (0.39, 0.5, held("F4", 22))]
    return arrange(run + chord, 1.08)


def thinking():
    return mutter(THEMES[0], (0.8597, 0.8184), (0.5536, 0.5), seed=2)


def thinking_long(seconds=60.0):
    def play(variation, i):
        if i == 0:
            return thinking()
        rng = np.random.default_rng(121 + i)
        volumes = rng.uniform(0.85, 1, 2)
        return mutter(THEMES[variation], volumes, (rng.uniform(0.35, 0.55), rng.uniform(0.4, 0.6)), 121 + i)

    return recurring_theme(seconds, play, [0, 0, 1, 0, 2, 3, 0])


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
