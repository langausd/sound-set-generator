"""Set "glass": short, crystal-like notes with inharmonic partials, melody and counter layer as in "duet"."""

import numpy as np

from .dsp import (ANNOUNCE, HALF_OCTAVE_DOWN, RATE, RMS_END, RMS_THINKING, RMS_WAKE, STREAM_NOTE, THINKING,
                  THINKING_COUNTER, THINKING_NOTE, announcement, fade_out, level, mix, peak, pitches, saturate,
                  thinking_stream)

STEP = 0.024                                                   # seconds per note
PARTIALS = [(1.0, 1.0), (2.76, 0.32), (5.40, 0.16), (8.93, 0.07)]  # (ratio, level): struck crystal
DECAY = 0.020                                                  # time constant; higher partials decay faster
SHIMMER = 4.0                                                  # Hz, detuning of each partial pair
DRIVE, ASYMMETRY = 2.5, 0.1                                    # soft clipping, adds overtones
COUNTER_DB = -6


def note(freq, seconds, decay, rng, brightness):
    t = np.arange(int(RATE * seconds)) / RATE
    x = np.zeros(len(t))
    for k, (ratio, gain) in enumerate(PARTIALS):
        f = freq * ratio
        if f > 20000:
            continue
        beat = SHIMMER * (1 + 0.5 * k)
        phase = rng.uniform(0, 2 * np.pi, 2)
        pair = np.sin(2 * np.pi * (f - beat / 2) * t + phase[0]) + np.sin(2 * np.pi * (f + beat / 2) * t + phase[1])
        x += gain * (brightness ** k) * pair * np.exp(-t / (decay / (1 + 1.2 * k)))
    a = int(RATE * 0.0015)
    x[:a] *= np.linspace(0, 1, a) ** 2
    click = rng.standard_normal(int(RATE * 0.0008)) * 0.15
    x[: len(click)] += np.diff(np.concatenate([[0], click]))
    return x / 2


def sequence(freqs, step, decay, rng, brightness=1.0):
    ring = max(6 * decay, 0.05)
    out = np.zeros(int(RATE * (step * len(freqs) + ring)))
    for i, f in enumerate(freqs):
        k = int(RATE * step * i)
        x = note(f, ring, decay, rng, brightness)
        out[k:k + len(x)] += x
    return out


def trim(x, threshold_db=-60):
    loud = np.nonzero(np.abs(x) > np.abs(x).max() * 10 ** (threshold_db / 20))[0]
    return fade_out(x[: loud[-1] + 1], 0.03, power=2)


def build(letters, seed, step=STEP, counter=None):
    """Without `counter` (frequencies), the counter layer falls evenly against a rising melody."""
    rng = np.random.default_rng(seed)
    if counter is None:
        counter = np.geomspace(10000, 4810, len(letters))
    loud = sequence(pitches(letters, HALF_OCTAVE_DOWN), step, DECAY, rng)
    quiet = sequence(counter, step, DECAY * 0.6, rng, brightness=0.5)
    return trim(saturate(mix(loud, quiet, COUNTER_DB, measure=peak), DRIVE, ASYMMETRY))


def wake():
    letters = "zabacdcef"
    return level(build(letters, 42), RMS_WAKE, STEP * len(letters) + 0.02)


def end():
    letters = "fecbaz"
    rising = np.geomspace(4810, 9370, len(letters))
    return level(build(letters, 43, counter=rising), RMS_END, STEP * len(letters) + 0.02)


def announce():
    return announcement(build(ANNOUNCE, 70), build(ANNOUNCE, 71), STEP)


def thinking():
    return level(build(THINKING, 44, THINKING_NOTE, THINKING_COUNTER), RMS_THINKING)


def thinking_long(seconds=60.0):
    return thinking_stream(lambda letters, seed: build(letters, seed, STREAM_NOTE), "zabcdef", STREAM_NOTE, seconds)


SOUNDS = {"wake": wake, "end": end, "announce": announce, "thinking": thinking, "thinking_long": thinking_long}
