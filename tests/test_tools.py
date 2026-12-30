"""Checks for the measuring and listening tools. Run with: python3 -m unittest"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from tones.dsp import RATE, write_wav
from tools import analyze, compare

PARTIALS = [(300, 0, 0.4), (1700, -10, 0.1), (5000, -20, 0.015)]


class TestTools(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        t = np.arange(RATE) / RATE
        x = sum(10 ** (db / 20) * np.sin(2 * np.pi * freq * t) * np.exp(-t / decay) for freq, db, decay in PARTIALS)
        write_wav(self.folder / "x.wav", np.concatenate([np.zeros(RATE // 2), 0.5 * x]))

    def test_analyze(self):
        x = analyze.read(self.folder / "x.wav")
        (start, _, _), = analyze.onsets(x)
        self.assertAlmostEqual(start, 0.5, delta=0.03)      # rather a little early
        found = analyze.partials(x[RATE // 2:])
        self.assertEqual(len(found), len(PARTIALS))
        for (freq, db, decay), expected in zip(found, PARTIALS):
            self.assertAlmostEqual(freq, expected[0], delta=2)
            self.assertAlmostEqual(db - found[0][1], expected[1], delta=2)
            self.assertAlmostEqual(decay, expected[2], delta=expected[2] * 0.15)

    def test_compare(self):
        page = self.folder / "page.html"
        with mock.patch.object(sys, "argv", ["compare", str(page), f"A < B={self.folder / 'x.wav'}"]):
            compare.main()
        self.assertIn(">A &lt; B</button>", page.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
