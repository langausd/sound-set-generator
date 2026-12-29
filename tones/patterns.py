"""Turns the entries of events.py into sounds. `standard_set` builds all of them from one function."""

from functools import partial

import numpy as np

from .dsp import RATE, SCALE, counter, fade_out, level, peak, rms
from .events import EVENTS


def standard_set(build, note, melodies=None, counter=counter, level=level, ring=0.0):
    """One function for every entry of EVENTS, made from `build(letters, counter_freqs, note, seed)`.

    build returns samples of any level:
      letters        melody, see dsp.SCALE and dsp.pitches
      counter_freqs  frequencies of a quiet second layer moving against the melody, one per note (may be ignored)
      note           seconds per note
      seed           for sounds with random parts (may be ignored)

    note      tempo of the set, used unless the event has its own
    melodies  {event: letters} where the set differs from events.py
    counter, level  replace the functions of the same name in dsp
    ring      seconds the last note goes on at full level, the pause of repeated sounds starts after that
    """
    def layer(letters):
        return counter(len(letters), rising=SCALE[letters[-1]] < SCALE[letters[0]])

    def single(event, letters):
        freqs = event.counter or layer(letters)
        return level(build(letters, freqs, event.note or note, event.seed), event.rms)

    def several(event, letters):
        x = build(letters, layer(letters), event.note or note, event.seed)
        return repeated([x] * event.repeat, (event.note or note) * len(letters) + ring, event.pause, event.rms)

    def endless(event, letters, seconds=60.0):
        def run(chosen, seed):
            return build(chosen, layer(chosen), event.note, seed)

        return thinking_stream(run, letters, event.note, event.rms, seconds)

    unknown = set(melodies or {}) - set(EVENTS)
    if unknown:
        raise ValueError(f"melodies for unknown events: {', '.join(sorted(unknown))}")
    sounds = {}
    for name, event in EVENTS.items():
        kind = endless if event.endless else several if event.repeat > 1 else single
        sounds[name] = partial(kind, event, (melodies or {}).get(name, event.melody))
    return sounds


def repeated(parts, length, pause, target):
    """Play the parts one after the other. `length` is the melody of one part in seconds, it may ring into the pause."""
    step = int(RATE * length) + int(RATE * pause)
    out = np.zeros(step * (len(parts) - 1) + max(len(x) for x in parts))
    for i, x in enumerate(parts):
        out[i * step:i * step + len(x)] += x / peak(x)
    return level(out, target, (step * (len(parts) - 1) + int(RATE * length)) / RATE)


def thinking_stream(run, letters, step, intro_rms, seconds=60.0, start_db=-12, end_db=-24, fall_seconds=30):
    """Long thinking sound, meant to be cut off by the answer.

    One rising run at full level, then an endless stream of rising runs of 5 to 7 random notes. Its volume follows
    half sine waves whose period grows from 1 s to 3 s while the level drops from start_db to end_db.
    `run(letters, seed)` returns the samples of one run.
    """
    rng = np.random.default_rng(12)
    intro = run(letters, 50)
    intro = intro / peak(intro)
    intro_length = int(RATE * step * len(letters))

    stream = np.zeros(int(RATE * (seconds + 1)))
    pos, i = 0, 0
    while pos < len(stream) - RATE:
        count = int(rng.integers(5, 8))
        chosen = sorted(rng.choice(list(letters), count, replace=False), key=letters.index)
        x = run("".join(chosen), 100 + i)
        x = x / peak(x)
        end = min(len(stream), pos + len(x))
        stream[pos:end] += x[: end - pos]
        pos += int(RATE * step * count)
        i += 1

    envelope = np.zeros(len(stream))
    start = pos = intro_length + int(RATE * 0.15)
    period = 1.0
    while pos < len(stream):
        n = int(RATE * period)
        k = np.arange(min(n, len(stream) - pos))
        progress = min(1.0, (pos - start) / RATE / fall_seconds)
        gain = 10 ** ((start_db + (end_db - start_db) * progress) / 20)
        envelope[pos:pos + len(k)] = np.maximum(0, np.sin(2 * np.pi * k / n))
        envelope[pos:pos + len(k)] *= gain
        pos += n
        period = min(3.0, period * 1.2)

    out = stream * envelope
    out[: len(intro)] += intro
    out = fade_out(out[: int(RATE * seconds)], 0.05)
    out *= intro_rms / rms(out[:intro_length])
    return level(out, rms(out))
