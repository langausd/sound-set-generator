"""Bridge console with purer notes and a soft start, the melody stands out."""

from ..console import console_set, run

# (Hz, level, Hz of a bright overtone). Low notes carry one, high notes stay pure. Capitals: only in the end sound.
NOTES = dict(
    z=(560, 0.90, 9850), a=(960, 0.96, 9040), b=(1190, 0.84, 9040), c=(1770, 0.96, 8540),
    d=(2420, 0.59, 0), e=(3220, 0.65, 0), f=(4700, 0.49, 0), g=(5600, 0.29, 0),
    Z=(530, 0.96, 9850), B=(1310, 0.59, 0), D=(2420, 0.65, 0),
)
BRIGHT = 0.85  # level of the bright overtone


def partials(freq, gain, bright):
    if not bright:
        return [(freq, gain), (freq * 1.37, gain * 0.15)]
    return [(freq, gain), (freq * 2.76, gain * 0.3), (freq * (5.40 if freq < 1000 else 3.90), gain * 0.5),
            (bright, BRIGHT)]


def voice(letters, counter_freqs, *rhythm):
    return run([partials(*NOTES[x]) for x in letters], *rhythm)


SOUNDS = console_set(swell_db=6, voice=voice, wake="zdbfcge", end="fcDaBZ", ack="dzacde",
                     soft=((10, 0.090), (14, 0.054)))
