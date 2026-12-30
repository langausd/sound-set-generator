# Building your own sound set, from the idea to the finished files

*[Deutsche Fassung](HOWTO.de.md)*

This guide walks the whole way once, with a kalimba (thumb piano) as the example. All numbers and outputs in it are real.
If you only need the interface, read the short version in [CONTRIBUTING.md](CONTRIBUTING.md).

1. [The idea: what should it sound like?](#1-the-idea-what-should-it-sound-like)
2. [Collecting: recordings and data](#2-collecting-recordings-and-data)
3. [Analyzing: what makes the sound?](#3-analyzing-what-makes-the-sound)
4. [A single note in Python](#4-a-single-note-in-python)
5. [From the note to the set](#5-from-the-note-to-the-set)
6. [Loudness](#6-loudness)
7. [Listening tests](#7-listening-tests)
8. [Adjusting: from impression to parameter](#8-adjusting-from-impression-to-parameter)
9. [The long thinking sound](#9-the-long-thinking-sound)
10. [Finishing](#10-finishing)

The way is not a straight line. You go through steps 4 to 8 several times. For the sets in here, one round was enough in
some cases, others took ten.

**What you need:** Python 3 with numpy, some patience and a pair of ears. Basic Python is enough.
[ffmpeg](https://ffmpeg.org/) helps with converting and [Audacity](https://www.audacityteam.org/) with viewing and cutting
recordings. Create a folder **next to** the repository for everything that does not belong into it:

```sh
pip install -r requirements.txt
mkdir ../sound-lab
```

## 1. The idea: what should it sound like?

Write it down before you program anything. A few sentences will do, but they save whole rounds later:

- **Three words for the character.** For the kalimba: warm, close, handmade.
- **Who or what makes the sound?** An instrument, an animal, a machine, a place? What can the model do, and what can it
  not do? A pan flute hops from pipe to pipe. When ours said no with a glide, it was wrong at once.
- **In which register?** Small speakers play hardly anything below about 300 Hz. Deep models need overtones that get
  through there, or they move up an octave.
- **What does each sound say in this world?** This is the most important question. The sounds should be understood without
  an explanation:

| Sound | Message | Proven shape | Audible length |
|---|---|---|---|
| `wake` | I am listening | rises | 0.3 to 0.5 s |
| `end` | The conversation is over | falls, quieter than `wake` | 0.3 to 0.5 s |
| `ack` | Done | check mark: briefly down, then up, last note held | 0.3 to 0.5 s |
| `nack` | Refused, failed | "uh-uh": two short falling runs, the second one lower | 0.4 to 0.6 s |
| `announce` | Attention, something is coming | two attempts or one calm sound | about 1 s |
| `thinking` | I got it | small movement without a goal, very quiet | 0.5 to 0.6 s |
| `thinking_long` | Still thinking | see [step 9](#9-the-long-thinking-sound) | 60 s |

"Audible" means: until the sound is 15 dB quieter than at its loudest moment. The file may be longer.

The shapes are suggestions. If your world has a language of its own, that one counts: cats say yes with a short, low
"brrh", and a check mark would mean "I want something" to them.

**The kalimba:** metal tines on a coconut shell, plucked with the thumbs. Five notes of a pentatonic scale, because
everything fits together in it. One octave higher than the model, so that small speakers can keep up. For no, the thumb
stops the tine at once, for an announcement both thumbs pluck together.

## 2. Collecting: recordings and data

### Recordings

You measure real recordings, but **nothing of them goes in**. All that the sets contain is numbers: pitches, levels, times.
Three rules keep it clean:

1. **Recordings stay outside the repository**, in `../sound-lab`. Do not commit them "just for a moment" either, the git
   history forgets nothing.
2. **Take the character, not the work.** Nobody owns the way a kalimba tine vibrates. Somebody does own a theme tune or the
   start-up sound of a device. Use your own melodies and pitches, even if the sound follows a model.
3. **Write down your sources**, best with link and license. They belong into the readme later.

Good places to look:

| Source | What for |
|---|---|
| [University of Iowa, Musical Instrument Samples](https://theremin.music.uiowa.edu/MIS.html) | orchestral instruments, single notes, recorded dry |
| [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Sounds) | rare instruments, nature, noises, every file shows its license |
| [Freesound](https://freesound.org/) | almost everything, mind the license of each file |
| [ESC-50](https://github.com/karolpiczak/ESC-50), [FSD50K](https://zenodo.org/records/4060432) | many examples of the same kind: cats, drops, doors, rain |
| [radio aporee](https://aporee.org/maps/) | places and atmospheres |

What matters:

- **Single notes instead of music.** In a piece everything overlaps, and little can be measured.
- **Recorded dry and close.** Reverb spoils every decay time.
- **Several examples**, at least three to five. Otherwise you rebuild a quirk of that one recording.
- **WAV or FLAC** if possible. MP3 drops quiet and high parts.

Convert everything that is not a WAV file with whole numbers:

```sh
ffmpeg -i ../sound-lab/recording.mp3 ../sound-lab/recording.wav
```

### Data instead of recordings

How a sound comes about is often known already. For many a table is enough:

| Source | What vibrates |
|---|---|
| string, open pipe, brass, voice | whole multiples: 1 : 2 : 3 : 4 … The levels of the multiples make the instrument |
| stopped pipe (pan flute) | mostly the odd ones: 1 : 3 : 5 : 7 |
| free bar (glockenspiel, chimes) | 1 : 2.76 : 5.40 : 8.93, shifted in real bars by their holes and thickness |
| tine clamped at one end (kalimba, music box) | 1 : 6.27 : 17.55 |
| singing bowl, bell | odd-looking ratios, and beats, because nothing is perfectly round |
| air bubble in water (drop) | a single tone, pitch = 3.26 / radius in meters ([Minnaert](https://en.wikipedia.org/wiki/Minnaert_resonance)), rising as it surfaces |

Further reading: [Euphonics](https://euphonics.org/) explains the physics of instruments, the series
[Synth Secrets](https://www.soundonsound.com/series/synth-secrets-sound-sound) rebuilds many of them on a synthesizer.
Experts from other fields help too: what cats say, we learned from [phonetics](https://vr.humlab.lu.se/projects/meowsic/).

**The kalimba:** Wikimedia Commons has
[single notes of a kalimba made from a coconut shell](https://commons.wikimedia.org/wiki/File:Kalimba_de_coco_(notas_sueltas)_03.wav)
(Luis Alvaz, CC BY-SA 4.0). Saved as `../sound-lab/kalimba.wav`.

## 3. Analyzing: what makes the sound?

First listen to the recording several times and look at its spectrogram in Audacity. Then measure. The tool lists where
sounds begin in the file:

```console
$ python3 -m tools.analyze ../sound-lab/kalimba.wav
17.42 s
   start    dB(A)   15 dB quieter after
  0.57 s   -61.0   0.13 s
  2.31 s   -35.0   0.29 s
  4.42 s   -36.7   0.41 s
  ...
```

Have a closer look at one of them:

```console
$ python3 -m tools.analyze ../sound-lab/kalimba.wav --start 2.31 --seconds 0.6
      Hz   ratio     dB   time constant
   256.0    1.00    0.0   0.298 s
   288.2    1.13  -23.6   0.306 s
   328.1    1.28  -10.9   0.304 s
   439.5    1.72  -24.2   0.085 s
   511.8    2.00   -9.6   0.177 s
   584.1    2.28  -25.7   0.168 s
  1642.6    6.42   -4.2   0.045 s
  4473.1   17.47  -20.4   0.012 s

    time    dB(A)   strongest   centroid
 0.000 s   -40.2     1617 Hz    1932 Hz
 0.037 s   -39.2     1641 Hz    1020 Hz
 0.075 s   -42.1      252 Hz     593 Hz
 0.112 s   -43.8      258 Hz     383 Hz
  ...
```

**The upper table** shows the partials, the single vibrations that the sound is made of:

- `ratio` compares each one with the strongest partial. Whole numbers point to a string or a pipe, others to metal, wood or
  glass. Choose another reference with `--base 256`.
- `dB` is the level at the beginning. Whatever is more than 30 dB quieter can usually be left out.
- `time constant` tells how fast it fades: after this time the partial is 8.7 dB quieter, after seven times as long it is
  gone. The tool leaves out everything below 10 ms, that is the noise of the stroke.

**The lower table** shows the course. `strongest` is the strongest frequency, this is where you see a glide. `centroid` is the
center of the spectrum, the higher, the brighter. `dB(A)` shows whether a sound starts hard or swells.

**The kalimba:** the second and the third partial are at 6.4 and 17.5 times the note, almost exactly where physics predicts
them for a clamped tine. With time constants of 45 and 12 ms they are gone quickly, they make the bright "ping" at the
beginning. The tones at 1.13 and 1.28 times do not fit a single tine: they are its neighbours, which ring along.

Now measure the other strokes and compare. 16 notes from two recordings gave this:

| | Middle | Range |
|---|---|---|
| time constant of the note itself | 0.33 s | 0.10 to 0.34 s |
| second partial, ratio | 6.37 | 6.26 to 6.42 |
| second partial, level | −10 dB | −35 to −4 dB |
| second partial, time constant | 42 ms | 11 to 46 ms |

The ratio is fixed, it is the fingerprint of the material. The level varies a lot, because it depends on the stroke. **Adopt
the values that are fixed, choose those that vary by ear.**

What the tool cannot do: separate partials that are closer than about 30 Hz, and describe noise. For breath, wind and friction
use the spectrogram in Audacity: which range is noisy, how loud, for how long? [Step 8](#example-the-thumb-on-the-kalimba) shows
how far you can take this.

## 4. A single note in Python

Build only **one** note first and listen to it. This is already a kalimba tine:

```python
import numpy as np

from tones.dsp import RATE, write_wav

t = np.arange(RATE) / RATE                                              # one second, 48000 points in time
x = np.sin(2 * np.pi * 261.6 * t) * np.exp(-t / 0.30)                   # the note itself rings for long
x += 0.4 * np.sin(2 * np.pi * 261.6 * 6.3 * t) * np.exp(-t / 0.04)      # the bright beginning is gone quickly
write_wav("../sound-lab/tine.wav", 0.3 * x)
```

The pattern is always the same: `level * vibration * envelope`, once for every partial, and add them all up. The measured
table becomes a list in the code. `gain(-8)` turns the level in dB into the factor 0.4.

This takes you far with everything that is struck or plucked. There are building blocks for other sounds, and a set to learn
from for each of them:

| Sound | How it works | Example |
|---|---|---|
| metal, wood, glass | partials with odd-looking ratios, each fades on its own | `glockenspiel.py`, `knock` in `zen.py` |
| wind instruments | whole multiples whose levels follow a fixed curve over frequency, brighter when loud, a little breath noise | `trombone.py`, `panflute.py` |
| voices and animals | like wind instruments, plus a gliding pitch and roughness | `cat.py`, `whale.py` |
| water | one sine that swells while its pitch climbs | `plop` in `zen.py` |
| synthesizer | detuned sawtooth waves and a filter that opens | `synth.py` |
| technical, metallic | FM synthesis, ring modulation, bitcrush | `chirp.py`, `digital.py`, `tones/dsp.py` |
| noise: breath, click, swish | `bandpass(rng.standard_normal(n), 500, 900)` with a short envelope | in almost all of them |

Three things everybody gets wrong once:

- **Gliding pitch:** not `np.sin(2 * np.pi * freq * t)` with a changing `freq`, that jumps. Add up the phase:
  `np.sin(2 * np.pi * np.cumsum(freq) / RATE)`.
- **Clicks:** every note needs a short rise (0.5 ms is enough) and a `fade` at its end.
- **Random numbers:** always `np.random.default_rng(seed)` with a fixed number. Otherwise every file sounds different, and
  the test complains.

**Now measure your own note with the same tool** and hold it next to the recording. For the kalimba, ratios and times were
right at once, but the beginning was too dark. In the first draft the second partial was at −11 dB, which put the centroid of
the stroke at 600 Hz. In a real, firmly plucked note it is 1900 Hz. With −8 dB, well within the measured range, it became
brighter.

## 5. From the note to the set

There are two ways:

- **`standard_set`** if your sound plays short, fast runs like the computer sets. You write one function, the melodies come from
  `tones/events.py`. That takes about 20 lines, see the example in [CONTRIBUTING.md](CONTRIBUTING.md).
- **`instrument_set`** if your sound needs melodies of its own. You write one function per sound. That is what we do here.

This is the whole set, saved as `tones/sets/kalimba.py`. The file name is the name of the set, its first line is the
description:

```python
"""Thumb piano with a coconut shell, warm and close."""

import numpy as np

from ..acoustic import arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme, unit
from ..dsp import RATE

# As measured: (ratio to the note, dB, time constant in seconds)
TINE = [(1, 0, 0.30), (2, -20, 0.15), (6.3, -8, 0.04), (17.5, -20, 0.012)]
NEIGHBOURS = (1.13, 1.28)       # the next tines ring along, 23 dB quieter


def tine(note, seconds, damping, rng):
    """One plucked tine. `damping` is the time constant of the thumb that comes back to it."""
    t = np.arange(int(RATE * seconds)) / RATE
    x = gain(-14) * unit(bandpass(rng.standard_normal(len(t)), 500, 900)) * np.exp(-t / 0.008)     # the shell
    for ratio, db, ring in TINE:
        freq = hz(note) * ratio
        if freq < 18000:
            x += gain(db) * np.sin(2 * np.pi * freq * t + rng.uniform(0, 6.28)) * np.exp(-t / ring - t / damping)
    for ratio in NEIGHBOURS:
        x += gain(-23) * np.sin(2 * np.pi * hz(note) * ratio * t) * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.01))
    return x * np.minimum(1, t / 0.0005)


def play(notes, seconds, seed):
    """notes = [(start in seconds, note, level, damping in seconds)]"""
    rng = np.random.default_rng(seed)
    parts = [(start, level, tine(note, seconds - start, damping, rng)) for start, note, level, damping in notes]
    return fade(arrange(parts, seconds), 0.08)


def wake():
    return play([(0, "A4", 0.7, 0.2), (0.06, "C5", 0.8, 0.2), (0.12, "E5", 0.9, 0.2), (0.18, "A5", 1, 0.2)], 0.65, 1)


def end():
    return play([(0, "A5", 0.8, 0.15), (0.07, "E5", 0.9, 0.15), (0.14, "A4", 1, 0.2)], 0.60, 2)


def ack():      # a check mark: briefly down, then up
    return play([(0, "E5", 0.8, 0.1), (0.06, "D5", 0.8, 0.1), (0.15, "G5", 1, 0.2)], 0.60, 3)


def nack():     # "uh-uh": two short falling pairs, the second one lower
    return play([(0, "D5", 0.9, 0.05), (0.07, "C5", 1, 0.06), (0.26, "A4", 0.9, 0.05), (0.33, "G4", 1.1, 0.12)], 0.70, 4)


def announce():     # both thumbs at once, twice
    return play([(0, "A4", 1, 0.6), (0.006, "E5", 0.8, 0.6), (0.32, "C5", 1, 0.9), (0.326, "G5", 0.8, 0.9)], 1.50, 5)


def thinking():
    notes = ["A4", "E5", "C5", "G5", "D5", "A5"]
    return play([(0.075 * i, note, 0.8, 0.1) for i, note in enumerate(notes)], 0.75, 6)


THEMES = [["A4", "E5", "D5", "G5"], ["A4", "E5", "G5", "D5"], ["C5", "G5", "E5", "A5"]]


def thinking_long(seconds=60.0):
    def entry(variation, i):
        notes = zip((0, 0.16, 0.32, 0.56), THEMES[variation], (0.8, 0.9, 0.8, 1), (0.25, 0.25, 0.25, 0.4))
        return play(list(notes), 1.6, 100 + i)

    return recurring_theme(seconds, entry, [0, 0, 1, 0, 2])


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
```

How it is built:

- `TINE` is the measured table, with round values.
- `tine` builds one note. New compared to step 4 are the short knock of the shell, the neighbouring tines and the thumb that
  stops the tine (`damping`).
- `play` puts notes together: start, note, level, damping.
- There is one function with its notes for every sound. This is where the composing happens.
- `instrument_set` brings everything to the right loudness and makes a set of it.

This kalimba is complete, but still a little too clean: you do not hear a thumb. It follows in
[step 8](#example-the-thumb-on-the-kalimba).

What helps with composing:

- **Few notes.** Three or four are enough for `wake`. It is heard dozens of times a day.
- **50 to 70 ms between notes** feel like one gesture, from about 120 ms you start counting them.
- **The last note carries the message.** Let it ring longest.
- **Begin every sound differently.** It is recognized by its first 100 ms. Our garden began `wake` and `ack` with the same
  drop, and they were easily mistaken for each other.

Generate and listen without changing anything in the repository:

```sh
python3 generate.py kalimba -o ../sound-lab/out
```

## 6. Loudness

`instrument_set` brings every sound to the same level as in the other sets, measured in dB(A) over the loudest 125 ms. This unit
weights frequencies roughly the way the ear hears quiet sounds. The targets are in `LOUDNESS` in `tones/acoustic.py`. So at
first you do not have to care.

But the ear is not quite that simple. **Deep, steady and sudden sounds seem louder** than dB(A) says. That is what `softer` is
for, the reduction in dB per sound:

```python
SOUNDS = instrument_set(thinking_long, softer=dict(wake=2.5, end=2.5), wake=wake, ...)
```

The purring cat needed 4 to 6 dB, the water drops 2.5 dB.

## 7. Listening tests

Measuring gets you close, the ear has to decide. This tool writes a page with one button per file, all equally loud. Otherwise
the difference in volume is the only thing you hear: louder always seems better at first.

```sh
ffmpeg -ss 2.31 -t 0.6 -i ../sound-lab/kalimba.wav ../sound-lab/original.wav       # cut out one note
python3 -m tools.compare ../sound-lab/test.html ../sound-lab/original.wav \
    "A, as measured=../sound-lab/a.wav" "B, brighter=../sound-lab/b.wav"
```

The page contains all the sounds, so keep it private as soon as it includes a recording by someone else.

What worked well:

- **Two or three candidates, not more.** With long rows the memory for sounds gives up.
- **Candidates that differ in one thing.** Otherwise you do not know afterwards what made the difference.
- **Click one at a time**, as often as you like, right next to the model. No rows cut together.
- **Mixing is allowed.** "The structure of B, but as low as C" was the best answer more than once.
- **Listen on the real device.** The small speaker of a satellite sounds different from headphones. For ESP32 devices take the
  files in `16k/`.
- **All seven sounds in a row**, without looking at the screen. Do you know what each of them wants to say?
- **Once more on the next day**, and then for a week in everyday life. What is exciting at first is sometimes annoying the
  thirtieth time.
- **Ask others**, without telling them beforehand what they should hear.

### A second opinion from the computer

A sound classifier such as [YAMNet](https://www.tensorflow.org/hub/tutorials/yamnet) knows 521 kinds of sounds and says what it
takes yours for. That is useful with instruments and nature, when you have listened for too long yourself. Test the real recording
with it too, or you have no yardstick: it does not recognize real wood blocks at all, and our drop that sounded like a gunshot
was a perfect "plop" to it. It adds to the ear, it does not replace it.

## 8. Adjusting: from impression to parameter

The art is to turn an impression into a number. All of these examples come from the work on the sets in here:

| Impression | Cause | What helped |
|---|---|---|
| "sounds flat" | only fundamentals, no movement | overtones, a slightly detuned second voice, a second layer in the opposite direction |
| "beepy", "like a whistle" | ends on a single high, pure tone | end lower, give the last note partials, stop more abruptly |
| "claps" (bamboo) | 40 ms of noise in the stroke | noise cut to 6 ms |
| "like a xylophone" (bamboo) | main tone rings with a time constant of 50 ms | 27 ms |
| "like a gunshot" (drop) | loudest right at the beginning | let it swell for 40 to 60 ms |
| "metallic" (drop) | a tone that rings on, even at −30 dB | leave it out completely |
| "too noisy" (cat) | breath too loud and overtones too bright | breath from −20 to −36 dB, timbre darker by 4.5 dB per octave |
| "drumming" (purr) | pulses vary and ring for too long | even pulses of 4 ms |
| "exaggerated vibrato" | an echo on top of the note that still rings | start the echo after the note has ended |
| "too long" | rings on after the last note | measure the audible length and match it to the table in step 1 |
| "short and meaningless" (`ack`) | just one step up | check mark, last note held |
| "too harmonious" (`nack`) | notes held for long | two quick runs, the second one lower and calmer |
| "sounds like the wake sound" | same beginning | begin with a different sound |

How to go about it:

- **Change one thing at a time** and keep the old version.
- **Coarse first, then fine.** Double and halve the value first. Once the direction is clear, go on in small steps.
- **Measure before and after.** Sometimes a change did not do at all what you think.
- **Take notes**, also of what you rejected and why. Otherwise you will try it again in two weeks.
- **Know when to stop.** If two candidates only differ in direct comparison, take one.

### Example: the thumb on the kalimba

The kalimba from step 5 has the right notes, and still something was missing. It took four rounds:

| Impression | Measured in the recordings | In the code |
|---|---|---|
| "The finger is missing, a short scrape right before the stroke" | noise from 600 Hz to 10 kHz that begins about 35 ms before the note and swells until the tine lets go | `LEAD`, `SCRAPE` |
| "Too even, it is more like two rough surfaces" | jerks of a few milliseconds, each with a level and a color of its own, and the overtones of the tine rattle along | `jerk`, `JERKS`, `RATTLE` |
| "There is a carpet of noise that reaches into the note, sometimes short, sometimes long" | the thumb slides on for 30 to 110 ms, and the shell murmurs for about 200 ms. Our noise was gone after 40 ms | `SLIDE`, `UNEVEN`, `murmur` |
| "Every stroke sounds a little different" | overtones and shell change by a few dB from stroke to stroke, because the hand never holds it in the same way. Our overtones were always the same | `SHELL`, `GRIP` |

These lines go below `NEIGHBOURS`, and the new `tine` replaces the old one:

```python
LEAD = 0.045                # the thumb touches the tine this long before it sounds
SCRAPE = -26                # dB against the note, right before the tine lets go
SLIDE = (0.02, 0.12)        # seconds the thumb slides on afterwards, different every time
JERKS = (0.002, 0.010)      # seconds from one jerk to the next, because skin and metal catch and slip
UNEVEN = (1, 5)             # dB, how much the jerks differ before and after the tine lets go
RATTLE = [(6.6, -6), (18.3, -6), (35.5, -6)]    # overtones of the tine under the thumb: ratio, dB
SHELL = 750                 # Hz, resonance of the shell
GRIP = 2                    # dB, how much the hand changes the sound from note to note


def ring(x, freq, seconds):
    """Something with the resonance `freq` is set in motion by x."""
    t = np.arange(len(x)) / RATE
    return unit(np.convolve(x, np.sin(2 * np.pi * freq * t) * np.exp(-t / seconds))[:len(x)])


def jerk(freq, shell, seconds, rng):
    """Two rough surfaces slip a little: a short scratch that makes shell and tine rattle, never twice the same."""
    t = np.arange(int(RATE * seconds * 1.5)) / RATE
    x = rng.standard_normal(len(t)) * np.minimum(1, t / 0.0004) * np.exp(-t / seconds)
    scratch = unit(bandpass(x, 1300, 10000)) + ring(x, shell * rng.uniform(0.8, 1.3), 0.001)
    for ratio, db in RATTLE:
        if freq * ratio < 14000:
            scratch += gain(db + rng.normal(0, 5)) * ring(x, freq * ratio * rng.uniform(0.98, 1.04), 0.001)
    return unit(fade(scratch, seconds / 2))


def thumb(freq, shell, rng):
    """The thumb rubs over the tine, louder and louder until it lets go after LEAD seconds, and slides on."""
    stop = LEAD + rng.uniform(*SLIDE)
    parts, start = [], rng.uniform(0, 0.3 * LEAD)
    while start < stop:
        seconds = rng.uniform(*JERKS)
        parts.append((start, gain(rng.normal(0, UNEVEN[start > LEAD])), jerk(freq, shell, seconds, rng)))
        start += seconds
    t = np.arange(int(RATE * 0.5)) / RATE
    curve = np.interp(t, [0, LEAD, LEAD + 0.015, stop, stop + 0.03], [-28, 0, -13, -18, -60])
    x = gain(SCRAPE + curve) * arrange(parts, 0.5)

    t = t[:-int(RATE * LEAD)]       # the moment when the tine lets go: a snap, and the shell murmurs for a while
    snap = sum(unit(bandpass(rng.standard_normal(len(t)), f, f)) for f in (800, 2000, 7000)) * np.exp(-t / 0.003)
    murmur = unit(bandpass(rng.standard_normal(len(t)), 0.8 * shell, 1.8 * shell)) * np.exp(-t / rng.uniform(0.05, 0.12))
    x[-len(t):] += gain(-20) * snap + gain(-37) * murmur
    return x


def tine(note, seconds, damping, rng):
    """One plucked tine. `damping` is the time constant of the thumb that comes back to it."""
    t = np.arange(int(RATE * seconds)) / RATE
    shell = SHELL * 2 ** rng.normal(0, GRIP / 10)        # the hand never holds the shell twice in the same way
    x = unit(bandpass(rng.standard_normal(len(t)), 0.7 * shell, 1.25 * shell)) * np.exp(-t / 0.008)
    x *= gain(-14 + rng.normal(0, GRIP))
    for ratio, db, decay in TINE:
        freq = hz(note) * ratio
        if freq < 18000:
            level = gain(db + rng.normal(0, GRIP) * (ratio > 1))
            x += level * np.sin(2 * np.pi * freq * t + rng.uniform(0, 6.28)) * np.exp(-t / decay - t / damping)
    for ratio in NEIGHBOURS:
        level = gain(-23 + rng.normal(0, GRIP))
        x += level * np.sin(2 * np.pi * hz(note) * ratio * t) * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.01))
    x = np.concatenate([np.zeros(int(RATE * LEAD)), x * np.minimum(1, t / 0.0005)])
    noise = thumb(hz(note), shell, rng)[:len(x)]
    x[:len(noise)] += noise
    return x
```

All notes now begin `LEAD` seconds later. To keep the end from being cut off, the last line of `play` becomes
`return fade(arrange(parts, seconds + LEAD), 0.08)`.

What we learned from it:

- **Do not only measure the average.** The average of many strokes is smooth, and that is just how our first scrape sounded.
  What makes a sound come alive are the differences: from one moment to the next, and from one stroke to the next.
- **Listen to three strokes in a row.** A single one does not tell whether it is always the same. This is the one case where a
  short row is better than single sounds.
- **Take all three from the same recording.** One of ours came from another one, and the difference between two recordings is
  larger than the one between two strokes. Twice the `GRIP` sounded like two different kalimbas.
- **Leave out what belongs to the recording.** Part of the carpet is the noise of the microphone.

## 9. The long thinking sound

It bridges long waits and is the most difficult sound of a set. Four of our sets needed three rounds here. The answer cuts it off,
so it must be able to end anywhere. These rules came out of it:

- **A short theme that returns**, about every 3 seconds and in slight variations. Endless random runs get on the nerves.
- **Clear once, then 10 dB quieter at once**, and slowly fading from there.
- **More silence than sound.** 40 % of the time is pleasant, 80 % is intrusive.
- **The same voice as in the rest of the set.**

`recurring_theme` takes care of the first two. You only supply the theme and the order of its variations, as in the example above.
Instead of a theme, something steady that breathes works too, see `synth.py` and `cat.py`.

One trap: **the beginning must sound the same for every length.** If the number of random values depends on `seconds`, the file of
60 seconds sounds different from the sample of 20 you listened to. That is why every repetition in the example gets a random
number of its own (`100 + i`).

## 10. Finishing

1. Add a row to both tables of sets, in `README.md` and `README.de.md`:
   `| **kalimba** | thumb piano on a coconut shell, warm and close |`
2. `python3 generate.py kalimba` writes the files to `sounds/` and updates the listening pages.
3. `python3 -m unittest` checks that everything fits together.
4. **Listen to the finished files once more**, above all to the long thinking sound in full length. They must sound exactly like
   the samples you decided on.
5. Name the sources you measured.
6. Make sure that no recording slips in: `git status` may only show your set, its sounds, the readmes and the listening pages.

And if the set turned out well: a pull request is welcome.
