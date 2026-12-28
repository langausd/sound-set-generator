"""Ring modulation, rough and technical."""

import numpy as np

from ..dsp import RATE, SCALE, bitcrush, fade_out, level, lowpass
from ..events import EVENTS
from ..patterns import repeated, standard_set

NOTE = 0.030                # seconds per note
REGISTER = (800, 3600)      # Hz, lowest and highest carrier
RATIOS = (1.41, 3.17)       # modulator / carrier, picked at random for each note
BEAT = 90                   # Hz, beating of the detuned partial pair: roughness
CRUSH = 0.15                # share of the bit-crushed copy
SEED = 5


def tone(freq, ratios, beat, seconds, rng):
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


def sequence(pos, seed, seconds=NOTE):
    """Notes at positions in the register: 0 = lowest, 1 = highest carrier."""
    rng = np.random.default_rng(seed)
    low, high = np.log2(REGISTER[0]), np.log2(REGISTER[1])
    pos = np.clip(pos + rng.normal(0, 0.12, len(pos)), 0, 1)  # slightly irregular
    x = np.concatenate([tone(f, RATIOS, BEAT, seconds, rng) for f in 2 ** (low + pos * (high - low))])
    x = bitcrush(lowpass(x, 7500), CRUSH)
    out = np.concatenate([x, np.zeros(int(RATE * 0.03))])
    for delay, gain in ((0.009, 0.2), (0.017, 0.1)):
        k = int(RATE * delay)
        out[k:k + len(x)] += gain * x
    return fade_out(out, 0.004)


def build(letters, counter_freqs, note, seed):
    scale = sorted(SCALE, key=SCALE.get)[1:]  # "a" to "g", "z" ends up at the bottom as well
    return sequence(np.array([scale.index(x) if x in scale else 0 for x in letters]) / 6, seed, note)


# Longer and shorter runs across the whole register instead of the shared melodies
def wake():
    return level(sequence(np.linspace(0, 1, 10), SEED + 100), EVENTS["wake"].rms)


def end():
    return level(sequence(np.linspace(0, 1, 8)[::-1], SEED), EVENTS["end"].rms)


def announce():
    event = EVENTS["announce"]
    x = sequence(np.linspace(0, 1, 4), SEED + 200)
    return repeated([x, x], NOTE * 4, event.pause, event.rms)


def thinking():
    event = EVENTS["thinking"]
    pos = np.array(["abcde".index(x) for x in event.melody]) / 4
    return level(sequence(pos, SEED + 300, event.note), event.rms)


SOUNDS = standard_set(build, NOTE)
SOUNDS.update(wake=wake, end=end, announce=announce, thinking=thinking)
