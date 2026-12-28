"""Shared building blocks: scale, levels, filters, mixing, WAV output. Samples are float arrays at 48 kHz, mono."""

import wave

import numpy as np

RATE = 48000

# Pitches in Hz, roughly a fourth apart. Melodies are written as strings, e.g. "abacdce".
SCALE = dict(z=831, a=1109, b=1481, c=1976, d=2638, e=3521, f=4700, g=5589)
# The quiet counter layer sits above the melody and moves against it: this order falls, reversed it rises.
COUNTER = [9370, 8260, 7470, 6420, 5790, 5150, 4810]
HALF_OCTAVE_DOWN = 2 ** -0.5

# Note sequences shared by the sets
THINKING = "abcdcbabcde"  # up, down, up again; the counter layer does the opposite
THINKING_COUNTER = [7470, 6420, 5790, 5150, 5790, 6420, 7470, 6420, 5790, 5150, 4810]
THINKING_NOTE = 0.040  # seconds per note
STREAM = "abcdefg"
STREAM_NOTE = 0.035
ANNOUNCE = "zbdf"
ANNOUNCE_PAUSE = 0.12

# Loudness (RMS, 1.0 = full scale). The end sound is quieter than the wake sound on purpose.
RMS_WAKE = 0.06
RMS_END = 0.035
RMS_THINKING = 0.014
RMS_THINKING_INTRO = 0.03
RMS_ANNOUNCE = 0.06


def pitches(letters, factor=1.0):
    return [SCALE[x] * factor for x in letters]


def counter(count, rising):
    """Counter layer with `count` notes: falls against a rising melody, rises against a falling one."""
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


def announcement(first, second, note, count=len(ANNOUNCE)):
    """Two short rising chirps with a pause between them, to catch attention before an announcement."""
    length = int(RATE * note * count)
    start = length + int(RATE * ANNOUNCE_PAUSE)
    out = np.zeros(start + len(second))
    out[: len(first)] += first / peak(first)
    out[start:] += second / peak(second)
    return level(out, RMS_ANNOUNCE, (start + length) / RATE)


def thinking_stream(run, letters, step, seconds=60.0, start_db=-12, end_db=-24, fall_seconds=30):
    """Long thinking sound, meant to be cut off by the answer.

    One rising run at full level, then an endless stream of rising runs of 5 to 7 random notes. Its volume follows
    half sine waves whose period grows from 1 s to 3 s while the level drops from start_db to end_db.
    `run(letters, seed)` returns the samples of one run.
    """
    rng = np.random.default_rng(12)
    intro = run(letters, 50)
    intro = intro / peak(intro)
    intro_length = int(RATE * step * len(letters))

    stream = np.zeros(int(RATE * (seconds + 1)))
    pos, i = 0, 0
    while pos < len(stream) - RATE:
        count = int(rng.integers(5, 8))
        chosen = sorted(rng.choice(list(letters), count, replace=False), key=letters.index)
        x = run("".join(chosen), 100 + i)
        x = x / peak(x)
        end = min(len(stream), pos + len(x))
        stream[pos:end] += x[: end - pos]
        pos += int(RATE * step * count)
        i += 1

    envelope = np.zeros(len(stream))
    start = pos = intro_length + int(RATE * 0.15)
    period = 1.0
    while pos < len(stream):
        n = int(RATE * period)
        k = np.arange(min(n, len(stream) - pos))
        progress = min(1.0, (pos - start) / RATE / fall_seconds)
        gain = 10 ** ((start_db + (end_db - start_db) * progress) / 20)
        envelope[pos:pos + len(k)] = np.maximum(0, np.sin(2 * np.pi * k / n))
        envelope[pos:pos + len(k)] *= gain
        pos += n
        period = min(3.0, period * 1.2)

    out = stream * envelope
    out[: len(intro)] += intro
    out = fade_out(out[: int(RATE * seconds)], 0.05)
    out *= RMS_THINKING_INTRO / rms(out[:intro_length])
    return level(out, rms(out))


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
