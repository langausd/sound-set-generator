"""Set "digital": ring-modulated, rough, slightly irregular note sequences with a hard attack."""

import numpy as np

from .dsp import RATE, RMS_END, RMS_WAKE, bitcrush, fade_out, level, lowpass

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


def sequence(count, rising, rng):
    low, high = np.log2(REGISTER[0]), np.log2(REGISTER[1])
    pos = np.linspace(0, 1, count)
    if not rising:
        pos = pos[::-1]
    pos = np.clip(pos + rng.normal(0, 0.12, count), 0, 1)
    return 2 ** (low + pos * (high - low))


def build(count, rising, target):
    rng = np.random.default_rng(SEED + (100 if rising else 0))
    x = np.concatenate([note(f, RATIOS, BEAT, NOTE, rng) for f in sequence(count, rising, rng)])
    x = bitcrush(lowpass(x, 7500), CRUSH)
    out = np.concatenate([x, np.zeros(int(RATE * 0.03))])
    for delay, gain in ((0.009, 0.2), (0.017, 0.1)):
        k = int(RATE * delay)
        out[k:k + len(x)] += gain * x
    return level(fade_out(out, 0.004), target)


def wake():
    return build(10, True, RMS_WAKE)


def end():
    return build(8, False, RMS_END)


SOUNDS = {"wake": wake, "end": end}
