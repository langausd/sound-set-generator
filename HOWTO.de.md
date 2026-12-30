# Ein eigenes Klangset bauen, von der Idee bis zur fertigen Datei

*[English version](HOWTO.md)*

Diese Anleitung geht den ganzen Weg einmal durch, am Beispiel einer Kalimba (Daumenklavier). Alle Zahlen und Ausgaben
darin sind echt. Die kurze Fassung für alle, die nur die Schnittstelle brauchen, steht in
[CONTRIBUTING.md](CONTRIBUTING.md) (englisch).

1. [Die Idee: Wie soll es klingen?](#1-die-idee-wie-soll-es-klingen)
2. [Sammeln: Aufnahmen und Daten](#2-sammeln-aufnahmen-und-daten)
3. [Analysieren: Was macht den Klang aus?](#3-analysieren-was-macht-den-klang-aus)
4. [Ein einzelner Ton in Python](#4-ein-einzelner-ton-in-python)
5. [Vom Ton zum Set](#5-vom-ton-zum-set)
6. [Lautstärke](#6-lautstärke)
7. [Hörproben](#7-hörproben)
8. [Anpassen: Vom Eindruck zum Parameter](#8-anpassen-vom-eindruck-zum-parameter)
9. [Der lange Denk-Ton](#9-der-lange-denk-ton)
10. [Fertigstellen](#10-fertigstellen)

Der Weg ist keine gerade Linie. Die Schritte 4 bis 8 läuft man mehrmals. Bei den Sets hier hat
manchmal eine Runde gereicht, manchmal waren es zehn.

**Was du brauchst:** Python 3 mit numpy, etwas Geduld und ein Paar Ohren. Grundkenntnisse in Python genügen. Hilfreich sind
[ffmpeg](https://ffmpeg.org/) zum Umwandeln und [Audacity](https://www.audacityteam.org/) zum Ansehen und Schneiden von
Aufnahmen. Lege dir **neben** dem Repository einen Ordner für alles an, was nicht hineingehört:

```sh
pip install -r requirements.txt
mkdir ../sound-lab
```

## 1. Die Idee: Wie soll es klingen?

Schreib es auf, bevor du etwas programmierst. Ein paar Sätze genügen, aber sie sparen später ganze Runden:

- **Drei Wörter für den Charakter.** Bei der Kalimba: warm, nah, handgemacht.
- **Wer oder was macht den Klang?** Ein Instrument, ein Tier, eine Maschine, ein Ort? Was kann das Vorbild und was nicht?
  Eine Panflöte springt von Rohr zu Rohr. Als sie bei uns gleitend Nein sagte, klang das sofort falsch.
- **In welcher Lage?** Kleine Lautsprecher geben unter etwa 300 Hz kaum etwas wieder. Tiefe Vorbilder brauchen Obertöne,
  die auch dort ankommen, oder sie rücken eine Oktave nach oben.
- **Was sagt jeder Ton in dieser Welt?** Das ist die wichtigste Frage. Die Töne sollen ohne Erklärung verständlich sein:

| Ton | Botschaft | bewährte Form | hörbare Länge |
|---|---|---|---|
| `wake` | Ich höre zu | steigt | 0,3 bis 0,5 s |
| `end` | Das Gespräch ist zu Ende | fällt, leiser als `wake` | 0,3 bis 0,5 s |
| `ack` | Erledigt | Häkchen: kurz runter, dann hoch, letzter Ton gehalten | 0,3 bis 0,5 s |
| `nack` | Abgelehnt, fehlgeschlagen | „mm-mm“: zwei kurze fallende Folgen, die zweite tiefer | 0,4 bis 0,6 s |
| `announce` | Achtung, gleich kommt etwas | zwei Anläufe oder ein ruhiger Klang | um 1 s |
| `thinking` | Ich habe verstanden | kleine Bewegung ohne Ziel, sehr leise | 0,5 bis 0,6 s |
| `thinking_long` | Ich denke noch | siehe [Schritt 9](#9-der-lange-denk-ton) | 60 s |

Mit „hörbar“ ist hier gemeint: bis der Ton 15 dB leiser ist als an seiner lautesten Stelle. Die Datei darf länger sein.

Die Formen sind Vorschläge. Wenn deine Welt eine eigene Sprache hat, gilt die: Katzen sagen mit einem kurzen, tiefen
„Brrr“ Ja, ein Häkchen klänge bei ihnen nach „Ich will was von dir“.

**Beispiel Kalimba:** Zungen aus Metall auf einer Kokosschale, mit den Daumen gezupft. Fünf Töne einer pentatonischen
Leiter, denn darin passt alles zusammen. Eine Oktave höher als das Vorbild, damit kleine Lautsprecher mitkommen. Beim
Nein stoppt der Daumen die Zunge sofort wieder, beim Hinweis zupfen beide Daumen zugleich.

## 2. Sammeln: Aufnahmen und Daten

### Aufnahmen

Gemessen wird an echten Aufnahmen, **hinein kommt davon nichts**. In den Sets stecken nur Zahlen: Tonhöhen, Pegel, Zeiten.
Drei Regeln halten das sauber:

1. **Aufnahmen bleiben außerhalb des Repositorys**, also in `../sound-lab`. Auch nicht „nur kurz“ einchecken, die
   Git-Historie vergisst nichts.
2. **Den Charakter übernehmen, nicht das Werk.** Wie eine Kalimbazunge schwingt, gehört niemandem. Eine Erkennungsmelodie
   oder der Startton eines Geräts gehört jemandem. Nimm eigene Melodien und Tonhöhen, auch wenn der Klang einem Vorbild
   folgt.
3. **Quellen notieren**, am besten gleich mit Link und Lizenz. Später gehören sie ins README.

Gute Fundorte:

| Quelle | wofür |
|---|---|
| [University of Iowa, Musical Instrument Samples](https://theremin.music.uiowa.edu/MIS.html) | Orchesterinstrumente, einzelne Töne, trocken aufgenommen |
| [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Sounds) | seltene Instrumente, Natur, Geräusche, Lizenz steht bei jeder Datei |
| [Freesound](https://freesound.org/) | fast alles, Lizenz je Datei beachten |
| [ESC-50](https://github.com/karolpiczak/ESC-50), [FSD50K](https://zenodo.org/records/4060432) | viele Beispiele derselben Art: Katzen, Tropfen, Türen, Regen |
| [radio aporee](https://aporee.org/maps/) | Orte und Atmosphären |

Worauf es ankommt:

- **Einzelne Töne statt Musik.** In einem Stück überlagert sich alles, daraus lässt sich wenig messen.
- **Trocken und nah aufgenommen.** Hall verfälscht jede Abklingzeit.
- **Mehrere Beispiele**, mindestens drei bis fünf. Sonst baust du eine Eigenart dieser einen Aufnahme nach.
- **WAV oder FLAC**, wenn es geht. MP3 lässt leise und hohe Anteile weg.

Alles, was keine WAV-Datei mit ganzen Zahlen ist, einmal umwandeln:

```sh
ffmpeg -i ../sound-lab/aufnahme.mp3 ../sound-lab/aufnahme.wav
```

### Daten statt Aufnahmen

Oft ist längst bekannt, wie ein Klang entsteht. Für vieles reicht eine Tabelle:

| Klangquelle | was schwingt |
|---|---|
| Saite, offenes Rohr, Blechbläser, Stimme | ganzzahlige Vielfache: 1 : 2 : 3 : 4 … Die Lautstärken der Vielfachen machen das Instrument |
| gedacktes Rohr (Panflöte) | vor allem die ungeraden: 1 : 3 : 5 : 7 |
| freier Stab (Glockenspiel, Klangstäbe) | 1 : 2,76 : 5,40 : 8,93, bei echten Stäben durch die Bohrungen und die Dicke verschoben |
| einseitig eingespannte Zunge (Kalimba, Spieluhr) | 1 : 6,27 : 17,55 |
| Klangschale, Glocke | krumme Verhältnisse, dazu Schwebungen, weil nichts ganz rund ist |
| Luftblase im Wasser (Tropfen) | ein einzelner Ton, Tonhöhe = 3,26 / Radius in Metern ([Minnaert](https://en.wikipedia.org/wiki/Minnaert_resonance)), steigt beim Auftauchen |

Zum Weiterlesen: [Euphonics](https://euphonics.org/) erklärt die Physik der Instrumente, die Reihe
[Synth Secrets](https://www.soundonsound.com/series/synth-secrets-sound-sound) baut viele davon am Synthesizer nach. Auch
Fachleute anderer Gebiete helfen: Was Katzen sagen, haben wir aus der [Phonetik](https://vr.humlab.lu.se/projects/meowsic/).

**Beispiel Kalimba:** Auf Wikimedia Commons liegen
[einzelne Töne einer Kalimba aus Kokosschale](https://commons.wikimedia.org/wiki/File:Kalimba_de_coco_(notas_sueltas)_03.wav)
(Luis Alvaz, CC BY-SA 4.0). Gespeichert als `../sound-lab/kalimba.wav`.

## 3. Analysieren: Was macht den Klang aus?

Höre die Aufnahme zuerst mehrmals an und sieh dir in Audacity das Spektrogramm an. Dann messen. Das Werkzeug listet
auf, wo in der Datei Töne beginnen:

```console
$ python3 -m tools.analyze ../sound-lab/kalimba.wav
17.42 s
   start    dB(A)   15 dB quieter after
  0.57 s   -61.0   0.13 s
  2.31 s   -35.0   0.29 s
  4.42 s   -36.7   0.41 s
  ...
```

Einen davon genauer ansehen:

```console
$ python3 -m tools.analyze ../sound-lab/kalimba.wav --start 2.31 --seconds 0.6
      Hz   ratio     dB   time constant
   256.0    1.00    0.0   0.298 s
   288.2    1.13  -23.6   0.306 s
   328.1    1.28  -10.9   0.304 s
   439.5    1.72  -24.2   0.085 s
   511.8    2.00   -9.6   0.177 s
   584.1    2.28  -25.7   0.168 s
  1642.6    6.42   -4.2   0.045 s
  4473.1   17.47  -20.4   0.012 s

    time    dB(A)   strongest   centroid
 0.000 s   -40.2     1617 Hz    1932 Hz
 0.037 s   -39.2     1641 Hz    1020 Hz
 0.075 s   -42.1      252 Hz     593 Hz
 0.112 s   -43.8      258 Hz     383 Hz
  ...
```

**Die obere Tabelle** zeigt die Teiltöne, also die einzelnen Schwingungen, aus denen der Klang besteht:

- `ratio` ist das Verhältnis zum stärksten Teilton. Ganze Zahlen sprechen für Saite oder Rohr, krumme für Metall, Holz
  oder Glas. Ein anderer Bezugston geht mit `--base 256`.
- `dB` ist der Pegel zu Beginn. Was mehr als 30 dB leiser ist, darf man meist weglassen.
- `time constant` ist die Zeitkonstante: Nach dieser Zeit ist der Teilton 8,7 dB leiser, nach der siebenfachen ist er weg.
  Was unter 10 ms bleibt, lässt das Werkzeug aus, das ist das Geräusch des Anschlags.

**Die untere Tabelle** zeigt den Verlauf. `strongest` ist die stärkste Frequenz, hier sieht man Gleiten. `centroid` ist
der Schwerpunkt des Klangs, je höher, desto heller. `dB(A)` zeigt, ob ein Ton hart einsetzt oder anschwillt.

**Beispiel Kalimba:** Der zweite und der dritte Teilton liegen beim 6,4- und beim 17,5-Fachen, fast genau dort, wo die Physik
sie für eine eingespannte Zunge vorhersagt. Mit Zeitkonstanten von 45 und 12 ms sind sie
schnell wieder weg und machen das helle „Pling“ am Anfang.
Die Töne beim 1,13- und 1,28-Fachen passen zu keiner Zunge allein: Es sind die Nachbarzungen, die mitschwingen.

Jetzt die übrigen Anschläge messen und vergleichen. Bei 16 Tönen aus zwei Aufnahmen kam heraus:

| | Mitte | Spanne |
|---|---|---|
| Zeitkonstante des Grundtons | 0,33 s | 0,10 bis 0,34 s |
| zweiter Teilton, Verhältnis | 6,37 | 6,26 bis 6,42 |
| zweiter Teilton, Pegel | −10 dB | −35 bis −4 dB |
| zweiter Teilton, Zeitkonstante | 42 ms | 11 bis 46 ms |

Das Verhältnis ist fest, das ist der Fingerabdruck des Materials. Der Pegel schwankt stark, denn er hängt vom Anschlag ab.
**Feste Werte übernehmen, schwankende nach Gehör wählen.**

Was das Werkzeug nicht kann: Teiltöne trennen, die näher als etwa 30 Hz beieinanderliegen, und Rauschen beschreiben. Für
Atem, Wind und Reibung hilft das Spektrogramm in Audacity: Welcher Bereich rauscht, wie laut, wie lange? Wie weit man damit
kommt, zeigt [Schritt 8](#beispiel-der-daumen-auf-der-kalimba).

## 4. Ein einzelner Ton in Python

Bau zuerst nur **einen** Ton und hör ihn an. Das hier ist schon eine Kalimbazunge:

```python
import numpy as np

from tones.dsp import RATE, write_wav

t = np.arange(RATE) / RATE                                              # eine Sekunde, 48000 Zeitpunkte
x = np.sin(2 * np.pi * 261.6 * t) * np.exp(-t / 0.30)                   # der Grundton klingt lange nach
x += 0.4 * np.sin(2 * np.pi * 261.6 * 6.3 * t) * np.exp(-t / 0.04)      # der helle Anfang ist schnell weg
write_wav("../sound-lab/tine.wav", 0.3 * x)
```

Das Muster ist immer dasselbe: `Pegel * Schwingung * Verlauf`, für jeden Teilton einmal, und alles addieren. Aus der
gemessenen Tabelle wird so eine Liste im Code. Der Pegel in dB wird mit `gain(-8)` zum Faktor 0,4.

Damit kommt man bei allem weit, was angeschlagen oder gezupft wird. Für andere Klänge gibt es Bausteine, und zu jedem ein
Set zum Abschauen:

| Klang | wie es geht | Beispiel |
|---|---|---|
| Metall, Holz, Glas | Teiltöne mit krummen Verhältnissen, jeder klingt für sich ab | `glockenspiel.py`, `knock` in `zen.py` |
| Bläser | ganzzahlige Teiltöne, deren Pegel einer festen Kurve über der Frequenz folgt, laut heller als leise, etwas Atemgeräusch | `trombone.py`, `panflute.py` |
| Stimmen und Tiere | wie Bläser, dazu eine gleitende Tonhöhe und Rauheit | `cat.py`, `whale.py` |
| Wasser | ein Sinus, der anschwillt, während die Tonhöhe steigt | `plop` in `zen.py` |
| Synthesizer | verstimmte Sägezähne und ein Filter, das sich öffnet | `synth.py` |
| technisch, metallisch | FM-Synthese, Ringmodulation, Bitcrush | `chirp.py`, `digital.py`, `tones/dsp.py` |
| Rauschen: Atem, Klick, Wischen | `bandpass(rng.standard_normal(n), 500, 900)` mit kurzem Verlauf | in fast allen |

Drei Dinge, die jeder einmal falsch macht:

- **Gleitende Tonhöhe:** nicht `np.sin(2 * np.pi * freq * t)` mit veränderlichem `freq`, das springt. Die Phase aufsummieren:
  `np.sin(2 * np.pi * np.cumsum(freq) / RATE)`.
- **Knacken:** Jeder Ton braucht einen kurzen Anstieg (0,5 ms genügen) und am Ende ein Ausblenden mit `fade`.
- **Zufall:** immer `np.random.default_rng(seed)` mit fester Zahl. Sonst klingt jede Datei anders, und der Test schlägt an.

**Jetzt den eigenen Ton mit demselben Werkzeug messen** und neben die Aufnahme halten. Bei der Kalimba stimmten Verhältnisse
und Zeiten sofort, aber der Anfang war zu dunkel. Im ersten Entwurf lag der zweite Teilton bei −11 dB, der Klangschwerpunkt
beim Anschlag damit bei 600 Hz. Bei einem kräftig gezupften echten Ton sind es 1900 Hz. Mit −8 dB, gut innerhalb der
gemessenen Spanne, wurde er heller.

## 5. Vom Ton zum Set

Es gibt zwei Wege:

- **`standard_set`**, wenn dein Klang kurze, schnelle Tonfolgen spielt wie die Bordcomputer-Sets. Du schreibst eine Funktion,
  die Melodien kommen aus `tones/events.py`. Das sind rund 20 Zeilen, Beispiel in [CONTRIBUTING.md](CONTRIBUTING.md).
- **`instrument_set`**, wenn dein Klang eigene Melodien braucht. Du schreibst je Ton eine Funktion. So geht es hier.

Das ist das ganze Set, gespeichert als `tones/sets/kalimba.py`. Der Dateiname ist der Name des Sets, die erste Zeile seine
Beschreibung:

```python
"""Thumb piano with a coconut shell, warm and close."""

import numpy as np

from ..acoustic import arrange, bandpass, fade, gain, hz, instrument_set, recurring_theme, unit
from ..dsp import RATE

# As measured: (ratio to the note, dB, time constant in seconds)
TINE = [(1, 0, 0.30), (2, -20, 0.15), (6.3, -8, 0.04), (17.5, -20, 0.012)]
NEIGHBOURS = (1.13, 1.28)       # the next tines ring along, 23 dB quieter


def tine(note, seconds, damping, rng):
    """One plucked tine. `damping` is the time constant of the thumb that comes back to it."""
    t = np.arange(int(RATE * seconds)) / RATE
    x = gain(-14) * unit(bandpass(rng.standard_normal(len(t)), 500, 900)) * np.exp(-t / 0.008)     # the shell
    for ratio, db, ring in TINE:
        freq = hz(note) * ratio
        if freq < 18000:
            x += gain(db) * np.sin(2 * np.pi * freq * t + rng.uniform(0, 6.28)) * np.exp(-t / ring - t / damping)
    for ratio in NEIGHBOURS:
        x += gain(-23) * np.sin(2 * np.pi * hz(note) * ratio * t) * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.01))
    return x * np.minimum(1, t / 0.0005)


def play(notes, seconds, seed):
    """notes = [(start in seconds, note, level, damping in seconds)]"""
    rng = np.random.default_rng(seed)
    parts = [(start, level, tine(note, seconds - start, damping, rng)) for start, note, level, damping in notes]
    return fade(arrange(parts, seconds), 0.08)


def wake():
    return play([(0, "A4", 0.7, 0.2), (0.06, "C5", 0.8, 0.2), (0.12, "E5", 0.9, 0.2), (0.18, "A5", 1, 0.2)], 0.65, 1)


def end():
    return play([(0, "A5", 0.8, 0.15), (0.07, "E5", 0.9, 0.15), (0.14, "A4", 1, 0.2)], 0.60, 2)


def ack():      # a check mark: briefly down, then up
    return play([(0, "E5", 0.8, 0.1), (0.06, "D5", 0.8, 0.1), (0.15, "G5", 1, 0.2)], 0.60, 3)


def nack():     # "uh-uh": two short falling pairs, the second one lower
    return play([(0, "D5", 0.9, 0.05), (0.07, "C5", 1, 0.06), (0.26, "A4", 0.9, 0.05), (0.33, "G4", 1.1, 0.12)], 0.70, 4)


def announce():     # both thumbs at once, twice
    return play([(0, "A4", 1, 0.6), (0.006, "E5", 0.8, 0.6), (0.32, "C5", 1, 0.9), (0.326, "G5", 0.8, 0.9)], 1.50, 5)


def thinking():
    notes = ["A4", "E5", "C5", "G5", "D5", "A5"]
    return play([(0.075 * i, note, 0.8, 0.1) for i, note in enumerate(notes)], 0.75, 6)


THEMES = [["A4", "E5", "D5", "G5"], ["A4", "E5", "G5", "D5"], ["C5", "G5", "E5", "A5"]]


def thinking_long(seconds=60.0):
    def entry(variation, i):
        notes = zip((0, 0.16, 0.32, 0.56), THEMES[variation], (0.8, 0.9, 0.8, 1), (0.25, 0.25, 0.25, 0.4))
        return play(list(notes), 1.6, 100 + i)

    return recurring_theme(seconds, entry, [0, 0, 1, 0, 2])


SOUNDS = instrument_set(thinking_long, wake=wake, end=end, ack=ack, nack=nack, announce=announce, thinking=thinking)
```

So ist es aufgebaut:

- `TINE` ist die gemessene Tabelle, mit runden Werten.
- `tine` baut einen Ton. Neu gegenüber Schritt 4 sind das kurze Klopfen der Schale, die Nachbarzungen und der Daumen, der die
  Zunge stoppt (`damping`).
- `play` setzt Töne zu einer Folge zusammen: Beginn, Note, Pegel, Dämpfung.
- Je Ton gibt es eine Funktion mit seinen Noten. Hier steckt die eigentliche Komposition.
- `instrument_set` bringt alles auf die richtige Lautstärke und macht daraus das Set.

Diese Kalimba ist vollständig, aber noch etwas zu sauber: Den Daumen hört man nicht. Er kommt in
[Schritt 8](#beispiel-der-daumen-auf-der-kalimba) dazu.

Beim Komponieren hilft:

- **Wenige Noten.** Drei bis vier reichen für `wake`. Der Ton kommt jeden Tag dutzende Male.
- **Abstände von 50 bis 70 ms** wirken wie eine Geste, ab etwa 120 ms zählt man einzelne Töne mit.
- **Die letzte Note trägt die Botschaft.** Lass sie am längsten klingen.
- **Jeder Ton beginnt anders.** Man erkennt ihn an den ersten 100 ms. Unser Garten begann bei `wake` und `ack` mit dem
  gleichen Tropfen und war deshalb leicht zu verwechseln.

Erzeugen und anhören, ohne im Repository etwas zu ändern:

```sh
python3 generate.py kalimba -o ../sound-lab/out
```

## 6. Lautstärke

`instrument_set` stellt jeden Ton auf den gleichen Pegel wie in den anderen Sets ein, gemessen in dB(A) an den lautesten
125 ms. Diese Maßeinheit bewertet Frequenzen ungefähr so, wie das Ohr leise Töne hört. Die Zielwerte stehen in `LOUDNESS` in
`tones/acoustic.py`. Du musst dich also zunächst um nichts kümmern.

Das Ohr ist aber nicht ganz so einfach. **Tiefe, dauernde und plötzliche Klänge wirken lauter**, als dB(A) sagt. Dafür gibt
es `softer`, den Abzug in dB je Ton:

```python
SOUNDS = instrument_set(thinking_long, softer=dict(wake=2.5, end=2.5), wake=wake, ...)
```

Das Schnurren der Katze brauchte 4 bis 6 dB, die Wassertropfen 2,5 dB.

## 7. Hörproben

Messen bringt dich in die Nähe, entscheiden muss das Ohr. Dieses Werkzeug schreibt eine Seite mit einem Knopf je Datei, alle
gleich laut. Der Unterschied in der Lautstärke ist sonst das Einzige, was man hört: Lauter klingt immer erst einmal besser.

```sh
ffmpeg -ss 2.31 -t 0.6 -i ../sound-lab/kalimba.wav ../sound-lab/original.wav       # einen Ton herausschneiden
python3 -m tools.compare ../sound-lab/test.html ../sound-lab/original.wav \
    "A, wie gemessen=../sound-lab/a.wav" "B, heller=../sound-lab/b.wav"
```

Die Seite enthält alle Klänge, sie bleibt also privat, sobald eine fremde Aufnahme dabei ist.

Was sich bewährt hat:

- **Zwei oder drei Kandidaten, mehr nicht.** Bei langen Reihen gibt das Gedächtnis für Klänge auf.
- **Kandidaten, die sich in einer Sache unterscheiden.** Sonst weiß man hinterher nicht, woran es lag.
- **Einzeln anklicken**, beliebig oft, direkt neben dem Vorbild. Keine zusammengeschnittenen Reihen.
- **Mischen ist erlaubt.** „Der Aufbau von B, aber die Tiefe von C“ war mehrmals die beste Antwort.
- **Auf dem echten Gerät hören.** Der kleine Lautsprecher eines Satelliten klingt anders als ein Kopfhörer. Für ESP32-Geräte
  die Dateien aus `16k/` nehmen.
- **Alle sieben Töne hintereinander**, ohne auf den Bildschirm zu sehen. Weißt du bei jedem, was er sagen will?
- **Am nächsten Tag noch einmal**, und dann eine Woche im Alltag. Was beim ersten Hören begeistert, nervt manchmal beim
  dreißigsten Mal.
- **Andere fragen**, ohne ihnen vorher zu sagen, was sie hören sollen.

### Zweite Meinung vom Rechner

Eine Klangerkennung wie [YAMNet](https://www.tensorflow.org/hub/tutorials/yamnet) kennt 521 Arten von Geräuschen und sagt, wofür
sie deinen Ton hält. Das ist bei Instrumenten und Natur nützlich, wenn man selbst schon zu lange zugehört hat. Miss auch die
echte Aufnahme damit, sonst fehlt der Maßstab: Echte Holzblöcke erkennt sie gar nicht, und unseren Tropfen, der wie ein Schuss
klang, hielt sie begeistert für „Plop“. Sie ergänzt das Ohr, sie ersetzt es nicht.

## 8. Anpassen: Vom Eindruck zum Parameter

Die Kunst ist, einen Eindruck in eine Zahl zu übersetzen. Diese Beispiele stammen alle aus der Arbeit an den Sets hier:

| Eindruck | Ursache | was geholfen hat |
|---|---|---|
| „klingt flach“ | nur Grundtöne, keine Bewegung | Obertöne, leicht verstimmte zweite Stimme, zweite Schicht in Gegenrichtung |
| „piepsig“, „wie ein Pfeifen“ | endet auf einem einzelnen hohen, reinen Ton | tiefer enden, dem letzten Ton Teiltöne geben, abrupter aufhören |
| „klatscht“ (Bambus) | 40 ms Rauschen im Anschlag | Rauschen auf 6 ms gekürzt |
| „klingt nach Xylophon“ (Bambus) | Hauptton klingt mit 50 ms Zeitkonstante nach | 27 ms |
| „wie ein Schuss“ (Tropfen) | ist gleich am Anfang am lautesten | 40 bis 60 ms anschwellen lassen |
| „metallisch“ (Tropfen) | ein nachklingender Ton, selbst bei −30 dB | ganz weglassen |
| „rauscht zu sehr“ (Katze) | Atemgeräusch zu laut und Obertöne zu hell | Hauch von −20 auf −36 dB, Klang 4,5 dB je Oktave dunkler |
| „trommelt“ (Schnurren) | Impulse schwanken und klingen zu lange nach | gleichmäßige Impulse von 4 ms |
| „übertriebenes Vibrato“ | Echo liegt auf dem noch klingenden Ton | Echo erst nach dem Ende des Tons |
| „zu lang“ | klingt nach dem letzten Ton zu lange aus | hörbare Länge messen und an die Tabelle in Schritt 1 angleichen |
| „kurz und aussagelos“ (`ack`) | nur ein Schritt nach oben | Häkchen, letzter Ton gehalten |
| „zu harmonisch“ (`nack`) | lange gehaltene Töne | zwei schnelle Folgen, die zweite tiefer und ruhiger |
| „klingt wie der Startton“ | gleicher Anfang | mit einem anderen Klang beginnen |

Zum Vorgehen:

- **Immer nur eine Sache ändern** und die alte Fassung behalten.
- **Erst grob, dann fein.** Den Wert zuerst verdoppeln und halbieren. Wenn die Richtung klar ist, in kleinen Schritten weiter.
- **Vorher und nachher messen.** Manchmal hat eine Änderung gar nicht das bewirkt, was man glaubt.
- **Mitschreiben**, auch das Verworfene mit Grund. Sonst probierst du es in zwei Wochen noch einmal.
- **Aufhören können.** Wenn zwei Kandidaten sich nur noch im direkten Vergleich unterscheiden, nimm einen.

### Beispiel: Der Daumen auf der Kalimba

Bei der Kalimba aus Schritt 5 stimmen die Töne, und trotzdem fehlte noch etwas. Vier Runden hat es gebraucht:

| Eindruck | in den Aufnahmen gemessen | im Code |
|---|---|---|
| „Der Finger fehlt, ein kurzes Schleifen unmittelbar vor dem Anschlag“ | Rauschen von 600 Hz bis 10 kHz, das etwa 35 ms vor dem Ton beginnt und anschwillt, bis die Zunge losschnellt | `LEAD`, `SCRAPE` |
| „Zu gleichmäßig, eher wie zwei unebene Oberflächen“ | Rucke von wenigen Millisekunden, jeder mit eigener Stärke und Farbe, und die Obertöne der Zunge scheppern mit | `jerk`, `JERKS`, `RATTLE` |
| „Da ist ein Geräuschteppich, der in den Ton hineinreicht, mal kurz, mal lang“ | Der Daumen rutscht noch 30 bis 110 ms weiter, und die Schale rauscht rund 200 ms nach. Unser Geräusch war nach 40 ms weg | `SLIDE`, `UNEVEN`, `murmur` |
| „Jeder Anschlag klingt ein bisschen anders“ | Obertöne und Schale ändern sich von Anschlag zu Anschlag um einige dB, weil die Hand sie nie gleich hält. Unsere Obertöne waren immer gleich | `SHELL`, `GRIP` |

Diese Zeilen kommen unter `NEIGHBOURS`, und das neue `tine` ersetzt das alte:

```python
LEAD = 0.045                # the thumb touches the tine this long before it sounds
SCRAPE = -26                # dB against the note, right before the tine lets go
SLIDE = (0.02, 0.12)        # seconds the thumb slides on afterwards, different every time
JERKS = (0.002, 0.010)      # seconds from one jerk to the next, because skin and metal catch and slip
UNEVEN = (1, 5)             # dB, how much the jerks differ before and after the tine lets go
RATTLE = [(6.6, -6), (18.3, -6), (35.5, -6)]    # overtones of the tine under the thumb: ratio, dB
SHELL = 750                 # Hz, resonance of the shell
GRIP = 2                    # dB, how much the hand changes the sound from note to note


def ring(x, freq, seconds):
    """Something with the resonance `freq` is set in motion by x."""
    t = np.arange(len(x)) / RATE
    return unit(np.convolve(x, np.sin(2 * np.pi * freq * t) * np.exp(-t / seconds))[:len(x)])


def jerk(freq, shell, seconds, rng):
    """Two rough surfaces slip a little: a short scratch that makes shell and tine rattle, never twice the same."""
    t = np.arange(int(RATE * seconds * 1.5)) / RATE
    x = rng.standard_normal(len(t)) * np.minimum(1, t / 0.0004) * np.exp(-t / seconds)
    scratch = unit(bandpass(x, 1300, 10000)) + ring(x, shell * rng.uniform(0.8, 1.3), 0.001)
    for ratio, db in RATTLE:
        if freq * ratio < 14000:
            scratch += gain(db + rng.normal(0, 5)) * ring(x, freq * ratio * rng.uniform(0.98, 1.04), 0.001)
    return unit(fade(scratch, seconds / 2))


def thumb(freq, shell, rng):
    """The thumb rubs over the tine, louder and louder until it lets go after LEAD seconds, and slides on."""
    stop = LEAD + rng.uniform(*SLIDE)
    parts, start = [], rng.uniform(0, 0.3 * LEAD)
    while start < stop:
        seconds = rng.uniform(*JERKS)
        parts.append((start, gain(rng.normal(0, UNEVEN[start > LEAD])), jerk(freq, shell, seconds, rng)))
        start += seconds
    t = np.arange(int(RATE * 0.5)) / RATE
    curve = np.interp(t, [0, LEAD, LEAD + 0.015, stop, stop + 0.03], [-28, 0, -13, -18, -60])
    x = gain(SCRAPE + curve) * arrange(parts, 0.5)

    t = t[:-int(RATE * LEAD)]       # the moment when the tine lets go: a snap, and the shell murmurs for a while
    snap = sum(unit(bandpass(rng.standard_normal(len(t)), f, f)) for f in (800, 2000, 7000)) * np.exp(-t / 0.003)
    murmur = unit(bandpass(rng.standard_normal(len(t)), 0.8 * shell, 1.8 * shell)) * np.exp(-t / rng.uniform(0.05, 0.12))
    x[-len(t):] += gain(-20) * snap + gain(-37) * murmur
    return x


def tine(note, seconds, damping, rng):
    """One plucked tine. `damping` is the time constant of the thumb that comes back to it."""
    t = np.arange(int(RATE * seconds)) / RATE
    shell = SHELL * 2 ** rng.normal(0, GRIP / 10)        # the hand never holds the shell twice in the same way
    x = unit(bandpass(rng.standard_normal(len(t)), 0.7 * shell, 1.25 * shell)) * np.exp(-t / 0.008)
    x *= gain(-14 + rng.normal(0, GRIP))
    for ratio, db, decay in TINE:
        freq = hz(note) * ratio
        if freq < 18000:
            level = gain(db + rng.normal(0, GRIP) * (ratio > 1))
            x += level * np.sin(2 * np.pi * freq * t + rng.uniform(0, 6.28)) * np.exp(-t / decay - t / damping)
    for ratio in NEIGHBOURS:
        level = gain(-23 + rng.normal(0, GRIP))
        x += level * np.sin(2 * np.pi * hz(note) * ratio * t) * np.exp(-t / 0.3) * (1 - np.exp(-t / 0.01))
    x = np.concatenate([np.zeros(int(RATE * LEAD)), x * np.minimum(1, t / 0.0005)])
    noise = thumb(hz(note), shell, rng)[:len(x)]
    x[:len(noise)] += noise
    return x
```

Alle Töne beginnen jetzt um `LEAD` Sekunden später. Damit am Ende nichts abgeschnitten wird, heißt die letzte Zeile von `play`
nun `return fade(arrange(parts, seconds + LEAD), 0.08)`.

Was wir dabei gelernt haben:

- **Nicht nur den Mittelwert messen.** Das Mittel aus vielen Anschlägen ist glatt, und genau so klang unser erstes Schleifen.
  Lebendig wird ein Klang durch die Unterschiede: von einem Moment zum nächsten und von einem Anschlag zum nächsten.
- **Drei Anschläge hintereinander hören.** Einem einzelnen merkt man nicht an, ob er immer gleich klingt. Das ist der eine Fall,
  in dem eine kurze Reihe besser ist als einzelne Klänge.
- **Alle drei aus derselben Aufnahme nehmen.** Bei uns stammte einer aus einer anderen, und zwischen zwei Aufnahmen ist der
  Unterschied größer als zwischen zwei Anschlägen. Mit doppeltem `GRIP` klang es wie zwei verschiedene Kalimbas.
- **Weglassen, was zur Aufnahme gehört.** Ein Teil des Teppichs ist das Rauschen des Mikrofons.

## 9. Der lange Denk-Ton

Er überbrückt lange Wartezeiten und ist der schwierigste Ton im Set. Vier unserer Sets brauchten hier drei Runden. Die
Antwort bricht ihn ab, er muss also an jeder Stelle enden dürfen. Diese Regeln haben sich ergeben:

- **Ein kurzes Thema, das wiederkehrt**, etwa alle 3 Sekunden und in leichten Varianten. Endlose Zufallsfolgen nerven.
- **Einmal deutlich, dann sofort 10 dB leiser** und langsam weiter abnehmend.
- **Mehr Stille als Klang.** 40 % der Zeit sind angenehm, 80 % sind aufdringlich.
- **Der gleiche Klang wie im übrigen Set.**

`recurring_theme` erledigt die ersten beiden Punkte. Du lieferst nur das Thema und die Reihenfolge der Varianten, wie im
Beispiel oben. Statt eines Themas geht auch etwas Gleichmäßiges, das atmet, siehe `synth.py` und `cat.py`.

Eine Falle: **Der Anfang muss bei jeder Länge gleich klingen.** Wenn die Zahl der Zufallswerte von `seconds` abhängt, klingt
die Datei mit 60 Sekunden anders als die Hörprobe mit 20. Im Beispiel bekommt deshalb jede Wiederholung ihre eigene
Zufallszahl (`100 + i`).

## 10. Fertigstellen

1. Die beiden Tabellen der Sets ergänzen, in `README.md` und `README.de.md`:
   `| **kalimba** | Daumenklavier auf einer Kokosschale, warm und nah |`
2. `python3 generate.py kalimba` schreibt die Dateien nach `sounds/` und erneuert die Hörseiten.
3. `python3 -m unittest` prüft, ob alles zusammenpasst.
4. **Die fertigen Dateien noch einmal anhören**, vor allem den langen Denk-Ton in voller Länge. Sie müssen genau so klingen wie
   die Hörproben, für die du dich entschieden hast.
5. Quellen nennen, an denen du gemessen hast.
6. Nachsehen, dass keine Aufnahme mitkommt: `git status` darf nur dein Set, seine Töne, die READMEs und die Hörseiten zeigen.

Und wenn das Set gut geworden ist: Ein Pull Request ist willkommen.
