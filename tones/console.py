"""Shared parts of the tng sets: the busy consoles of a science fiction bridge. Pitches and melodies are our own.

What makes the style: notes hold their level and stop abruptly, every voice sounds twice, a new one starts every 28 ms,
the melody leaps instead of running up a scale, and a pair of chords closes the wake sound and opens the end sound.
"""

from functools import partial
from itertools import zip_longest

import numpy as np

from . import dsp
from .dsp import HALF_OCTAVE_DOWN, RATE, level, mix, peak, saturate
from .events import EVENTS
from .patterns import repeated, standard_set
from .sets import glass

NOTE = 0.028                               # seconds from one voice to the next
SHORT, REST, LONG = 0.018, 0.018, 0.036    # every voice sounds twice: a short and a long strike
SCALE = {**dsp.SCALE, "g": 6274}           # the top note is higher than in the other sets, for wider leaps
LOW = [(1210, 0.95), (3830, 0.54), (6920, 0.21)]     # chords as (Hz, level)
HIGH = [(2360, 0.88), (5070, 0.51), (9040, 0.44)]
LAST = [(2360, 0.88), (3830, 0.54), (9040, 0.26)]    # closes the wake sound, much higher ones made it shrill
CHORD_LEVEL = 1.14                         # chords against the melody
# Dense variant: the chords interlock and a soft one follows. (start, seconds, chord), the end sound plays it backwards
INTERLOCKED = [(0, SHORT, LOW), (0.006, LONG, HIGH), (0.031, LONG, LOW), (0.056, SHORT, HIGH)]
SOFT_LAST, SOFT_LAST_EDGE, SOFT_LAST_DB = (0.078, 0.031, LAST), 0.012, -12
MELODIES = {"thinking": "aebfcgbfaeb"}
# In dB: held notes sound louder than ringing ones at the same RMS, this makes them as loud as in glass and duet
TRIM = {"ack": -4, "nack": -6, "announce": -3, "thinking": -3, "thinking_long": -4}


def held(partials, seconds, edge=0.0008):
    """A steady tone with hard edges. partials = [(Hz, level)]"""
    t = np.arange(int(RATE * seconds)) / RATE
    x = sum(gain * np.sin(2 * np.pi * f * t + 1.7 * i) for i, (f, gain) in enumerate(partials) if f < 20000)
    k = int(RATE * edge)
    ramp = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    x[:k] *= ramp
    x[-k:] *= ramp[::-1]
    return x


def place(parts):
    """Add up parts given as (start in seconds, samples)."""
    out = np.zeros(max(int(RATE * start) + len(x) for start, x in parts))
    for start, x in parts:
        k = int(RATE * start)
        out[k:k + len(x)] += x
    return out


def twice(start, partials, long_first, stretch=1.0):
    first, second = (LONG, SHORT) if long_first else (SHORT, LONG)
    return [(start, held(partials, first * stretch)),
            (start + first * stretch + REST * stretch, held(partials, second * stretch))]


def run(voices, long_first, note, hold=0):
    """One voice after the other. The last one sounds on for `hold` seconds instead of striking twice."""
    parts = [part for i, v in enumerate(voices) for part in twice(i * note, v, long_first, note / NOTE)]
    if hold:
        parts[-2:] = [((len(voices) - 1) * note, held(voices[-1], hold))]
    return place(parts)


def crystal(letters, counter_freqs, *rhythm):
    """The voice of glass, but held instead of ringing."""
    loud = [[(SCALE[x] * HALF_OCTAVE_DOWN * ratio, gain) for ratio, gain in glass.PARTIALS] for x in letters]
    quiet = [[(f * ratio, gain * 0.5 ** i) for i, (ratio, gain) in enumerate(glass.PARTIALS)] for f in counter_freqs]
    x = mix(run(loud, *rhythm), run(quiet, *rhythm), glass.COUNTER_DB, measure=peak)
    return saturate(x, glass.DRIVE, glass.ASYMMETRY)


def weave(letters):
    """Split a rising scale into two interleaved lines, so that it leaps: "abcdef" -> "adbecf"."""
    if list(letters) != sorted(letters, key=SCALE.get):
        return letters
    half = (len(letters) + 1) // 2
    return "".join(a + b for a, b in zip_longest(letters[:half], letters[half:], fillvalue=""))


def norm(x):
    """RMS 1 over the parts that sound."""
    return x / np.sqrt((x[np.abs(x) > 1e-6] ** 2).mean())


