"""The list of sounds. Every set built with `standard_set` gets one file for each entry, in its own voice.

A new kind of sound is one new entry here.
"""

from dataclasses import dataclass

# The quiet counter layer of the thinking sound: down, up, down
_THINKING_COUNTER = (7470, 6420, 5790, 5150, 5790, 6420, 7470, 6420, 5790, 5150, 4810)


@dataclass(frozen=True)
class Event:
    purpose: str            # what it tells the listener, shown on the English listening page
    melody: str             # notes from "z" (low) to "g" (high), see dsp.SCALE; repeat a letter to hold the note
    rms: float              # loudness, 1.0 = full scale
    seed: int               # for sets with random parts, any number
    note: float = None      # seconds per note, default: the set's own tempo
    repeat: int = 1         # play the melody this often ...
    pause: float = 0.0      # ... with this pause in between, in seconds
    counter: tuple = None   # frequencies of the counter layer, default: against the direction of the melody
    endless: bool = False   # long stream made from the notes of the melody, meant to be cut off
    required: bool = False  # every set must have it


EVENTS = {
    "wake": Event("the satellite listens", "abacdce", 0.06, 42, required=True),
    "end": Event("the conversation is over", "ecba", 0.035, 43, required=True),
    "ack": Event("done, accepted", "ccee", 0.045, 46),
    "nack": Event("refused or failed", "bbzz", 0.05, 47, repeat=2, pause=0.07),
    "announce": Event("attention, before an announcement", "zbdf", 0.06, 45, repeat=2, pause=0.12),
    "thinking": Event("the command has arrived", "abcdcbabcde", 0.014, 44, note=0.040, counter=_THINKING_COUNTER),
    "thinking_long": Event("waiting for the answer, which cuts it off", "abcdefg", 0.03, 50, note=0.035, endless=True),
}
