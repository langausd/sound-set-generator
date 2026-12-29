"""A whole orchestra in small gestures, from the harp to the timpani."""

import numpy as np

from ..acoustic import (arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme, reverb, steep_lowpass, unit)
from ..dsp import RATE
from .glockenspiel import strike
from .panflute import pipe
from .trombone import breath, slide

# Timbre as level in dB at these frequencies, measured on real instruments. It belongs to the body, not to the note.
CURVE_HZ = (60, 130, 200, 300, 500, 800, 1250, 2000, 3000, 5000, 8000, 12000)
VIOLIN = (-30, -20, -6, 0, -1, -4, -13, -11, -15, -21, -33, -48)
CELLO = (-5, 0, 0, -8, -12, -10, -18, -21, -30, -44, -54, -66)
CLARINET = (-10, -4, -2, -2, -2, -1, -5, -22, -33, -48, -64, -75)
BASSOON = (-28, -19, -12, -14, 0, -14, -22, -34, -42, -48, -60, -72)
FLUTE = (0, -2, -17, -21, -27, -33, -38, -44)                   # level of the partials
# Vibrations of a kettledrum as given in the literature: (frequency ratio, dB, time constant in seconds)
TIMPANI = [(1, 0, 0.55), (1.5, -4, 0.42), (1.98, -9, 0.30), (2.44, -13, 0.22), (2.9, -18, 0.16), (0.85, -8, 0.07)]
HALL = [(0.019, -12), (0.037, -13), (0.061, -15)]               # early reflections: (seconds, dB)
THEME_STARTS = (0, 0.17, 0.34, 0.58, 0.82)
THEME_ACCENTS = (0.8, 0.9, 0.8, 1, 0.5)
SOLOIST = 77                                                    # seed of the solo violin, it is the same one every time


def saw(phase, step):
    """Sawtooth without the aliasing of a hard edge (polyBLEP). `step` is the phase per sample."""
    p = phase % 1
    x = 2 * p - 1
    after, before = p < step, p > 1 - step
    a, b = p[after] / step[after], (p[before] - 1) / step[before]
    x[after] -= 2 * a - a * a - 1
    x[before] -= b * b + 2 * b + 1
    return x


def body(f, curve, rng):
    """Response of one wooden instrument: its measured timbre, broken up by many narrow resonances."""
    grid = np.arange(20.0, 12000)
    lowest = 60 if curve is CELLO else 180
    response = np.zeros(len(grid), complex)
    for mode in np.exp(np.arange(np.log(lowest), np.log(9000), 0.055)):
        mode *= rng.uniform(0.97, 1.03)
        response += rng.choice([-1, 1]) * rng.uniform(0.4, 1.2) / (1 + 60j * (grid / mode - mode / grid))
    response /= np.sqrt((np.abs(response[grid > 200]) ** 2).mean())
    response *= gain(np.interp(np.log2(grid), np.log2(CURVE_HZ), curve)) * grid / 500       # a sawtooth falls with 1/f
    return np.interp(f, grid, response, 0, 0)


def strings(curve, notes, seconds, volume, seed, players=6):
    """A section: everybody is a little out of tune and late and has a vibrato and an instrument of their own.

    notes = [name, or [(seconds, name)] to play several notes in one stroke]
    volume = [(seconds, 0 to 1)], louder is brighter
    """
    rng = np.random.default_rng(seed)
    n = int(RATE * (seconds + 0.12))        # the wood rings on after the last stroke
    t = np.arange(n) / RATE
    f = np.fft.rfftfreq(2 * n, 1 / RATE)
    knots = np.arange(0, seconds + 0.2, 0.03)
    x = np.zeros(n)
    for note in notes:
        freq = 2 ** slide([(0, note)] if isinstance(note, str) else note, t)
        for _ in range(players):
            vibrato = np.sin(2 * np.pi * rng.uniform(5.2, 6.6) * t + rng.uniform(0, 6.28))
            vibrato *= np.clip((t - 0.03) / 0.12, 0, 1)
            cents = (rng.normal(0, 6) + np.interp(t, knots, rng.normal(0, 7, len(knots)))
                     + 25 * rng.uniform(0.6, 1.3) * vibrato - rng.uniform(5, 35) * np.exp(-t / 0.03))
            step = freq * 2 ** (cents / 1200) / RATE
            bow = np.interp(t - rng.uniform(0, 0.018), *zip(*volume))
            bow *= gain(np.interp(t, knots, rng.normal(0, 2, len(knots))))
            tone = np.fft.rfft(saw(rng.uniform() + np.cumsum(step), step) * bow, 2 * n)
            x += np.fft.irfft(tone * body(f, curve, rng), 2 * n)[:n]
    loud = np.interp(t, *zip(*volume))
    x = unit(x * loud + steep_lowpass(x, 1200) * (1 - loud)) * np.minimum(1, t / 0.005)
    return fade(x + unit(bandpass(rng.standard_normal(n), 1500, 6000)) * gain(-36) * loud, 0.1)


