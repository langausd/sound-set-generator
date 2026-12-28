"""The WAV files in sounds/ must be what the code generates. Run with: python3 -m unittest"""

import unittest
import wave
from pathlib import Path

import numpy as np

from tones import SETS
from tones.dsp import to_pcm

SOUNDS = Path(__file__).resolve().parent.parent / "sounds"


def read(path):
    with wave.open(str(path)) as w:
        params = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(int), params


class TestSounds(unittest.TestCase):
    def test_files_match_code(self):
        for name, module in SETS.items():
            for event, build in module.SOUNDS.items():
                with self.subTest(set=name, event=event):
                    stored, params = read(SOUNDS / name / f"{name}_{event}.wav")
                    self.assertEqual(params, (1, 2, 48000))
                    generated = to_pcm(build()).astype(int)
                    self.assertEqual(len(stored), len(generated))
                    # other numpy versions or CPUs may round differently
                    self.assertLessEqual(np.abs(stored - generated).max(), 2)

    def test_16k_files(self):
        for name, module in SETS.items():
            peaks = []
            for event in module.SOUNDS:
                if event.startswith("thinking"):
                    continue
                with self.subTest(set=name, event=event):
                    x, params = read(SOUNDS / "16k" / f"{name}_{event}_16k.wav")
                    full, _ = read(SOUNDS / name / f"{name}_{event}.wav")
                    self.assertEqual(params, (1, 2, 16000))
                    self.assertAlmostEqual(len(x) * 3, len(full), delta=3)
                    peaks.append(np.abs(x).max())
            self.assertAlmostEqual(max(peaks) / 32767, 10 ** (-0.2 / 20), places=3)

    def test_no_stray_files(self):
        expected = {f"{n}/{n}_{e}.wav" for n, m in SETS.items() for e in m.SOUNDS}
        expected |= {f"16k/{n}_{e}_16k.wav" for n, m in SETS.items() for e in m.SOUNDS if not e.startswith("thinking")}
        self.assertEqual({str(p.relative_to(SOUNDS)) for p in SOUNDS.rglob("*.wav")}, expected)


if __name__ == "__main__":
    unittest.main()
