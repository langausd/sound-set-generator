"""Synthesized sounds for voice satellites: tones/events.py lists the sounds, tones/sets/ holds the sound families.

Every module in tones/sets/ is one set. It is picked up by its file name, there is no list to maintain.
The first line of its docstring describes the set, its dict SOUNDS maps events to functions that return samples.
"""

import importlib
import pkgutil

from . import sets
from .events import EVENTS

SETS = {
    m.name: importlib.import_module(f"{sets.__name__}.{m.name}")
    for m in sorted(pkgutil.iter_modules(sets.__path__), key=lambda m: m.name)
}


def description(name):
    return SETS[name].__doc__.strip().splitlines()[0]


def sounds(name):
    """The sounds of a set as (event, function), in the order of EVENTS."""
    return [(event, SETS[name].SOUNDS[event]) for event in EVENTS if event in SETS[name].SOUNDS]
