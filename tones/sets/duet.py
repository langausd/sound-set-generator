"""Soft melody with a metallic counter layer moving the other way."""

import numpy as np

from ..dsp import HALF_OCTAVE_DOWN, lowpass, mix, pitches
from ..patterns import standard_set
from . import clean, digital

COUNTER_DB = -6


def metal(freqs, rng, note):
    # A small, fixed ratio keeps both side bands (0.77 f and 1.23 f) close to the note, so the direction stays audible.
    return lowpass(np.concatenate([digital.tone(f, (0.23,), 110, note, rng) for f in freqs]), 11000)


def build(letters, counter_freqs, note, seed):
    loud = clean.melody(pitches(letters, HALF_OCTAVE_DOWN), note)
    quiet = metal(counter_freqs, np.random.default_rng(seed), note)
    return clean.room(mix(loud, quiet, COUNTER_DB))


SOUNDS = standard_set(build, clean.NOTE)
