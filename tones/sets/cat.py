"""A friendly cat that trills, meows and purrs."""

import numpy as np

from ..acoustic import arrange, bandpass, fade, gain, instrument_set, loudness, smooth, unit
from ..dsp import RATE

# Timbre as level in dB at these frequencies, as measured on real cats, for a mouth that is closed, half open and open
CURVE_HZ = (300, 500, 900, 1300, 1700, 2100, 2600, 3100, 3600, 4200, 5000, 7000, 10000)
CLOSED = (0, 0, -7, -10, -9, -17, -21, -27, -29, -31, -33, -42, -55)
HALF = (-9, -8, -1, -3, -3, -8, -12, -16, -22, -29, -33, -42, -55)
OPEN = (-20, -18, -7, -5, -4, -4, -2, -3, -8, -16, -23, -33, -48)
MOUTH = (-8, -4, 0)                     # dB, an open mouth is louder
# No two cats sound alike: dB by which the overtones of this one differ from the average as soon as the mouth opens
THIS_CAT = (-17, -22, 0, -9, -26, -10, -17, -18, -20, -22, -11, -9, -25, -9, -20, -20, -27, -9)
# Throat of a purring cat: Hz, dB, time constant in seconds. Longer ones would sound like the skin of a drum
THROAT = np.array([(70, -9, 0.0085), (140, 0, 0.0058), (250, 0, 0.0042), (430, -3, 0.0031), (700, -6, 0.0024),
                   (1050, -8, 0.0019), (1550, -9, 0.0015), (2200, -10.5, 0.0013),
                   (3200, -11.5, 0.001), (4700, -12, 0.0008)])
RISE = 0.0023
REPEAT = 26                             # seconds until its whims repeat, so that every length begins the same way


def voice(pitch, mouth, volume, seconds, seed, roll=0.0, rate=29, breath=-24, muffled=0.0):
    """Pitch, mouth, volume and roll are curves [(part of the sound, value)] or a number.

    pitch   Hz
    mouth   0 (closed) to 1 (open)
    volume  0 to 1
    roll    0 to 1, the rolled r of a trill: `rate` times per second the pitch drops by up to three semitones
    breath  dB, against the voice
    muffled dB per octave by which the overtones above 500 Hz are weaker
    """
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE * seconds)) / RATE
    knots = np.arange(0, seconds + 0.05, 0.02)

    def curve(points, softness):
        points = points if isinstance(points, list) else [(0, points), (1, points)]
        return smooth(np.interp(t / seconds, *zip(*points)), softness)

    def wander(size):                   # nothing in a cat is ever quite steady
        return np.interp(t, knots, rng.normal(0, size, len(knots)))

    flutter = 2 * np.pi * np.cumsum(rate * (1 + wander(0.08))) / RATE
    depth = curve(roll, 0.02)
    dip, late_dip = (depth * (0.5 - 0.5 * np.cos(flutter - lag)) ** 1.6 for lag in (0, 0.6))
    octaves = np.log2(curve(pitch, min(0.04, seconds * 0.12))) + (wander(10) - 270 * dip) / 1200
    phase = 2 * np.pi * np.cumsum(2 ** octaves) / RATE
    opening = np.clip(curve(mouth, 0.02), 0, 1)
    closed, half = np.clip(1 - 2 * opening, 0, 1), 1 - np.abs(2 * opening - 1)
    shares = (closed, half, 1 - closed - half)
    x = np.zeros(len(t))
    for k, own in enumerate(THIS_CAT[:int(11000 / 2 ** octaves.max())], 1):
        db = sum(share * (np.interp(octaves + np.log2(k), np.log2(CURVE_HZ), levels) + mouth_level)
                 for share, levels, mouth_level in zip(shares, (CLOSED, HALF, OPEN), MOUTH))
        db += own * (1 - closed) - 7 * late_dip * (0.88 + 0.12 * k) + smooth(wander(4), 0.06)
        db -= muffled * np.maximum(0, octaves + np.log2(k / 500))
        x += gain(db) * np.sin(k * phase + rng.uniform(0, 6.28))
    air = unit(bandpass(rng.standard_normal(len(t)), 600, 6500)) * np.sqrt(smooth(x ** 2, 0.02).clip(0))
    ends = np.minimum(1, t / 0.004) * np.clip((seconds - t) / 0.012, 0, 1)
    return (x + gain(breath) * air) * curve(volume, 0.012) * ends