def stroke(seconds, attack=0.03, release=0.09):
    """Volume of a single note."""
    return [(0, 0), (attack, 0.9), (attack * 2.5, 1), (seconds - release, 0.75), (seconds, 0)]


def horns(notes, seconds, volume, seed):
    """Trombones with a hand in the bell: darker above 900 Hz."""
    x = sum(breath([(0, note)], volume, seconds, 0.35, seed=seed + 10 * i + j)
            for i, note in enumerate(notes) for j in range(2))
    return unit(steep_lowpass(x, 900) + 0.45 * (x - steep_lowpass(x, 900)))


def reed(curve, note, seconds, seed, even=0, attack=0.008):
    """Clarinet or bassoon. The even partials are weaker by `even` / number of the partial, in dB."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    knots = np.arange(0, seconds + 0.05, 0.025)
    cents = np.interp(t, knots, rng.normal(0, 4, len(knots))) - 15 * np.exp(-t / 0.015)
    phase = 2 * np.pi * np.cumsum(hz(note) * 2 ** (cents / 1200)) / RATE
    x = np.zeros(len(t))
    for k in range(1, int(9000 / hz(note)) + 1):
        db = np.interp(np.log2(hz(note) * k), np.log2(CURVE_HZ), curve) - even / k * (k % 2 == 0)
        waver = np.interp(t, knots, rng.normal(0, min(2, 0.4 + 0.12 * k), len(knots)))
        speaks = 1 - np.exp(-(t / attack) ** 1.5 * (1 + 0.1 * k))
        x += gain(db + waver) * np.sin(k * phase + rng.uniform(0, 6.28)) * speaks
    return unit(x) * np.clip((seconds - t) / min(0.06, seconds * 0.4), 0, 1) ** 1.3


def clarinet(note, seconds, seed):
    return reed(CLARINET, note, seconds, seed, even=70, attack=0.02)


def bassoon(note, seconds, seed):
    return reed(BASSOON, note, seconds, seed)


def horn(note, seconds, seed):
    return horns([note], seconds, stroke(seconds, 0.025, seconds * 0.4), seed)


def violin(notes, seconds, seed):
    """A single violin plays the theme in one stroke of the bow, with a dip before every new note."""
    names = notes.split()
    path, volume = [(0, names[0])], [(0, 0), (0.05, 0.6)]
    for start, before, name in zip(THEME_STARTS[1:], names, names[1:]):
        path += [(start - 0.02, before), (start + 0.01, name)]
        volume += [(start - 0.03, 0.5), (start, 0.3), (start + 0.04, 0.6)]
    return strings(VIOLIN, [path], seconds, volume + [(seconds - 0.2, 0.6), (seconds, 0)], SOLOIST, players=1)


def bells(note, seconds, seed):
    return strike([(0, note, 1, 0.22)], seconds, 0.3, seed)


def flute(note, seconds, seed):
    return pipe(note, seconds, seed, scoop=10, vibrato=0.7, partials=FLUTE, air=-9)


def pizzicato(note, seconds, seed, players=4):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    ring = 0.30 * (130 / hz(note)) ** 0.75
    out = np.zeros(len(t))
    for _ in range(players):
        freq = hz(note) * 2 ** (rng.normal(0, 5) / 1200)
        finger = rng.uniform(0.17, 0.27)                                        # where the string is plucked
        x = unit(bandpass(rng.standard_normal(len(t)), 150, 2500)) * 0.75 * np.exp(-t / 0.007)      # knock of the wood
        for k in range(1, int(7000 / freq) + 1):
            level = gain(-13 * np.log2(k) + rng.normal(0, 3) * (k > 1))
            level *= abs(np.sin(np.pi * k * finger)) / np.sin(np.pi * finger)
            wave = np.sin(2 * np.pi * freq * k * t + rng.uniform(0, 6.28) * (k > 1))
            x += level * wave * np.exp(-t / ring * (0.55 + 0.45 * k))
        late = int(RATE * rng.uniform(0, 0.012))
        out[late:] += (x * np.minimum(1, t / 0.0012))[:len(x) - late] * rng.uniform(0.8, 1.1)
    return fade(out / np.sqrt(players), 0.12)


def harp(note, seconds, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    freq = hz(note)
    x = np.zeros(len(t))
    for k in range(1, int(9000 / freq) + 1):
        level = gain(-9 * np.log2(k)) * abs(np.sin(np.pi * k * 0.37)) / np.sin(np.pi * 0.37)
        beat = 1 + 0.25 * np.sin(2 * np.pi * rng.uniform(1, 4) * t + rng.uniform(0, 6.28))
        x += level * beat * np.sin(2 * np.pi * freq * k * (1 + 6e-5 * k * k) * t) * np.exp(-t / 0.9 * (0.6 + 0.4 * k))
    x += unit(bandpass(rng.standard_normal(len(t)), 150, 1200)) * 0.3 * np.exp(-t / 0.012)
    return fade(x * np.minimum(1, t / 0.002), 0.2)


def timpani(note, seconds, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    phase = 2 * np.pi * hz(note) * (t + 0.0006 * (1 - np.exp(-t / 0.05)))
    x = sum(gain(db) * np.sin(ratio * phase + rng.uniform(0, 6.28)) * np.exp(-t / ring) for ratio, db, ring in TIMPANI)
    x += unit(bandpass(rng.standard_normal(len(t)), 60, 500)) * 1.6 * np.exp(-t / 0.03)            # the felt mallet
    return fade(x * np.minimum(1, t / 0.004), 0.2)


def triangle(seconds, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    modes = [(4170, -4, 0.30), (6240, 0, 0.35), (8930, -3, 0.22), (11800, -8, 0.15)]      # (Hz, dB, time constant)
    x = sum(gain(db) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * np.exp(-t / ring) for f, db, ring in modes)
    return x * np.minimum(1, t / 0.001)


def cymbal(swell, seconds, seed):
    """Suspended cymbal: grows for `swell` seconds, then rings on."""
    t = np.arange(int(RATE * seconds)) / RATE
    volume = np.where(t < swell, (t / swell) ** 3, np.exp(-(t - swell) / 0.35))
    return unit(bandpass(np.random.default_rng(seed).standard_normal(len(t)), 4500, 11000)) * volume


def hall(parts, seconds, tail, seed, db=-11):
    dry = fade(arrange(parts, seconds), 0.08)       # whatever still rings is damped
    return fade(reverb(dry, tail, db, HALL, (130, 4500), 6500, seed), tail * 0.7)


def tutti(low, middle, high, seconds, volume, seed):
    """Everybody plays: the bass notes for the cellos, the middle for the horns, the top for violins and a flute."""
    return [(0, 0.85, strings(CELLO, low, seconds, volume, seed, 4)),
            (0, 0.75, horns(middle, seconds, volume, seed + 1)),
            (0, 1.0, strings(VIOLIN, high, seconds, volume, seed + 2)),
            (0, 0.25, flute(high[-1], seconds, seed + 3))]


def later(parts, start, level=1.0):
    return [(start + s, level * amount, x) for s, amount, x in parts]


def wake():  # a harp runs up and the orchestra answers
    run = [(i * 0.024, 0.35 + 0.04 * i, harp(note, 0.6, 10 + i))
           for i, note in enumerate(["C4", "E4", "G4", "C5", "E5", "G5"])]
    chord = tutti(["C3", "G3"], ["C4", "G4"], ["E4", "C5", "E5", "G5"], 0.34, stroke(0.34, 0.022, 0.12), 20)
    return hall(run + later(chord, 0.145) + [(0.145, 0.10, triangle(0.5, 9))], 0.49, 0.45, 1)


def end():  # pizzicato walks down to a soft chord
    soft = [(0, 0), (0.05, 0.5), (0.12, 0.42), (0.24, 0)]
    steps = [(i * 0.078, 0.8, pizzicato(note, 0.5, 30 + i)) for i, note in enumerate(["G5", "E5", "C5", "G4"])]
    close = [(0.312, 1.0, pizzicato("C4", 0.6, 35)), (0.312, 0.9, pizzicato("C3", 0.6, 36)),
             (0.305, 0.30, strings(VIOLIN, ["E4", "G4"], 0.24, soft, 37)),
             (0.305, 0.30, strings(CELLO, ["C3"], 0.24, soft, 38))]
    return hall(steps + close, 0.56, 0.32, 2)


def ack():  # down, up, there
    short = stroke(0.085, 0.012, 0.04)
    steps = [(i * 0.085, 0.8, strings(VIOLIN, [note, "G4"], 0.085, short, 40 + i))
             for i, note in enumerate(["E5", "D5"])]
    steps += [(i * 0.085, 0.6, pizzicato(note, 0.3, 43 + i)) for i, note in enumerate(["C4", "B3"])]
    chord = tutti(["C3", "G3"], ["C4", "E4"], ["G4", "C5", "G5"], 0.26, stroke(0.26, 0.016, 0.10), 46)
    return hall(steps + later(chord, 0.17) + [(0.17, 0.08, triangle(0.4, 49))], 0.44, 0.40, 3)


def nack():  # two heavy, falling pairs
    def pair(first, second, seconds, seed):
        short, long = stroke(0.085, 0.012, 0.04), stroke(seconds, 0.014, seconds * 0.6)
        return [(0, 0.9, strings(CELLO, [first + "3", first + "4"], 0.085, short, seed)),
                (0, 0.35, horns([first + "3"], 0.085, short, seed + 1)),
                (0.09, 1.0, strings(CELLO, [second + "3", second + "4"], seconds, long, seed + 2)),
                (0.09, 0.35, horns([second + "3"], seconds, long, seed + 3)), (0.09, 0.8, timpani("C3", 0.5, seed + 4))]

    return hall(pair("F", "E", 0.13, 50) + later(pair("D", "Db", 0.28, 55), 0.29), 0.70, 0.45, 4)


def announce():  # three steps up, the cymbal swells into the last one
    steps = [(["Ab2", "Eb3"], ["C4", "Eb4"], ["Ab4", "C5", "C6"], 0.27,
              [(0, 0), (0.03, 0.5), (0.20, 0.55), (0.27, 0.1)]),
             (["Bb2", "F3"], ["D4", "F4"], ["Bb4", "D5", "D6"], 0.27,
              [(0, 0), (0.03, 0.65), (0.20, 0.72), (0.27, 0.15)]),
             (["C3", "G3"], ["E4", "G4"], ["C5", "E5", "E6"], 0.85,
              [(0, 0), (0.03, 1), (0.30, 0.95), (0.55, 0.5), (0.85, 0)])]
    parts = [part for i, step in enumerate(steps) for part in later(tutti(*step, 60 + 5 * i), 0.28 * i)]
    parts += [(0.28 * i, level, timpani(note, 0.9, 77 + i))
              for i, (note, level) in enumerate([("Ab2", 0.5), ("Bb2", 0.6), ("C3", 1)])]
    parts += [(0.29 + 0.034 * i, 0.25 + 0.03 * i, harp(note, 1.2, 90 + i))
              for i, note in enumerate(["G4", "A4", "C5", "D5", "E5", "G5", "A5", "C6", "E6"])]
    return hall(parts + [(0, 0.16, cymbal(0.56, 1.5, 76))], 1.42, 0.65, 5)


def thinking():  # on tiptoe
    return hall([(i * 0.10, 0.9, pizzicato(note, 0.35, 80 + i)) for i, note in
                 enumerate(["C4", "E4", "G4", "F#4", "A4", "F#4"])], 0.66, 0.30, 6)


def theme(player, notes, lengths):
    return [(THEME_STARTS[k], THEME_ACCENTS[k], player, note, lengths[k]) for k, note in enumerate(notes.split())]


# The theme wanders through the orchestra. Every entry is a list of (start, level, player, note, seconds).
RINGING, LEGATO, SHORT = (0.9,) * 5, (0.17, 0.17, 0.25, 0.42), (0.11, 0.11, 0.11, 0.26)
SCORE = [
    theme(pizzicato, "C4 G4 E4 F#4", RINGING),
    theme(clarinet, "C4 G4 E4 F#4", LEGATO) + [(0, 0.7, pizzicato, "C3", 0.9)],
    [(0.05 * i, 0.7 + 0.02 * i, harp, note, 1.3) for i, note in enumerate("C4 D4 E4 G4 A4 C5 D5 E5 G5 A5".split())]
    + [(0.58, 1, harp, "F#5", 0.9)],
    theme(bassoon, "C3 G3 E3 F#3", SHORT),
    theme(pizzicato, "C4 A4 E4 F#4", RINGING) + [(0.58, 0.12, flute, "F#5", 0.6)],
    theme(horn, "C4 G4 E4 F#4", LEGATO) + [(0, 1.0, timpani, "C3", 0.6)],
    theme(bells, "C6 G6 E6 F#6 A6", RINGING),
    [(0, 1, violin, "C4 A4 E4 F#4", 1.05), (0, 0.7, pizzicato, "C3", 0.9)],
]


def thinking_long(seconds=60.0):
    def entry(variation, i):
        seed = 200 + 10 * i
        parts = [(start, level, player(note, length, seed + k))
                 for k, (start, level, player, note, length) in enumerate(SCORE[variation])]
        return hall(parts, 1.35, 0.7, seed + 9)

    return recurring_theme(seconds, entry, range(len(SCORE)), first=-34.3, window=0.6)


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
