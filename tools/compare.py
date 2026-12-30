"""Write a page for listening tests: every file gets a button, all play at the same loudness.

python3 -m tools.compare ../page.html reference.wav A.wav B.wav "C, less ring=other.wav"

The page contains the sounds. Do not publish it if one of them is a recording that belongs to someone else.
"""

import argparse
import base64
import tempfile
from html import escape
from pathlib import Path

from tones.acoustic import gain, loudness
from tones.dsp import peak, write_wav

from .analyze import read

LOUDNESS = -24      # dB(A), loudest 125 ms
PAGE = """<!DOCTYPE html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Listening test</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font: 18px/1.5 system-ui, sans-serif; margin: 2rem; }}
button {{ font: inherit; display: block; margin: .6rem 0; padding: .5rem 1rem; min-width: 16rem; text-align: left; }}
</style>
{buttons}
<script>
const audio = new Audio();
document.querySelectorAll("button").forEach(button => button.addEventListener("click", () => {{
  audio.src = "data:audio/wav;base64," + button.dataset.wav;
  audio.play();
}}));
</script>
"""


def button(argument, folder):
    name, _, path = argument.rpartition("=")
    x = read(path)
    x = x * gain(LOUDNESS - loudness(x))
    if peak(x) > 1:
        print(f"{path}: peaks clipped, lower LOUDNESS in tools/compare.py")
    write_wav(folder / "x.wav", x)
    data = base64.b64encode((folder / "x.wav").read_bytes()).decode()
    return f'<button data-wav="{data}">{escape(name or Path(path).stem)}</button>'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", type=Path)
    parser.add_argument("sounds", nargs="+", metavar="[LABEL=]FILE")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        buttons = "\n".join(button(sound, Path(folder)) for sound in args.sounds)
    args.page.write_text(PAGE.format(buttons=buttons), encoding="utf-8")


if __name__ == "__main__":
    main()
