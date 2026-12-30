# sound-set-generator

*[Deutsche Fassung](README.de.md)*

Matching sets of wake, end, confirmation, error, thinking and announcement sounds for voice assistants and smart homes,
from the computer of a science fiction spaceship to a whole orchestra, a singing whale or a purring cat. A set is like a
sound font or sound theme for your voice satellite.

Made for [Linux Voice Assistant](https://github.com/OHF-Voice/linux-voice-assistant) (LVA),
[ESPHome](https://esphome.io/) and [Home Assistant](https://www.home-assistant.io/) announcements. The files are plain
WAV, so they also work as sound prompts, notification sounds, UI sounds or earcons anywhere else.

Everything is synthesized from scratch with numpy. No samples, recordings or sound snippets from elsewhere were used.
(The generator does not make SoundFont files, `.sf2`. Those hold instruments for MIDI.)

**[Listen to all sounds](https://langausd.github.io/sound-set-generator/)** in your browser, or clone the repository and open `index.html`.

## The sets

| Set | Character |
|---|---|
| **glass** | short crystal notes, clear and unobtrusive |
| **duet** | soft melody with a metallic counter layer |
| **chirp** | FM synthesis, 1980s digital synthesizer |
| **digital** | ring modulation, rough and technical |
| **clean** | plain soft sine notes with a little echo |
| **tng1** | science fiction bridge console: held notes in wide leaps and a closing chord, the balanced one |
| **tng2** | like tng1 with more movement: swells strongly, fades strongly |
| **tng3** | like tng1 with every note at the same level, the clearest one |
| **tng4** | purer notes and a soft start, the melody stands out |
| **tng5** | denser rhythm, the chords interlock and end in a soft echo |
| **glockenspiel** | bright metal bars, clear and friendly |
| **trombone** | sliding notes and a plunger mute, with a wink |
| **whale** | distant whale song with underwater reverb |
| **synth** | warm, soft synthesizer chord |
| **panflute** | breathy pan flute, calm and close to nature |
| **orchestra** | a whole orchestra in small gestures, from the harp to the timpani |
| **cat** | trills, meows and purrs like a cat that likes you |
| **zen** | Japanese garden with water drops, bamboo and a singing bowl |

If you do not know where to start, take **glass**. Every set has the same sounds:

| File | Length | Sound |
|---|---|---|
| `*_wake.wav` | 0.3 s | rises: the satellite listens |
| `*_end.wav` | 0.2 to 0.3 s | falls, quieter: the conversation is over |
| `*_ack.wav` | 0.2 to 0.3 s | goes up briefly: done, accepted |
| `*_nack.wav` | 0.4 to 0.5 s | two low, falling blips: refused or failed |
| `*_announce.wav` | 0.4 to 0.5 s | two short rising chirps before an announcement |
| `*_thinking.wav` | 0.5 to 0.6 s | up, down, up again, very quiet: the command has arrived |
| `*_thinking_long.wav` | 60 s | the same purpose for long waits, meant to be cut off by the answer |

The lengths are those of the computer sets, *glass* to *tng5*. The others play their own melodies and take their time:
0.4 to 0.9 s for `wake` and 0.8 to 2.4 s for `announce`, the whale 1.5 s and 3.4 s, all including the reverb. If your
satellite already listens while the wake sound is playing, a short one is better.

- `sounds/<set>/`: 48 kHz, mono, 16 bit, moderate level for normal speakers
- `sounds/16k/`: 16 kHz and as loud as possible, for the tiny speakers of ESP32 devices (without `*_thinking_long`)

The long thinking sounds quickly become very quiet, so a long wait stays audible without getting on your nerves. The
computer sets fade into soft waves after one clear run. Glockenspiel, trombone, pan flute and garden repeat a short
theme every 3 seconds, in the orchestra another instrument takes it over each time. The whale calls from far away, the
synth breathes softly from the start, and the cat purrs itself to sleep.

## Use

### Linux Voice Assistant

Set these variables (or the matching options, `--wakeup-sound` and so on). With Docker, the paths must exist inside the
container:

```sh
WAKEUP_SOUND=/path/to/sounds/glass/glass_wake.wav
PIPELINE_ENDED_SOUND=/path/to/sounds/glass/glass_end.wav
ENABLE_THINKING_SOUND=1
PROCESSING_SOUND=/path/to/sounds/glass/glass_thinking_long.wav
```

In LVA 2.2.1, the end sound plays only when a conversation ends without a spoken answer. The thinking sound plays after
every command and is replaced by the answer. In daily use here: wake and end sound with LVA 2.1.1. The thinking sound runs
with a local patch, the standard option above is untested.

There is no option for `ack` and `nack`. They are meant for your own automations.

### Home Assistant announcements

Copy `glass_announce.wav` to `/media` and use it instead of the default chime:

```yaml
action: assist_satellite.announce
target:
  entity_id: assist_satellite.kitchen
data:
  message: The washing machine is done.
  preannounce_media_id: media-source://media_source/local/glass_announce.wav
```

### ESPHome

Put the 16 kHz files next to your YAML and add them to the `speaker` media player:

```yaml
media_player:
  - platform: speaker
    # ...
    files:
      - id: wake_sound
        file: sounds/glass_wake_16k.wav
      - id: end_sound
        file: sounds/glass_end_16k.wav
```

Play them where your configuration handles the wake word and the end of listening:

```yaml
- media_player.speaker.play_on_device_media_file:
    media_file: wake_sound
    announcement: true
```

## Generate and change

```sh
pip install -r requirements.txt
python3 generate.py                        # all sets, writes to sounds/
python3 generate.py glass -o out           # one set, other folder
python3 generate.py glass -o out --thinking-seconds 20
python3 -m unittest                        # do the files in sounds/ match the code?
```

Each set is one small file in `tones/sets/`, with its parameters at the top. Melodies are strings of note names from `z`
(low) to `g` (high), for example `"abacdce"`. The instruments use real notes such as `"C6"`.

It is easy to extend in both directions, see [CONTRIBUTING.md](CONTRIBUTING.md). The [HOWTO](HOWTO.md) walks the whole
way from the idea to the finished set:

- **A new set** is one file in `tones/sets/` with about 20 lines. All its sounds come from a single function.
- **A new kind of sound**, for example for a timer, is one line in `tones/events.py`. Every set gets it in its own voice.

## How it came about

It began with a small wish: my voice satellite should sound like the computer of the Enterprise in the series *Star Trek:
The Next Generation* (with Captain Picard). The original sounds were out of the question: they belong to someone else,
they are overlaid with background noise in the series, and they were a little too long. So new ones had to be made that
catch the character of the computer consoles, with melodies and pitches of their own.

That took a little longer. The first attempt in November 2026 was three rising beeps, clear but flat. Nine more versions
followed within the hour, one of them like a whistle, the next too much like a flute. Ring modulation, FM synthesis and
two layers running against each other brought the sounds closer step by step, and whatever was good in its own right
stayed as a set: *clean*, *digital*, *chirp* and *duet*. Two weeks later, *glass* joined them. At the end of December,
the *tng* series was finally close enough.

By then the job had grown. A satellite has to sound good on a good speaker and on a tiny one, and it has to say different
things without words: I am listening, done, refused, still thinking, attention please. So the scripts became a generator
that gives every set every kind of sound. And then came the question whether it could do something completely different.
That is why there is a whale in here, and a cat.

*Star Trek* and *Star Trek: The Next Generation* are trademarks of CBS Studios Inc. This is a private project without any
connection to the rights holders, and it contains no sounds from the series.

## What worked in the listening tests

The *glass* set was tuned by ear, one parameter at a time, by a single listener. So take it as a starting point:

- **Two layers in opposite directions** give the technical character. The higher counter layer works best at −6 dB. At
  −3 dB it takes over, at −8 dB it is lost.
- **No reverb.** Even a hint of it (−20 dB) was a distraction.
- **Short decay.** The best time constant was 20 to 30 ms per note, from 50 ms the notes blur.
- **A little saturation.** The idea came from the tiny speaker of an M5Stack Atom Echo, where the sounds seemed "more
  right" because it distorts. Some added overtones help on good speakers too, too many sound dirty.
- **24 ms per note** won against 20 to 40 ms.

The *tng* series followed in three rounds of side-by-side comparison with the consoles of the series:

- **Held notes with hard edges** instead of notes that ring.
- **Every voice sounds twice**, short and long, and the next one starts before it is over.
- **Wide leaps** instead of a scale, one to two octaves on average.
- **A closing chord at about 3 kHz.** At 4.7 kHz the whole sound seemed too high.
- **A swell of 6 dB** came closest (tng1). 12 dB is livelier (tng2), none at all is clearer (tng3).
- **A check mark for yes:** `ack` goes down briefly, then up, and holds the last note. A single step up was too short
  and said nothing, a held high chord at the end was too beepy.
- **Two short runs for no:** `nack` is like a hummed "uh-uh", the second run lower and calmer than the first. With held
  notes it sounded too harmonious, the quick runs of the other sounds were missing.

*Glockenspiel*, *trombone*, *whale* and *synth* were easy except for the long thinking sound, which took three rounds:

- **A short theme that returns in slight variations** every 3 seconds. An endless stream of random notes got on the
  nerves.
- **Clear once, then 10 dB quieter at once**, and slowly fading from there.
- **Mostly silence.** The average level matters, not the loudest moment. Sounds that filled 80 to 90 % of the time were
  too intrusive, about 40 % was fine.
- **The same voice as the other sounds.** A softer mallet just for the long sound no longer fitted the set.

*Panflute* and *orchestra* had to sound like something a musician could play:

- **Only what the real instrument can do.** A pan flute hops from pipe to pipe, so a gliding `nack` was not authentic.
  The trombone may glide.
- **An echo has to wait** until the note is over. When both sounded together they beat against each other, which was
  heard as an exaggerated vibrato.
- **Short endings.** `end` rang for too long in both sets. It is now 15 dB down after 0.4 to 0.6 s, as in most sets.
- **One quick run and a long low note** make the pan flute say no. Four separate notes were just a melody, and with two
  quick runs the last note was too short.
- **Let the theme wander.** With mostly plucked strings, the long thinking sound wasted the orchestra. Now strings,
  clarinet, harp, bassoon, flute, horn, glockenspiel and a solo violin take turns.

*Cat* and *zen* imitate nature. Here it was not enough to get the timbre right:

- **Speak cat.** A short, low "brrh" behind a closed mouth is how cats agree, and "brrrr-dib" is how they greet a
  friend. A rising `ack` like that of the other sets would mean "I want something".
- **A purr hums.** Its pulses are nearly the same every time, at least below 300 Hz. When they varied more or rang
  longer, the cat was drumming.
- **Deep and steady sounds seem louder** than dB(A) says. The purr had to be 4 to 6 dB quieter than the other thinking
  sounds.
- **A drop swells before it bursts**, and its pitch climbs meanwhile. When it was loudest right at the start, it sounded
  like a gunshot.
- **The ring tells the material.** The same knock on bamboo was clapping hands with 40 ms of noise, a xylophone when its
  tone rang with a time constant of 50 ms, and bamboo with 27 ms.
- **Begin differently.** `ack` in the garden first had the same two drops as `wake`, after a faint knock, and was easily
  mistaken for it. Now two falling knocks come first, then one drop.

The timbres of glockenspiel, trombone and most of the orchestra follow measurements of real instruments, taken from the
[Musical Instrument Samples](https://theremin.music.uiowa.edu/MIS.html) of the University of Iowa. The pan flute follows
two recordings of a siku, the pan flute of the Andes, on Wikimedia Commons
([1](https://commons.wikimedia.org/wiki/File:Registro_sonoro_del_Siku_-_Bajo_Malta_-_Ira_-_Sonido_individual_de_cada_ca%C3%B1a.wav),
[2](https://commons.wikimedia.org/wiki/File:Registro_sonoro_del_Siku_-_Sanja_-_Arca_-_Sonido_individual_de_cada_ca%C3%B1a.wav)),
and the whale calls follow one by
[NOAA Fisheries](https://www.fisheries.noaa.gov/national/science-data/sounds-ocean-mammals). Cats and water drops were
measured in the collections [ESC-50](https://github.com/karolpiczak/ESC-50) and
[FSD50K](https://zenodo.org/records/4060432), and what cats say comes from the project
[Meowsic](https://vr.humlab.lu.se/projects/meowsic/) of Lund University. The garden follows recordings of a
[water harp](https://commons.wikimedia.org/wiki/File:Suikinkutsu_recording.ogg), a
[bamboo tube](https://archive.org/details/aporee_20944_24300) and a
[singing bowl](https://archive.org/details/hand-forged-nepalese-jambati-singing-bowl-385-hz-g4-133-mm-0109130532).
Nothing from those recordings is part of the sounds.

## License

Code: [MIT](LICENSE). Sound files in `sounds/`: [CC0 1.0](sounds/LICENSE), use them for anything, no credit needed.