def add_chords(x, count, falling):
    """Wake: melody of `count` voices, then the chords. End: chords, and the melody sets in 56 ms later."""
    if falling:
        chords = place(twice(0, HIGH, True) + twice(0.012, LOW, True))
        return place([(0, norm(chords) * CHORD_LEVEL), (0.056, norm(x))])
    chords = place(twice(0, HIGH, False) + twice(0.012, LOW, False) + [(0.090, held(LAST, LONG))])
    return place([(0, norm(x)), (count * NOTE, norm(chords) * CHORD_LEVEL)])


def add_interlocked_chords(x, count, falling):
    length = SOFT_LAST[0] + SOFT_LAST[1]

    def strike(start, seconds, chord, edge=0.0008):
        return (length - start - seconds if falling else start, held(chord, seconds, edge))

    loud = norm(place([strike(*s) for s in INTERLOCKED]))
    soft = norm(place([strike(*SOFT_LAST, SOFT_LAST_EDGE)])) * 10 ** (SOFT_LAST_DB / 20)
    chords = place([(0, loud * CHORD_LEVEL), (0, soft * CHORD_LEVEL)])
    return place([(0, chords), (length - NOTE, norm(x))] if falling else [(0, norm(x)), (count * NOTE, chords)])


def swell(x, db, falling):
    """Rise by db from start to end, or fade by db."""
    ramp = np.linspace(-db, 0, len(x))
    return x * 10 ** ((ramp[::-1] if falling else ramp) / 20)


def soft_start(x, db, seconds, fade=0.010):
    """Fade in, start db quieter and reach the full level after `seconds`."""
    t = np.arange(len(x)) / RATE
    return x * np.minimum(t / fade, 1) * 10 ** (np.minimum(t / seconds - 1, 0) * db / 20)


def echo(x):
    """Repeat the last note softly, as the dense wake sound does with its last chord."""
    tail = x[-int(RATE * SOFT_LAST[1]):]
    return place([(0, x), (len(x) / RATE + 0.010, tail * np.hanning(len(tail)) * 0.4)])


def trimmed(build, db, **options):
    return build(**options) * 10 ** (db / 20)


def console_set(swell_db, voice=crystal, wake="zeafbgc", end="gcfbez", ack="cabcde", nack=("bdaca", "zbzaz"),
                dense=False, soft=None):
    """All sounds of one tng set.

    swell_db   rising sounds get louder by this much, falling ones quieter
    voice      function like `crystal`, takes the arguments of `run`
    wake, end  melodies; end=None plays the wake sound backwards
    ack        melody of a check mark: briefly down, then up
    nack       two melodies like a hummed "uh-uh": both leap but fall only a little,
               the second one is lower and calmer
    dense      interlocked chords, and the strikes in the opposite order (rising sounds: long before short)
    soft       arguments of `soft_start` as (rising sounds, falling sounds)
    """
    def shape(x, falling, amount=1.0):
        x = swell(x, amount * swell_db, falling)
        return soft_start(x, *(amount * value for value in soft[falling])) if soft else x

    def build(letters, counter_freqs, note, seed):
        falling = SCALE[letters[-1]] < SCALE[letters[0]]
        return shape(voice(weave(letters), counter_freqs, falling != dense, note), falling)

    def with_chords(letters, falling):
        x = voice(letters, glass.counter(len(letters), rising=falling), falling != dense, NOTE)
        return shape((add_interlocked_chords if dense else add_chords)(x, len(letters), falling), falling)

    def sound_wake():
        return level(with_chords(wake, False), EVENTS["wake"].rms)

    def sound_end():
        return level(with_chords(end, True) if end else with_chords(wake, False)[::-1], EVENTS["end"].rms)

    def answer(letters, hold=0):  # every note of these short melodies counts, so they swell only half as much
        against = [4810 * (SCALE["e"] / SCALE[x]) ** 0.5 for x in letters]
        falling = SCALE[letters[-1]] < SCALE[letters[0]]
        return shape(voice(letters, against, True, NOTE, hold), falling, amount=0.5)

    def sound_ack():
        x = answer(ack, 0.072)
        return level(echo(x) if dense else x, EVENTS["ack"].rms)

    def sound_nack():
        first, second = (answer(letters) for letters in nack)
        parts = [first, echo(second) if dense else second]
        return repeated(parts, len(first) / RATE, EVENTS["nack"].pause, EVENTS["nack"].rms)

    sounds = standard_set(build, NOTE, MELODIES, glass.counter, ring=SHORT + REST + LONG - NOTE)
    sounds.update(wake=sound_wake, end=sound_end, ack=sound_ack, nack=sound_nack)
    return {event: partial(trimmed, sound, TRIM.get(event, 0)) for event, sound in sounds.items()}
