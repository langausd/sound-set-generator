"""Shared building blocks: scale, levels, filters, mixing, WAV output. Samples are float arrays at 48 kHz, mono."""

import wave

import numpy as np

RATE = 48000

# Pitches in Hz, roughly a fourth apart. Melodies are written as strings, e.g. "abacdce".
SCALE = dict(z=831, a=1109, b=1481, c=1976, d=2638, e=3521, f=4700, g=5589)
# The quiet counter layer sits above the melody and moves against it: this order falls, reversed it rises.
COUNTER = [9370, 8260, 7470, 6420, 5790, 5150, 4810]
HALF_OCTAVE_DOWN = 2 ** -0.5


def pitches(letters, factor=1.0):
    return [SCALE[x] * factor for x in letters]


def counter(count, rising):
    """Counter layer with `count` notes. It should rise against a falling melody and fall against a rising one."""
    if count > len(COUNTER) - rising:  # longer than the note list: even steps over the same range
        return list(np.geomspace(COUNTER[-1], COUNTER[0], count)[:: 1 if rising else -1])
    return sorted(COUNTER[-count - 1:-1]) if rising else COUNTER[:count]


def rms(x):
    return np.sqrt((x ** 2).mean())


def level(x, target, first_seconds=None):
    """Add 20 ms of silence and scale to an RMS level, measured over the first seconds only if given."""
    x = np.concatenate([x, np.zeros(int(RATE * 0.02))])
    part = x[: int(RATE * first_seconds)] if first_seconds else x
    x = x * (target / rms(part))
    peak = np.abs(x).max()
    return x * (0.98 / peak) if peak > 0.98 else x


def mix(loud, quiet, quiet_db, measure=rms):
    """Add the quiet layer `quiet_db` relative to the loud one, both normalized with `measure` first."""
    n = max(len(loud), len(quiet))
    a = np.pad(loud, (0, n - len(loud)))
    b = np.pad(quiet, (0, n - len(quiet)))
    return a / measure(a) + 10 ** (quiet_db / 20) * b / measure(b)


def peak(x):
    return np.abs(x).max()


def fade_out(x, seconds, power=1):
    n = min(len(x), int(RATE * seconds))
    x[-n:] *= np.linspace(1, 0, n) ** power
    return x


def lowpass(x, cutoff, rate=RATE):
    """Zero-phase low-pass, second order."""
    spectrum = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / rate)
    return np.fft.irfft(spectrum / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def bitcrush(x, share, hold=3, bits=6):
    """Mix in a sample-and-hold, coarsely quantized copy."""
    if share <= 0:
        return x
    steps = 2 ** (bits - 1)
    held = np.repeat(x[::hold], hold)[: len(x)]
    held = np.round(held / np.abs(held).max() * steps) / steps * np.abs(x).max()
    return (1 - share) * x + share * held


def saturate(x, drive, asymmetry):
    """Soft clipping adds overtones like a small, driven speaker. Asymmetry adds even harmonics."""
    x = x / np.abs(x).max()
    y = np.tanh(drive * (x + asymmetry)) - np.tanh(drive * asymmetry)
    return y - np.convolve(y, np.ones(480) / 480, mode="same")  # remove the DC offset


def to_16k(x):
    """48 kHz -> 16 kHz: windowed-sinc low-pass at 7.6 kHz, then every third sample."""
    n = np.arange(255) - 127
    fc = 7600 / RATE
    h = 2 * fc * np.sinc(2 * fc * n) * np.kaiser(255, 8.6)
    return np.convolve(x, h / h.sum(), mode="same")[::3]


def to_pcm(x):
    return (np.clip(x, -1, 1) * 32767).astype("<i2")


def write_wav(path, x, rate=RATE):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(to_pcm(x).tobytes())
