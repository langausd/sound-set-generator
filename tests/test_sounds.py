"""Checks for every set in tones/sets/. The files in sounds/ must be what the code generates.

Run with: python3 -m unittest
"""

import re
import unittest
import wave
from pathlib import Path

import numpy as np

from tones import EVENTS, SETS, description, sounds
from tones.dsp import to_pcm
from tones.preview import pages

ROOT = Path(__file__).resolve().parent.parent
SOUNDS = ROOT / "sounds"
HINT = "run python3 generate.py"


def read(path):
    with wave.open(str(path)) as w:
        params = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(int), params


class TestSets(unittest.TestCase):
    def test_definition(self):
        for name, module in SETS.items():
            with self.subTest(set=name):
                self.assertRegex(name, r"^[a-z][a-z0-9]*$")
                self.assertTrue(description(name))
                required = {e for e, event in EVENTS.items() if event.required}
                self.assertLessEqual(required, set(module.SOUNDS), "missing sound")
                self.assertLessEqual(set(module.SOUNDS), set(EVENTS), "unknown event, see tones/events.py")

    def test_documented(self):
        for readme in ("README.md", "README.de.md"):
            listed = re.findall(r"^\| \*\*(\w+)\*\* \|", (ROOT / readme).read_text(encoding="utf-8"), re.M)
            self.assertEqual(sorted(listed), sorted(SETS), f"table of sets in {readme}")
            listed = re.findall(r"^\| `\*_(\w+)\.wav` \|", (ROOT / readme).read_text(encoding="utf-8"), re.M)
            self.assertEqual(sorted(listed), sorted(EVENTS), f"table of sounds in {readme}")

    def test_files_match_code(self):
        for name in SETS:
            for event, build in sounds(name):
                with self.subTest(set=name, event=event):
                    path = SOUNDS / name / f"{name}_{event}.wav"
                    self.assertTrue(path.exists(), HINT)
                    stored, params = read(path)
                    self.assertEqual(params, (1, 2, 48000))
                    x = build()
                    self.assertLess(np.abs(x).max(), 1, "clipping")
                    generated = to_pcm(x).astype(int)
                    self.assertEqual(len(stored), len(generated), HINT)
                    # other numpy versions or CPUs may round differently
                    self.assertLessEqual(np.abs(stored - generated).max(), 2, HINT)

    def test_16k_files(self):
        for name in SETS:
            peaks = []
            for event, _ in sounds(name):
                if EVENTS[event].endless:
                    continue
                with self.subTest(set=name, event=event):
                    path = SOUNDS / "16k" / f"{name}_{event}_16k.wav"
                    self.assertTrue(path.exists(), HINT)
                    x, params = read(path)
                    full, _ = read(SOUNDS / name / f"{name}_{event}.wav")
                    self.assertEqual(params, (1, 2, 16000))
                    self.assertAlmostEqual(len(x) * 3, len(full), delta=3)
                    peaks.append(np.abs(x).max())
            if peaks:
                self.assertAlmostEqual(max(peaks) / 32767, 10 ** (-0.2 / 20), places=3)

    def test_no_stray_files(self):
        expected = {f"{n}/{n}_{e}.wav" for n in SETS for e, _ in sounds(n)}
        expected |= {f"16k/{n}_{e}_16k.wav" for n in SETS for e, _ in sounds(n) if not EVENTS[e].endless}
        stray = {p.relative_to(SOUNDS).as_posix() for p in SOUNDS.rglob("*.wav")} - expected
        self.assertEqual(stray, set(), "files that belong to no set, delete them")

    def test_listening_pages(self):
        for name, content in pages().items():
            with self.subTest(page=name):
                self.assertEqual((ROOT / name).read_text(encoding="utf-8"), content, HINT)


if __name__ == "__main__":
    unittest.main()
