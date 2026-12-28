"""Set "chirp": FM synthesis in the style of 1980s digital synthesizers, melody and counter layer as in "duet"."""

import numpy as np

from .dsp import (ANNOUNCE, COUNTER, HALF_OCTAVE_DOWN, RMS_END, RMS_THINKING, RMS_WAKE, STREAM, STREAM_NOTE, THINKING,
                  THINKING_COUNTER, THINKING_NOTE, announcement, counter, lowpass, mix, pitches, rms, thinking_stream)

RATE = 96000            # twice the output rate, against aliasing of the FM side bands
NOTE = 0.026            # seconds per note
COUNTER_DB = -6
# Voices: (carrier ratio, modulator ratio, FM index at the attack, FM index at the end, level)
LOUD = [(1.0, 2.0, 4.0, 0.3, 1.0), (0.5, 1.0, 1.5, 0.2, 0.4)]
QUIET = [(1.0, 3.17, 3.0, 0.3, 1.0)]
PITCH = (-0.15, 0.005)  # start 15 % below the note and slide up within a few milliseconds
INDEX_TIME = 0.015      # bright attack -> warm end
DECAY = 0.045           # rings beyond the note
COMB = (0.0016, 0.4)    # delay and feedback of the metallic resonance


def note(freq, voices, step):
    t = np.arange(int(RATE * (step + DECAY))) / RATE
    f = freq * (1 + PITCH[0] * np.exp(-t / PITCH[1]))
    out = np.zeros(len(t))
    for carrier, modulator, index_start, index_end, gain in voices:
        index = index_end + (index_start - index_end) * np.exp(-t / INDEX_TIME)
        mod = np.sin(2 * np.pi * np.cumsum(f * modulator) / RATE)
        out += gain * np.sin(2 * np.pi * np.cumsum(f * carrier) / RATE + index * mod)
    return out * np.minimum(1, t / 0.0008) * np.exp(-np.maximum(0, t - step * 0.6) / (DECAY / 3))


def sequence(freqs, voices, step):
    n = int(RATE * step)
    out = np.zeros(n * len(freqs) + int(RATE * (DECAY + 0.01)))
    for i, f in enumerate(freqs):
        x = note(f, voices, step)
        out[i * n:i * n + len(x)] += x
    return out


def comb(x, delay, feedback):
    d = int(RATE * delay)
    y = np.copy(x)
    for i in range(d, len(y), d):  # one delay length at a time
        block = y[i:i + d]
        block += feedback * y[i - d:i - d + len(block)]
    return y * (1 - feedback)


def halve_rate(x):
    spectrum = np.fft.rfft(x)
    spectrum[np.fft.rfftfreq(len(x), 1 / RATE) > 20000] = 0
    return np.fft.irfft(spectrum, len(x))[::2]


def build(letters, counter_freqs, step=NOTE):
    loud = sequence(pitches(letters, HALF_OCTAVE_DOWN), LOUD, step)
    x = comb(mix(loud, sequence(counter_freqs, QUIET, step), COUNTER_DB), *COMB)
    x = lowpass(x, 11000, RATE)
    k = int(RATE * 0.004)
    x[-k:] *= np.linspace(1, 0, k)
    return halve_rate(np.concatenate([np.zeros(int(RATE * 0.002)), x, np.zeros(int(RATE * 0.02))]))


def scale(x, target):
    return x * (target / rms(x))


def wake():
    return scale(build("abacdce", counter(7, rising=False)), RMS_WAKE)


def end():
    return scale(build("ecba", counter(4, rising=True)), RMS_END)


def announce():
    x = build(ANNOUNCE, counter(len(ANNOUNCE), rising=False))
    return announcement(x, x, NOTE)


def thinking():
    return scale(build(THINKING, THINKING_COUNTER, THINKING_NOTE), RMS_THINKING)


def thinking_long(seconds=60.0):
    def run(letters, seed):
        return build(letters, COUNTER[: len(letters)], STREAM_NOTE)

    return thinking_stream(run, STREAM, STREAM_NOTE, seconds)


SOUNDS = {"wake": wake, "end": end, "announce": announce, "thinking": thinking, "thinking_long": thinking_long}
