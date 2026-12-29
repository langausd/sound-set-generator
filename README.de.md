# voice-satellite-sounds

*[English version](README.md)*

Start-, Ende-, Quittungs-, Denk- und Hinweistöne für Sprachsatelliten, im Stil eines Bordcomputers aus der Science-Fiction. Für
[Linux Voice Assistant](https://github.com/OHF-Voice/linux-voice-assistant) (LVA), [ESPHome](https://esphome.io/) und
Ansagen aus [Home Assistant](https://www.home-assistant.io/).

Alles ist mit numpy von Grund auf synthetisiert. Es stecken keine Samples oder Aufnahmen darin.

**[Alle Töne anhören](https://langausd.github.io/voice-satellite-sounds/)** im Browser, oder das Repository klonen und `index.html` öffnen.

## Die Klangsets

| Set | Klang |
|---|---|
| **glass** | kurze Kristalltöne, klar und unaufdringlich |
| **duet** | weiche Melodie mit metallischer Gegenstimme |
| **chirp** | FM-Synthese, digitaler Synthesizer der 80er |
| **digital** | Ringmodulation, rau und technisch |
| **clean** | schlichte weiche Sinustöne mit etwas Echo |
| **tng1** | Brückenkonsole aus der Science-Fiction: gehaltene Töne in weiten Sprüngen und ein Schlussakkord, das ausgewogene Set der Reihe |
| **tng2** | wie tng1 mit mehr Bewegung: schwillt kräftig an, klingt kräftig ab |
| **tng3** | wie tng1, aber jeder Ton gleich laut, das klarste Set der Reihe |
| **tng4** | reinere Töne und ein weicher Beginn, die Tonfolge kommt besser heraus |
| **tng5** | dichterer Rhythmus, die Akkorde greifen ineinander und enden in einem leisen Echo |

Wer nicht weiß, womit er anfangen soll, nimmt **glass**. Jedes Set hat die gleichen Töne:

| Datei | Länge | Ton |
|---|---|---|
| `*_wake.wav` | 0,3 s | steigt: Der Satellit hört zu |
| `*_end.wav` | 0,2 bis 0,3 s | fällt, leiser: Das Gespräch ist zu Ende |
| `*_ack.wav` | 0,2 bis 0,3 s | kurz nach oben: Erledigt, angenommen |
| `*_nack.wav` | 0,4 bis 0,5 s | zwei tiefe, fallende Töne: Abgelehnt oder fehlgeschlagen |
| `*_announce.wav` | 0,4 bis 0,5 s | zwei kurze steigende Läufe vor einer Ansage |
| `*_thinking.wav` | 0,5 bis 0,6 s | auf, ab, wieder auf, sehr leise: Der Befehl ist angekommen |
| `*_thinking_long.wav` | 60 s | gleicher Zweck für lange Wartezeiten, die Antwort soll ihn abbrechen |

- `sounds/<set>/`: 48 kHz, mono, 16 Bit, mittlerer Pegel für normale Lautsprecher
- `sounds/16k/`: 16 kHz und so laut wie möglich, für die winzigen Lautsprecher von ESP32-Geräten (ohne `*_thinking_long`)

Die langen Denk-Töne beginnen mit einem klaren Lauf und gehen in leise Wellen über. So bleibt eine lange Wartezeit hörbar,
ohne zu nerven.

## Einsetzen

### Linux Voice Assistant

Diese Variablen setzen (oder die passenden Optionen, `--wakeup-sound` usw.). Mit Docker müssen die Pfade im Container
vorhanden sein:

```sh
WAKEUP_SOUND=/pfad/zu/sounds/glass/glass_wake.wav
PIPELINE_ENDED_SOUND=/pfad/zu/sounds/glass/glass_end.wav
ENABLE_THINKING_SOUND=1
PROCESSING_SOUND=/pfad/zu/sounds/glass/glass_thinking_long.wav
```

In LVA 2.2.1 kommt der Ende-Ton nur, wenn ein Gespräch ohne gesprochene Antwort endet. Der Denk-Ton spielt nach jedem
Befehl und wird von der Antwort abgelöst. Hier im Alltag im Einsatz: Start- und Ende-Ton mit LVA 2.1.1. Der Denk-Ton läuft
hier über einen eigenen Patch, die Standard-Option oben ist nicht getestet.

Für `ack` und `nack` gibt es keine Option. Sie sind für eigene Automationen gedacht.

### Ansagen aus Home Assistant

`glass_announce.wav` nach `/media` kopieren und statt des Standard-Gongs verwenden:

```yaml
action: assist_satellite.announce
target:
  entity_id: assist_satellite.kueche
data:
  message: Die Waschmaschine ist fertig.
  preannounce_media_id: media-source://media_source/local/glass_announce.wav
```

### ESPHome

Die 16-kHz-Dateien neben die YAML-Datei legen und beim Media-Player `speaker` eintragen:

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

Abspielen dort, wo die eigene Konfiguration das Wake Word und das Ende des Zuhörens behandelt:

```yaml
- media_player.speaker.play_on_device_media_file:
    media_file: wake_sound
    announcement: true
```

## Erzeugen und ändern

```sh
pip install -r requirements.txt
python3 generate.py                        # alle Sets, schreibt nach sounds/
python3 generate.py glass -o out           # ein Set, anderer Ordner
python3 generate.py glass -o out --thinking-seconds 20
python3 -m unittest                        # passen die Dateien in sounds/ zum Code?
```

Jedes Set ist eine kleine Datei in `tones/sets/`, die Parameter stehen oben. Melodien sind Zeichenketten aus Tonnamen von
`z` (tief) bis `g` (hoch), zum Beispiel `"abacdce"`.

Erweitern geht in beide Richtungen, siehe [CONTRIBUTING.md](CONTRIBUTING.md) (englisch):

- **Ein neues Set** ist eine Datei in `tones/sets/` mit rund 20 Zeilen. Alle Töne entstehen aus einer einzigen Funktion.
- **Eine neue Art von Ton**, zum Beispiel für einen Timer, ist eine Zeile in `tones/events.py`. Jedes Set bekommt ihn in
  seinem eigenen Klang.

## Was sich in den Hörtests bewährt hat

Das Set *glass* ist nach Gehör abgestimmt, ein Parameter nach dem anderen, von einer einzigen Person. Es ist also nur ein
Anhaltspunkt:

- **Zwei gegenläufige Schichten** machen den technischen Charakter aus. Die höhere Gegenstimme passt am besten mit −6 dB.
  Bei −3 dB drängt sie sich vor, bei −8 dB geht sie unter.
- **Kein Hall.** Schon ein Hauch (−20 dB) hat gestört.
- **Kurzer Ausklang.** Am besten war eine Zeitkonstante von 20 bis 30 ms je Ton, ab 50 ms verschwimmen die Töne.
- **Etwas Sättigung.** Die Idee kam vom winzigen Lautsprecher eines M5Stack Atom Echo: Dort wirkten die Töne „richtiger“,
  weil er verzerrt. Ein paar Obertöne mehr helfen auch auf guten Lautsprechern, zu viele klingen schmutzig.
- **24 ms je Ton** hat gegen 20 bis 40 ms gewonnen.

Die Reihe *tng* kam später dazu, in drei Runden im direkten Vergleich mit den Konsolen einer Science-Fiction-Serie:

- **Gehaltene Töne mit harten Kanten** statt ausklingender Töne.
- **Jede Stimme klingt zweimal**, kurz und lang, und die nächste beginnt, bevor sie zu Ende ist.
- **Weite Sprünge** statt einer Tonleiter, im Mittel ein bis zwei Oktaven.
- **Ein Schlussakkord bei etwa 3 kHz.** Bei 4,7 kHz wirkte der ganze Ton zu hoch.
- **6 dB Anschwellen** kam dem Vorbild am nächsten (tng1). 12 dB wirken lebhafter (tng2), ganz ohne klingt es klarer
  (tng3).
- **Ein Häkchen für Ja:** `ack` geht kurz runter, dann hoch, und hält den letzten Ton. Ein einzelner Schritt nach oben
  war zu kurz und sagte nichts aus, ein gehaltener hoher Akkord am Ende klang zu piepsig.
- **Zwei kurze Läufe für Nein:** `nack` ist wie ein gesummtes „ämm-ämm“, der zweite Lauf tiefer und ruhiger als der
  erste. Mit gehaltenen Tönen klang es zu harmonisch, es fehlten die schnellen Folgen der übrigen Töne.

## Lizenz

Code: [MIT](LICENSE). Tondateien in `sounds/`: [CC0 1.0](sounds/LICENSE), frei für alles, ohne Namensnennung.
