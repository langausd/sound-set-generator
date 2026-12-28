"""Synthesized sounds for voice satellites. Each set module has a dict SOUNDS: event -> function returning samples."""

from . import chirp, clean, digital, duet, glass

SETS = {"glass": glass, "duet": duet, "chirp": chirp, "digital": digital, "clean": clean}
