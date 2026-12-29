"""Warm, soft synthesizer chord."""

import numpy as np

from ..acoustic import arrange, fade, gain, hz, instrument_set, mean_loudness, steep_lowpass, unit, waves
from ..dsp import RATE

CHORD = ["Eb3", "Bb3", "F4", "G4", "Bb4", "Eb5"]
PAD = [["Eb3", "Bb3", "F4", "G4"], ["Ab3", "C4", "Eb4", "G4"], ["C4", "Eb4", "G4", "Bb4"], ["Bb3", "Eb4", "F4", "Bb4"]]
DETUNE = (-7, 0, 6.5)       # cents
ATTACK = 0.018              # seconds
CUTOFFS = (500, 1000, 2000, 4000)


def saws(freq, length, rng, highest=9000):
    """Slightly detuned sawtooth waves."""
    t = np.arange(length) / RATE
    x = np.zeros(length)
    for cents in DETUNE:
        f = freq * 2 ** (cents / 1200)
        phase = rng.uniform(0, 6.28)
        x += sum(np.sin(2 * np.pi * f * k * t + k * phase) / k for k in range(1, int(highest / f) + 1))
    return x


def sweep(x, cutoff):
    """Low-pass with a moving cutoff (Hz for every sample), blended from copies filtered at CUTOFFS."""
    copies = [steep_lowpass(x, f) for f in CUTOFFS]
    position = np.clip(np.log2(cutoff / CUTOFFS[0]), 0, 2.999)
    index = position.astype(int)
    share = position - index
    return (1 - share) * np.choose(index, copies[:3]) + share * np.choose(index, copies[1:])


def strum(notes, seconds, spread, ring, bright=2600, dark=700, closing=0.35, bell=-15, release=0.1, sag=0, seed=41):
    """A chord whose filter opens quickly and closes slowly, with a touch of a bell.

    spread   seconds from one note to the next
    ring     time constant of the notes in seconds
    bright, dark, closing  cutoff in Hz when open and when closed, time constant in between
    bell     dB
    release  seconds, fade at the end
    sag      cents the pitch has dropped by the end
    """
    rng = np.random.default_rng(seed)
    n = int(RATE * seconds)
    out = np.zeros(n)
    t = np.arange(n) / RATE
    for i, note in enumerate(notes):
        k = int(RATE * spread * i)
        u = t[:n - k]
        freq = hz(note)
        cutoff = dark * (bright / dark) ** (np.exp(-u / closing) * (1 - np.exp(-u / 0.012)))
        x = sweep(saws(freq, n - k, rng), cutoff) * np.minimum(1, u / ATTACK) ** 1.3 * np.exp(-u / ring)
        strike = np.sin(4 * np.pi * freq * u + 1.2 * np.exp(-u / 0.08) * np.sin(14 * np.pi * freq * u))
        x += 3 * gain(bell) * strike * np.exp(-u / 0.16) * np.minimum(1, u / 0.002)
        out[k:] += x * (1.15 if i == 0 else 1) / (1 + 0.12 * i)
    if sag:
        out = np.interp(np.cumsum(2 ** (-sag / 1200 * (t / seconds) ** 1.5)), np.arange(n), out)
    return fade(out, release)


def pad(notes, seconds, rng):
    """A soft chord that opens and closes once."""
    n = int(RATE * seconds)
    opening = np.sin(np.pi * np.arange(n) / n) ** 2
    x = sum(saws(hz(note), n, rng, highest=3600) for note in notes)
    return steep_lowpass(x, 650) * (1 - opening) + steep_lowpass(x, 1500) * opening


def wake():
    return strum(CHORD, 0.62, 0.013, 0.22, 6500, 1500, 0.25, release=0.12)


def end():
    return strum(["G4", "Eb4", "Bb3", "Eb3"], 0.85, 0.030, 0.26, 3800, 900, 0.18, -20, 0.2, seed=42)


def ack():
    return arrange([(0, 0.8, strum(["Ab3", "Eb4", "C5"], 0.13, 0.003, 0.10, 5000, 1400, 0.08, -22, 0.04, seed=47)),
                    (0.12, 1, strum(["Eb3", "Bb3", "G4", "Eb5"], 0.42, 0.004, 0.16, 6500, 1400, 0.16, -17, 0.14, seed=48))],
                   0.54)


def nack():
    return arrange([(0, 1, strum(["C4", "Eb4", "G4"], 0.20, 0.004, 0.16, 3600, 1100, 0.08, -30, 0.05, 40, seed=43)),
                    (0.25, 1, strum(["Ab3", "B3", "Eb4"], 0.40, 0.004, 0.20, 2600, 800, 0.10, -32, 0.14, 60, seed=44))],
                   0.66)


def announce():
    return strum(CHORD, 1.9, 0.030, 0.6, 7000, 1100, 0.5, -17, 0.7, seed=45)


def thinking():
    return arrange([(i * 0.085, 1, strum([note], 0.30, 0, 0.08, 1900, 800, 0.06, -24, 0.08, seed=90 + i))
                    for i, note in enumerate(["Eb4", "G4", "Bb4", "F4", "G4"])], 0.66)


def thinking_long(seconds=60.0):
    """Soft chords that breathe in and out, slower and quieter over time."""
    rng = np.random.default_rng(81)
    envelope, breaths = waves(int(RATE * seconds), 0.02, 1.0, 3.0, -12, -24)
    x = np.zeros(len(envelope))
    for i, (start, length, _) in enumerate(breaths):
        k = int(RATE * start)
        y = unit(pad(PAD[i % len(PAD)], length, rng))[:len(x) - k]
        x[k:k + len(y)] += y
    x *= envelope
    return fade(x * gain(-55 - mean_loudness(x)), 0.05)


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
