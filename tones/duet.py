"""Set "duet": a soft melody and, 6 dB below, a metallic counter layer moving the other way."""

import numpy as np

from . import clean, digital
from .dsp import (ANNOUNCE, COUNTER, HALF_OCTAVE_DOWN, RMS_END, RMS_THINKING, RMS_WAKE, STREAM, STREAM_NOTE, THINKING,
                  THINKING_COUNTER, THINKING_NOTE, announcement, counter, level, lowpass, mix, pitches, thinking_stream)

COUNTER_DB = -6


def metal(freqs, rng, note):
    # A small, fixed ratio keeps both side bands (0.77 f and 1.23 f) close to the note, so the direction stays audible.
    return lowpass(np.concatenate([digital.note(f, (0.23,), 110, note, rng) for f in freqs]), 11000)


def build(letters, counter_freqs, seed, note=clean.NOTE):
    rng = np.random.default_rng(seed)
    loud = clean.melody(pitches(letters, HALF_OCTAVE_DOWN), note)
    return clean.room(mix(loud, metal(counter_freqs, rng, note), COUNTER_DB))


def wake():
    return level(build("abacdce", counter(7, rising=False), 42), RMS_WAKE)


def end():
    return level(build("ecba", counter(4, rising=True), 43), RMS_END)


def announce():
    x = build(ANNOUNCE, counter(len(ANNOUNCE), rising=False), 45)
    return announcement(x, x, clean.NOTE)


def thinking():
    return level(build(THINKING, THINKING_COUNTER, 44, THINKING_NOTE), RMS_THINKING)


def thinking_long(seconds=60.0):
    def run(letters, seed):
        return build(letters, COUNTER[: len(letters)], seed, STREAM_NOTE)

    return thinking_stream(run, STREAM, STREAM_NOTE, seconds)


SOUNDS = {"wake": wake, "end": end, "announce": announce, "thinking": thinking, "thinking_long": thinking_long}
