"""Shared parts of the instrument sets: notes, loudness, envelopes, reverb and the recurring theme.

These sets play instruments in their own register, so they bring their own notes instead of the melodies in events.py.
"""

from functools import partial

import numpy as np

from .dsp import RATE, rms

SEMITONES = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
# Loudest 125 ms of each sound in dB(A), matched to glass and tng1. The long thinking sounds set their own level.
LOUDNESS = dict(wake=-21.5, end=-26.5, ack=-25.5, nack=-27, announce=-23, thinking=-35.5)
# Level of the recurring theme in dB: once clearly, then much quieter at once, then slowly fading further
THEME_LEVELS = (0, -10, -12, -14, -16, -17, -18, -19, -20, -21, -22, -23, -24)


def hz(note):
    """Frequency of a note such as "C4", "F#5" or "Bb3"."""
    steps = SEMITONES[note[0]] + note.count("#") - note[1:].count("b") + 12 * (int(note[-1]) + 1)
    return 440 * 2 ** ((steps - 69) / 12)


def gain(db):
    return 10 ** (db / 20)


def unit(x):
    """Scale to RMS 1."""
    return x / rms(x)


def bandpass(x, low, high):
    """Zero-phase band-pass, second order on both sides."""
    spectrum = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    spectrum = spectrum / np.sqrt(1 + (low / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / high) ** 4)
    return np.fft.irfft(spectrum, len(x))


def smooth(x, seconds, mode="edge"):
    """Moving average with a Hann window. `mode` says what comes before and after x, see np.pad."""
    n = int(RATE * seconds)
    window = np.hanning(n)
    x = np.pad(x, n // 2, mode)
    size = len(x) + n
    out = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(window / window.sum(), size), size)
    return out[(n - 1) // 2 + n // 2:][:len(x) - n // 2 * 2]


def fade(x, seconds):
    """Fade out along a squared cosine."""
    n = min(len(x), int(RATE * seconds))
    return np.concatenate([x[:len(x) - n], x[len(x) - n:] * np.cos(np.linspace(0, np.pi / 2, n)) ** 2])


def arrange(parts, seconds):
    """Add up parts given as (start in seconds, level, samples). Whatever is longer than `seconds` is cut off."""
    out = np.zeros(int(RATE * seconds))
    for start, amount, x in parts:
        k = int(RATE * start)
        x = x[:max(0, len(out) - k)]
        out[k:k + len(x)] += amount * x
    return out


def reverb(x, seconds, db, echoes, band, cutoff, seed):
    """Add a dense tail and a few distinct echoes [(seconds, dB)]. `db` is their level against the dry sound."""
    rng = np.random.default_rng(seed)
    n = int(RATE * seconds)
    t = np.arange(n) / RATE
    room = bandpass(rng.standard_normal(n) * np.exp(-t / (seconds / 5)) * np.minimum(1, t / 0.03), *band)
    room /= np.sqrt((room ** 2).sum())
    for start, level in echoes:
        if start < seconds:
            room[int(RATE * start)] += gain(level) * 1.3
    length = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, 2 * length) * np.fft.rfft(room, 2 * length))[:length]
    wet = steep_lowpass(wet, cutoff)
    wet[:len(x)] += x * gain(-db)
    return wet


def steep_lowpass(x, cutoff):
    """Zero-phase low-pass, fourth order."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / cutoff) ** 4), len(x))


def a_weighted(x):
    """Weight the frequencies the way the ear hears quiet sounds."""
    f2 = np.fft.rfftfreq(len(x), 1 / RATE) ** 2
    weight = 1.2589 * 12194 ** 2 * f2 ** 2 / (
        (f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2) + 1e-9)
    return np.fft.irfft(np.fft.rfft(x) * weight, len(x))


def loudness(x, window=0.125):
    """Loudest stretch of `window` seconds in dB(A)."""
    n = int(RATE * window)
    energy = np.cumsum(np.concatenate([[0], a_weighted(x) ** 2, np.zeros(n)]))
    return 10 * np.log10(np.maximum((energy[n:] - energy[:-n]) / n, 1e-12).max())


def mean_loudness(x, start=1, end=10):
    """Average level in dB(A). For long sounds it says more than the loudest moment."""
    return 10 * np.log10((a_weighted(x)[int(RATE * start):int(RATE * end)] ** 2).mean() + 1e-14)


def waves(length, start, first, longest, start_db, end_db, fall_seconds=30):
    """Half sine waves that get longer and quieter: the envelope and a list of (start, seconds, level)."""
    envelope = np.zeros(length)
    begin = pos = int(RATE * start)
    seconds, found = first, []
    while pos < length:
        n = int(RATE * seconds)
        k = np.arange(min(n, length - pos))
        level = gain(start_db + (end_db - start_db) * min(1, (pos - begin) / RATE / fall_seconds))
        envelope[pos:pos + len(k)] = level * np.sin(np.pi * k / n)
        found.append((pos / RATE, seconds, level))
        pos += n
        seconds = min(longest, seconds * 1.2)
    return envelope, found


def recurring_theme(seconds, play, order, every=2.9, first=-30.5, window=0.125):
    """Long thinking sound: a short theme that comes back in slight variations, see THEME_LEVELS.

    play(variation, i) returns the samples of entry number i, `order` lists the variations. `window` is the time over
    which loudness is compared. Take a longer one if some instruments sustain their notes and others do not.
    """
    out = np.zeros(int(RATE * (seconds + 3)))
    for i in range(int((seconds - 0.3) / every) + 1):
        x = play(order[i % len(order)], i)
        k = int(RATE * (i * every))
        out[k:k + len(x)] += x * gain(first + THEME_LEVELS[min(i, len(THEME_LEVELS) - 1)] - loudness(x, window))
    return fade(out[:int(RATE * seconds)], 0.05)


def instrument_set(thinking_long, softer=None, **sounds):
    """SOUNDS of a set, made from one function per event. Brings every sound to its LOUDNESS.

    softer = {event: dB} is for those that seem louder than dB(A) says, because they are very deep, sudden or steady.
    """
    def finished(event):
        x = sounds[event]()
        return x * gain(LOUDNESS[event] - (softer or {}).get(event, 0) - loudness(x))

    return {**{event: partial(finished, event) for event in sounds}, "thinking_long": thinking_long}
