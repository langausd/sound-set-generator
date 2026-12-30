# Extending the collection

This is the short version. [HOWTO.md](HOWTO.md) walks the whole way from the idea to the finished set, with recordings,
measurements, listening tests and a complete example.

There are two directions, and they are independent of each other:

- **sets** (sound families): one file each in `tones/sets/`
- **sounds** (wake, ack, thinking ...): one entry each in `tones/events.py`

Every combination exists as a file. A new set gets all sounds, a new sound appears in all sets.

## Add a set

The file name is the name of the set, there is no list to maintain. All you need is one function that turns a melody into
samples, `standard_set` does the rest:

```python
"""Soft bell notes that ring on."""

import numpy as np

from ..dsp import RATE, fade_out, pitches
from ..patterns import standard_set

NOTE = 0.030  # seconds per note
RING = 0.25   # seconds each note rings


def build(letters, counter_freqs, note, seed):
    out = np.zeros(int(RATE * (note * len(letters) + RING)))
    t = np.arange(int(RATE * RING)) / RATE
    for i, freq in enumerate(pitches(letters)):
        start = int(RATE * note * i)
        out[start:start + len(t)] += np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.05)
    return fade_out(out, 0.02)


SOUNDS = standard_set(build, NOTE)
```

1. Save it as `tones/sets/bell.py`. Lower-case letters and digits only.
2. Listen while you work: `python3 generate.py bell -o out`
3. Add a row to the table of sets in `README.md` and `README.de.md`. The German listening page takes its texts from
   there.
4. `python3 generate.py bell` writes the files to `sounds/` and updates the listening pages.
5. `python3 -m unittest` checks that everything fits together.

More control:

- **Own melodies:** `standard_set(build, NOTE, melodies={"wake": "acbde", "end": "edca"})`. Notes go from `z` (low) to `g`
  (high), see `SCALE` in `tones/dsp.py`.
- **Second layer:** `counter_freqs` holds one frequency per note, moving against the melody. `duet.py` and `glass.py` use
  it, `clean.py` ignores it.
- **Random parts:** use `np.random.default_rng(seed)`, so that every run gives the same file.
- **Replace single sounds:** `SOUNDS.update(wake=my_wake)`, see `digital.py`. The function returns samples at 48 kHz. Use
  `level()` for the loudness.
- **A variant of an existing set:** copy the file, or import its functions as `duet.py` does with `clean.py`.
  The tng sets share `tones/console.py`.
- **An instrument with its own notes:** write one function per sound and pass them to `instrument_set` in
  `tones/acoustic.py`, see `glockenspiel.py`. It brings every sound to the same loudness as in the other sets, measured in
  dB(A). Lower those that still seem louder with `softer`, see `cat.py`. `recurring_theme` turns a short theme into the
  long thinking sound.

## Add a sound

Add an entry to `EVENTS` in `tones/events.py`, for example:

```python
    "timer": Event("a timer has finished", "acegg", 0.06, 48, repeat=3, pause=0.25),
```

1. Purpose, melody, loudness and a seed are enough. `repeat`, `pause` and the other fields are explained in the file.
2. Listen while you work: `python3 generate.py -o out`
3. Add a row to the table of sounds in `README.md` and `README.de.md`.
4. `python3 generate.py` writes the files for all sets, `python3 -m unittest` checks them.

If the shared melody does not suit one set, give that set its own with `melodies=` or replace the sound there.

## Rules

- Synthesize everything in code. No samples, no recordings, no copies of sounds from films, games or devices.
- By contributing you agree that code is under the [MIT license](LICENSE) and sound files are under
  [CC0 1.0](sounds/LICENSE).
