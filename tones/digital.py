"""Set "digital": ring-modulated, rough, slightly irregular note sequences with a hard attack."""

import numpy as np

from .dsp import (ANNOUNCE, RATE, RMS_END, RMS_THINKING, RMS_WAKE, STREAM, STREAM_NOTE, THINKING, THINKING_NOTE,
                  announcement, bitcrush, fade_out, level, lowpass, thinking_stream)

NOTE = 0.030                # seconds per note
REGISTER = (800, 3600)      # Hz, lowest and highest carrier
RATIOS = (1.41, 3.17)       # modulator / carrier, picked at random for each note
BEAT = 90                   # Hz, beating of the detuned partial pair: roughness
CRUSH = 0.15                # share of the bit-crushed copy
SEED = 5


def note(freq, ratios, beat, seconds, rng):
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    modulator = freq * rng.choice(ratios)
    x = np.sin(2 * np.pi * freq * t) * np.sin(2 * np.pi * modulator * t)
    x += 0.35 * np.sin(2 * np.pi * freq * t)
    x += 0.30 * (np.sin(2 * np.pi * freq * 1.97 * t) + np.sin(2 * np.pi * (freq * 1.97 + beat) * t))
    x *= np.exp(-t * 35)
    a = int(RATE * 0.0008)
    x[:a] *= np.linspace(0, 1, a)
    k = int(RATE * 0.0015)
    x[:k] += rng.standard_normal(k) * np.linspace(1, 0, k) * 0.25  # click
    return x


def positions(letters, scale):
    """Melody letters -> positions in the register, 0 = lowest and 1 = highest letter of the scale."""
    return np.array([scale.index(x) for x in letters]) / (len(scale) - 1)


def build(pos, seed, seconds=NOTE):
    rng = np.random.default_rng(seed)
    low, high = np.log2(REGISTER[0]), np.log2(REGISTER[1])
    pos = np.clip(pos + rng.normal(0, 0.12, len(pos)), 0, 1)  # slightly irregular
    x = np.concatenate([note(f, RATIOS, BEAT, seconds, rng) for f in 2 ** (low + pos * (high - low))])
    x = bitcrush(lowpass(x, 7500), CRUSH)
    out = np.concatenate([x, np.zeros(int(RATE * 0.03))])
    for delay, gain in ((0.009, 0.2), (0.017, 0.1)):
        k = int(RATE * delay)
        out[k:k + len(x)] += gain * x
    return fade_out(out, 0.004)


def wake():
    return level(build(np.linspace(0, 1, 10), SEED + 100), RMS_WAKE)


def end():
    return level(build(np.linspace(0, 1, 8)[::-1], SEED), RMS_END)


def announce():
    x = build(np.linspace(0, 1, len(ANNOUNCE)), SEED + 200)
    return announcement(x, x, NOTE)


def thinking():
    return level(build(positions(THINKING, "abcde"), SEED + 300, THINKING_NOTE), RMS_THINKING)


def thinking_long(seconds=60.0):
    return thinking_stream(lambda letters, seed: build(positions(letters, STREAM), seed, STREAM_NOTE), STREAM,
                           STREAM_NOTE, seconds)


SOUNDS = {"wake": wake, "end": end, "announce": announce, "thinking": thinking, "thinking_long": thinking_long}
