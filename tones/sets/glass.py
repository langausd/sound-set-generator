"""Short crystal notes, clear and unobtrusive."""

import numpy as np

from ..dsp import HALF_OCTAVE_DOWN, RATE, fade_out, level, mix, peak, pitches, saturate
from ..events import EVENTS
from ..patterns import repeated, standard_set

NOTE = 0.024                                                   # seconds per note
PARTIALS = [(1.0, 1.0), (2.76, 0.32), (5.40, 0.16), (8.93, 0.07)]  # (ratio, level): struck crystal
DECAY = 0.020                                                  # time constant; higher partials decay faster
SHIMMER = 4.0                                                  # Hz, detuning of each partial pair
DRIVE, ASYMMETRY = 2.5, 0.1                                    # soft clipping, adds overtones
COUNTER_DB = -6


def tone(freq, seconds, decay, rng, brightness):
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


def sequence(freqs, note, decay, rng, brightness=1.0):
    ring = max(6 * decay, 0.05)
    out = np.zeros(int(RATE * (note * len(freqs) + ring)))
    for i, f in enumerate(freqs):
        k = int(RATE * note * i)
        x = tone(f, ring, decay, rng, brightness)
        out[k:k + len(x)] += x
    return out


def trim(x, threshold_db=-60):
    loud = np.nonzero(np.abs(x) > np.abs(x).max() * 10 ** (threshold_db / 20))[0]
    return fade_out(x[: loud[-1] + 1], 0.03, power=2)


def counter(count, rising):
    """Counter layer in even steps instead of the shared note list. `rising` is the counter layer, not the melody."""
    return np.geomspace(4810, 9370, count) if rising else np.geomspace(10000, 4810, count)


def build(letters, counter_freqs, note, seed):
    rng = np.random.default_rng(seed)
    loud = sequence(pitches(letters, HALF_OCTAVE_DOWN), note, DECAY, rng)
    quiet = sequence(counter_freqs, note, DECAY * 0.6, rng, brightness=0.5)
    return trim(saturate(mix(loud, quiet, COUNTER_DB, measure=peak), DRIVE, ASYMMETRY))


def single(event, letters, rising):
    """Measure the level over the melody only, not over the silence after it."""
    x = build(letters, counter(len(letters), rising), NOTE, EVENTS[event].seed)
    return level(x, EVENTS[event].rms, NOTE * len(letters) + 0.02)


def announce():
    event = EVENTS["announce"]
    letters = event.melody
    parts = [build(letters, counter(len(letters), rising=False), NOTE, seed) for seed in (70, 71)]
    return repeated(parts, NOTE * len(letters), event.pause, event.rms)


SOUNDS = standard_set(build, NOTE, melodies={"thinking_long": "zabcdef"}, counter=counter)
SOUNDS.update(
    wake=lambda: single("wake", "zabacdcef", rising=False),
    end=lambda: single("end", "fecbaz", rising=True),
    announce=announce,
)