def purr(breaths, seconds, seed):
    """breaths = [(seconds, dB, vibrations per second, brightness in dB per octave)], one right after the other.

    A purr hums, it is no drum roll: the low part of its pulses is nearly the same every time, only the high part
    varies.
    """
    rng = np.random.default_rng(seed)
    freqs, levels, rings = THROAT.T[:, :, None]
    octaves, restless = np.log2(freqs / 250), np.where(freqs < 300, 0.25, 1.1)
    t = np.arange(int(RATE * 0.05)) / RATE - RISE
    shape = np.where(t < 0, (1 + t / RISE) ** 2, np.exp(-t.clip(0) / rings)) * np.minimum(1, (t[-1] - t) / 0.01)
    x, open_throat = np.zeros(int(RATE * seconds) + 2 * len(t)), np.zeros(int(RATE * seconds) + 2 * len(t))
    ends = np.cumsum([length for length, _, _, _ in breaths])
    whims = rng.normal(0, 3, int(min(seconds, REPEAT) / 0.09) + 3)

    def pulse(at, level, brightness):
        i, spread = int(RATE * at), lambda size: rng.normal(0, size, freqs.shape) * restless
        waves = np.sin(2 * np.pi * freqs * (1 + spread(0.044)) * t + spread(1.05))
        x[i:i + len(t)] += (gain(level + levels + brightness * octaves + spread(2.6)) * shape * waves).sum(0)

    at, drift = 0.004, 0
    while at < seconds - 0.01:
        now = min(np.searchsorted(ends, at, "right"), len(breaths) - 1)
        length, level, rate, brightness = breaths[now]
        since = at - ends[now] + length
        if now:                                                 # the new breath takes over smoothly
            share = min(1, since / 0.15)
            rate = breaths[now - 1][2] * (1 - share) + rate * share
            brightness = breaths[now - 1][3] * (1 - share) + brightness * share
        level -= 9 * (1 - np.sin(np.pi * min(1, since / length) ** 0.8)) ** 2      # quieter in between, never silent
        level += np.interp(at / 0.09, np.arange(len(whims)), whims, period=len(whims))
        drift = 0.8 * drift + rng.normal(0, 0.012)
        pulse(at, level + rng.normal(0, 1), brightness)
        pulse(at + 0.42 / rate, level - 14, brightness - 5)     # the throat opens again, darker
        i, period = int(RATE * at), int(RATE / rate) + 1
        part = np.arange(period) / period
        open_throat[i:i + period] = gain(level) * (0.12 + 0.4 * part ** 2 + 0.6 * np.exp(-part / 0.25))
        at += (1 + drift + rng.normal(0, 0.02)) / rate
    air = bandpass(rng.standard_normal(len(x)), 350, 3000) * open_throat
    x, air = x[:int(RATE * seconds)], air[:int(RATE * seconds)]
    return x + gain(-30) * air * np.sqrt((x ** 2).mean() / (air ** 2).mean())


def wake():
    """"Brrrr-dib": how cats greet somebody they like."""
    return voice([(0, 560), (0.16, 405), (0.75, 400), (0.82, 470), (0.92, 665), (1, 650)],
                 [(0, 0.08), (0.71, 0.14), (0.77, 0.1), (0.89, 0.55), (1, 0.04)],
                 [(0, 0.7), (0.23, 1), (0.68, 0.95), (0.77, 0.5), (0.87, 1), (1, 0.2)], 0.395, 5,
                 roll=[(0, 1.2), (0.68, 1.1), (0.78, 0), (1, 0)], rate=30, breath=-30)


def end():  # content
    return voice([(0, 640), (0.14, 526), (0.43, 541), (1, 402)], [(0, 0.5), (0.14, 0.98), (0.43, 0.68), (1, 0)],
                 [(0, 0.7), (0.14, 1), (0.65, 0.65), (1, 0.08)], 0.46, 4,
                 roll=[(0, 0), (0.45, 0), (0.7, 0.2), (1, 0.2)], rate=27)


def ack():
    """A short, low "brrh": what cats say when they agree."""
    return voice([(0, 335), (0.25, 390), (0.7, 365), (1, 300)], [(0, 0.05), (0.4, 0.16), (1, 0.03)],
                 [(0, 0.75), (0.2, 1), (0.75, 0.85), (1, 0.3)], 0.34, 3,
                 roll=1.8, rate=30, breath=-36, muffled=4.5)


def nack():
    """An unwilling "meh-ow". The voice never stops between the two syllables."""
    return voice([(0, 600), (0.13, 655), (0.34, 535), (0.48, 572), (0.75, 518), (1, 430)],
                 [(0, 0.1), (0.13, 0.6), (0.33, 0.18), (0.48, 0.95), (0.75, 0.57), (1, 0.03)],
                 [(0, 0.7), (0.13, 1), (0.33, 0.33), (0.48, 0.95), (0.75, 0.59), (1, 0.05)], 0.60, 4,
                 roll=[(0, 0.1), (0.3, 0.06), (0.5, 0), (1, 0.1)], rate=28, breath=-26)


def announce():
    """"Mrrr-meow": the r rolls behind a nearly closed mouth, then the mouth opens and closes again."""
    return voice([(0, 427), (0.27, 516), (0.52, 593), (1, 540)],
                 [(0, 0.17), (0.135, 0.35), (0.27, 0.35), (0.32, 0.85), (0.52, 0.95), (1, 0.2)],
                 [(0, 0.7), (0.108, 0.9), (0.27, 0.9), (0.52, 1), (1, 0.2)], 0.82, 3,
                 roll=[(0, 1), (0.243, 0.9), (0.34, 0), (1, 0)])


IN, OUT = (26.5, 1.5), (25.3, -1.5)     # vibrations per second and brightness: breathing in is quicker and brighter


def thinking():
    return fade(purr([(0.45, 0, *IN), (0.70, 0, *OUT)], 1.15, 5), 0.15)        # breathes in and out once


def thinking_long(seconds=60.0):
    """Falls asleep."""
    rng, breaths, at = np.random.default_rng(9), [], 0
    while at < seconds:
        for length, kind in ((0.7, IN), (1.1, OUT)):
            breaths.append((length * rng.uniform(0.9, 1.15), rng.uniform(-1, 0), *kind))
            at += breaths[-1][0]
    x = purr(breaths, seconds, 9)
    level = np.interp(np.arange(len(x)) / RATE, [0, 0.7, 1.8, 4, 12, 30, 60], [-38, -38, -51, -56, -59, -63, -66])
    return fade(x * gain(level - loudness(x[:RATE * REPEAT])), 0.05)


SOUNDS = instrument_set(thinking_long, softer=dict(thinking=4), wake=wake, end=end, ack=ack, nack=nack,
                        announce=announce, thinking=thinking)
