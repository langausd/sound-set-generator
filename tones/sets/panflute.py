"""Breathy pan flute, calm and close to nature."""

import numpy as np

from ..acoustic import (arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme, reverb, unit)
from ..dsp import RATE

# Level of the partials in dB, measured on a siku, the pan flute of the Andes. A stopped pipe favors the odd ones.
PARTIALS = (0, -17, -9, -26, -16, -30, -23, -33, -29)
AIR, HISS = -12, -19                    # dB, breath resonating in the pipe and escaping past its edge
CHIFF = 7                               # dB, how much louder the breath is when a note starts
ROOM = [(0.031, -10), (0.053, -13)]     # (seconds, dB)
VALLEY = [(0.80, 2)]                    # echo of the call before an announcement, it waits until the call is over
THEMES = [  # four notes that fall and then ask, and variations
    ["F#5", "E5", "A4", "B4"],
    ["F#5", "E5", "A4", "D5"],
    ["E5", "F#5", "A4", "B4"],
    ["F#5", "E5", "A4", "B4", "E5"],
    ["A5", "F#5", "E5", "B4"],
]
THEME_STARTS = (0, 0.17, 0.34, 0.60, 1.02)
THEME_SECONDS = (0.19, 0.19, 0.28, 0.55, 0.40)


def pipe(note, seconds, seed, attack=0.045, scoop=45, vibrato=0.0, sway=0, fading=0, partials=PARTIALS, air=0):
    """Blow one pipe.

    attack   seconds until the tone has built up, the breath is there earlier
    scoop    cents the note starts too low
    vibrato  0 to 1, comes from the breath and sets in after a quarter of a second
    sway     cents, the hand gently rocks the pipes: the pitch moves, the loudness hardly does
    fading   share of the breath that is gone at the end of a held note
    air      dB more or less breath
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    freq = hz(note)
    release = min(0.07, seconds * 0.35)
    breath = np.minimum(1, t / 0.008) * np.clip((seconds - t) / release, 0, 1) ** 1.2
    breath = breath * (1 - fading * np.clip((t - 0.25) / max(0.01, seconds - 0.25), 0, 1) ** 1.5)
    swing = vibrato * np.clip((t - 0.22) / 0.25, 0, 1) * np.sin(2 * np.pi * 5.3 * (t - 0.22))
    knots = np.arange(0, seconds + 0.1, 0.05)
    cents = -scoop * np.exp(-t / 0.045) + 14 * swing + np.interp(t, knots, rng.normal(0, 3, len(knots)))
    cents -= 35 * np.clip(1 - (seconds - t) / release, 0, 1) ** 2       # the pitch sags with the breath
    pace = 4.7 + 0.2 * (seed % 3) + 0.4 * np.sin(5 * t)                # Hz, never quite regular
    rocking = np.clip((t - 0.30) / 0.30, 0, 1) * np.sin(2 * np.pi * np.cumsum(pace) / RATE) * (sway > 0)
    cents += sway * rocking
    phase = 2 * np.pi * np.cumsum(freq * 2 ** (cents / 1200)) / RATE
    pressure = breath * (1 + 0.28 * swing + 0.08 * rocking)

    tone = np.zeros(len(t))
    for k, db in enumerate(partials, 1):
        if freq * k < 15000:
            speed = attack * (1 if k == 1 else 0.55)            # the overtones speak first
            build_up = 1 - np.exp(-(t / speed) ** 2)
            brightness = pressure ** (1 + 0.35 * (k - 1))       # and disappear first
            tone += gain(db) * build_up * brightness * np.sin(k * phase + rng.uniform(0, 6.28) * (k > 1))
    spectrum = np.fft.rfft(rng.standard_normal(len(t)))
    f = np.fft.rfftfreq(len(t), 1 / RATE)
    pipe_modes = sum(gain(-4 * i) / (1 + ((f - freq * k) / (freq * 0.07)) ** 2) for i, k in enumerate((1, 3, 5, 7)))
    resonant = unit(np.fft.irfft(spectrum * pipe_modes, len(t))) * gain(AIR)
    hiss = unit(bandpass(rng.standard_normal(len(t)), 2000, 7000)) * gain(HISS)
    noise = (resonant + hiss) * gain(air) * pressure * (1 + (gain(CHIFF) - 1) * np.exp(-t / 0.028))
    return tone / np.sqrt(0.5) + noise


def play(notes, seconds, seed, tail=0.35, tail_db=-15, echoes=ROOM):
    """notes = [(start in seconds, seconds, note, level, options of `pipe`)]"""
    x = arrange([(start, level, pipe(note, length, seed + i, **options))
                 for i, (start, length, note, level, options) in enumerate(notes)], seconds)
    return fade(reverb(x, tail, tail_db, echoes, (350, 4500), 6000, seed), tail * 0.7)


def glide(names, step, first=0.0, level=0.55, change=0.06):
    """Run along the pipes, every one is touched only briefly. The level changes by `change` from pipe to pipe."""
    return [(first + i * step, step * 1.6, name, level + change * i, dict(attack=0.016, scoop=15))
            for i, name in enumerate(names)]


def wake():
    return play(glide(["D5", "E5", "F#5", "A5"], 0.034) + [(0.136, 0.19, "D6", 1, dict(attack=0.034, scoop=35))],
                0.33, 1, tail=0.15)


def end():
    return play(glide(["D6", "A5", "F#5", "E5"], 0.042) + [(0.168, 0.22, "D5", 1, dict(attack=0.04, scoop=20))],
                0.39, 2, tail=0.18)


def ack():
    quick = dict(attack=0.020, scoop=20)
    return play([(0, 0.095, "A5", 0.75, quick), (0.085, 0.095, "F#5", 0.7, quick),
                 (0.175, 0.28, "D6", 1, dict(attack=0.034, scoop=30))], 0.46, 11, tail=0.20)


def nack():  # like a hummed "uh-uh": a lively slide down the pipes, then a long low note slurred from the next pipe
    quick, held = dict(attack=0.016, scoop=15), dict(attack=0.030, scoop=0)
    return play(glide(["A5", "G5", "F#5", "E5"], 0.028, 0, 1, -0.04)
                + [(0.112, 0.075, "D5", 0.85, dict(attack=0.020, scoop=15)),
                   (0.262, 0.060, "G4", 1, quick), (0.296, 0.36, "F#4", 1.15, held)], 0.656, 5, tail=0.18)


def announce():  # a call across the valley, the echo answers
    held = dict(attack=0.06, scoop=60, fading=0.6)
    return play([(0, 0.17, "A5", 0.8, {}), (0.17, 0.17, "B5", 0.85, {}), (0.34, 0.70, "D6", 1, dict(held, sway=12)),
                 (0.36, 0.68, "A5", 0.45, dict(held, sway=7))], 1.06, 12, tail=1.3, tail_db=-14, echoes=VALLEY)


def thinking():
    names = ["D5", "F#5", "E5", "A5", "F#5"]
    return play([(i * 0.115, 0.12, name, 0.9, dict(attack=0.022, scoop=25)) for i, name in enumerate(names)], 0.62, 21,
                tail=0.15)


def thinking_long(seconds=60.0):
    def entry(variation, i):
        names = THEMES[variation]
        notes = [(THEME_STARTS[k], THEME_SECONDS[k], name, 1 if k < 4 else 0.5, dict(scoop=30, vibrato=0.7 * (k == 3)))
                 for k, name in enumerate(names)]
        return play(notes, 1.45, 140 + 10 * i, tail=0.6)

    return recurring_theme(seconds, entry, [0, 0, 1, 0, 2, 3, 0, 4], first=-33)


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
