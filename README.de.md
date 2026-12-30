# sound-set-generator

*[English version](README.md)*

Klangsets aus Start-, Ende-, Bestätigungs-, Fehler-, Denk- und Hinweistönen für Sprachassistenten und Smart Home, vom
Bordcomputer aus der Science-Fiction bis zum ganzen Orchester, zum singenden Wal oder zur schnurrenden Katze. Ein Set ist
so etwas wie ein Soundschema für den Sprachsatelliten, auf Englisch „sound font“ oder „sound theme“.

Gedacht für [Linux Voice Assistant](https://github.com/OHF-Voice/linux-voice-assistant) (LVA),
[ESPHome](https://esphome.io/) und Ansagen aus [Home Assistant](https://www.home-assistant.io/). Es sind einfache
WAV-Dateien, sie taugen also auch anderswo als Signaltöne, Benachrichtigungstöne, Systemklänge oder Earcons.

Alles ist mit numpy von Grund auf synthetisiert. Es stecken keine Samples, Aufnahmen oder fremden Tonschnipsel darin.
(SoundFont-Dateien, `.sf2`, erzeugt der Generator *nicht*. Die enthalten Instrumente für MIDI.)

**[Alle Töne anhören](https://langausd.github.io/sound-set-generator/index.de.html)** im Browser, oder das Repository klonen und `index.de.html` öffnen.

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
| **glockenspiel** | helle Metallstäbe, klar und freundlich |
| **trombone** | Posaune mit gleitenden Tönen und Dämpfer, mit einem Augenzwinkern |
| **whale** | ferner Walgesang mit Unterwasserhall |
| **synth** | warmer, weicher Synthesizer-Akkord |
| **panflute** | hauchige Panflöte, ruhig und naturnah |
| **orchestra** | ein ganzes Orchester in kleinen Gesten, von der Harfe bis zur Pauke |
| **cat** | gurrt, miaut und schnurrt wie eine Katze, die dich mag |
| **zen** | japanischer Garten mit Wassertropfen, Bambus und Klangschale |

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

Die Längen gelten für die Bordcomputer-Sets, *glass* bis *tng5*. Die anderen spielen eigene Melodien und lassen sich mehr
Zeit: 0,4 bis 0,9 s für `wake` und 0,8 bis 2,4 s für `announce`, der Wal 1,5 s und 3,4 s, jeweils mit Nachhall. Hört der
Satellit schon zu, während der Start-Ton noch läuft, ist ein kurzer besser.

- `sounds/<set>/`: 48 kHz, mono, 16 Bit, mittlerer Pegel für normale Lautsprecher
- `sounds/16k/`: 16 kHz und so laut wie möglich, für die winzigen Lautsprecher von ESP32-Geräten (ohne `*_thinking_long`)

Die langen Denk-Töne werden schnell sehr leise. So bleibt eine lange Wartezeit hörbar, ohne zu nerven. Die
Bordcomputer-Sets gehen nach einem klaren Lauf in sanfte Wellen über. Glockenspiel, Posaune, Panflöte und Garten
wiederholen alle 3 Sekunden ein kurzes Thema, im Orchester übernimmt es jedes Mal ein anderes Instrument. Der Wal ruft
aus der Ferne, der Synthesizer atmet von Anfang an leise, und die Katze schnurrt sich in den Schlaf.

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
`z` (tief) bis `g` (hoch), zum Beispiel `"abacdce"`. Die Instrumente verwenden echte Noten wie `"C6"`.

Erweitern geht in beide Richtungen, siehe [CONTRIBUTING.md](CONTRIBUTING.md) (englisch). Den ganzen Weg von der Idee
bis zum fertigen Set zeigt das [HOWTO](HOWTO.de.md):

- **Ein neues Set** ist eine Datei in `tones/sets/` mit rund 20 Zeilen. Alle Töne entstehen aus einer einzigen Funktion.
- **Eine neue Art von Ton**, zum Beispiel für einen Timer, ist eine Zeile in `tones/events.py`. Jedes Set bekommt ihn in
  seinem eigenen Klang.

## Wie es dazu kam

Am Anfang stand ein kleiner Wunsch: Mein Sprachsatellit sollte klingen wie der Bordcomputer der Enterprise aus der Serie
*Raumschiff Enterprise – Das nächste Jahrhundert* (im Original: *Star Trek: The Next Generation*, mit Captain Picard). 
Die Originaltöne kamen nicht infrage, denn sie gehören anderen, sind in der Serie von Nebengeräuschen überlagert 
und waren ein bisschen zu lang.
Also mussten neue her, die den Charakter der Computer-Konsolen treffen, mit eigenen Melodien und Tonhöhen.

Das hat dann etwas länger gedauert. Der erste Versuch im November 2026 waren drei steigende Pieptöne, klar, aber flach.
Neun weitere Fassungen folgten binnen einer Stunde, eine davon klang wie ein Pfeifen, die nächste zu sehr nach Flöte. Mit
Ringmodulation, FM-Synthese und zwei gegenläufigen Schichten kamen die Töne dem Vorbild Schritt für Schritt näher, und
was für sich genommen gut klang, blieb als Set erhalten: *clean*, *digital*, *chirp* und *duet*. 
Zwei Wochen später kam *glass* dazu. Ende Dezember war die Reihe *tng* endlich nah genug dran.

Inzwischen war die Aufgabe gewachsen. Ein Satellit soll auf einem guten Lautsprecher ebenso gut klingen wie auf einem
winzigen, und er muss ohne Worte Verschiedenes sagen: Ich höre zu, erledigt, abgelehnt, ich denke noch, Achtung. So wurde
aus den Skripten ein Generator, der jedem Set jede Art von Ton mitgibt. Und dann kam die Frage auf, ob er auch etwas ganz
anderes kann. Deshalb gibt es hier einen Wal und eine Katze.

*Star Trek* und *Star Trek: The Next Generation* sind Marken von CBS Studios Inc. Dies ist ein privates Projekt ohne
Verbindung zu den Rechteinhabern, und es enthält keine Töne aus der Serie.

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

Die Reihe *tng* kam später dazu, in drei Runden im direkten Vergleich mit den Konsolen der Serie:

- **Gehaltene Töne mit harten Kanten** statt ausklingender Töne.
- **Jede Stimme klingt zweimal**, kurz und lang, und die nächste beginnt, bevor sie zu Ende ist.
- **Weite Sprünge** statt einer Tonleiter, im Mittel ein bis zwei Oktaven.
- **Ein Schlussakkord bei etwa 3 kHz.** Bei 4,7 kHz wirkte der ganze Ton zu hoch.
- **6 dB Anschwellen** kam dem Vorbild am nächsten (tng1). 12 dB wirken lebhafter (tng2), ganz ohne klingt es klarer
  (tng3).
- **Ein Häkchen für Ja:** `ack` geht kurz runter, dann hoch, und hält den letzten Ton. Ein einzelner Schritt nach oben
  war zu kurz und sagte nichts aus, ein gehaltener hoher Akkord am Ende klang zu piepsig.
- **Zwei kurze Läufe für Nein:** `nack` ist wie ein gesummtes „mm-mm“, der zweite Lauf tiefer und ruhiger als der
  erste. Mit gehaltenen Tönen klang es zu harmonisch, es fehlten die schnellen Folgen der übrigen Töne.

*Glockenspiel*, *trombone*, *whale* und *synth* waren einfach, bis auf den langen Denk-Ton. Der brauchte drei Runden:

- **Ein kurzes Thema, das in leichten Varianten wiederkehrt**, alle 3 Sekunden. Endlose Zufallsfolgen haben genervt.
- **Einmal deutlich, dann sofort 10 dB leiser** und von da an langsam weiter abnehmend.
- **Viel Stille.** Es zählt der mittlere Pegel, nicht die lauteste Stelle. Töne, die 80 bis 90 % der Zeit klangen, waren zu
  aufdringlich, etwa 40 % waren angenehm.
- **Der gleiche Klang wie die übrigen Töne.** Ein weicherer Schlägel nur für den langen Ton passte nicht mehr zum Set.

*Panflute* und *orchestra* sollten so klingen, dass ein Mensch sie spielen könnte:

- **Nur, was das echte Instrument kann.** Eine Panflöte springt von Rohr zu Rohr, ein gleitendes `nack` war deshalb nicht
  glaubhaft. Die Posaune darf gleiten.
- **Ein Echo muss warten**, bis der Ton vorbei ist. Klang beides zusammen, entstand eine Schwebung, und die wirkte wie ein
  übertriebenes Vibrato.
- **Kurze Schlüsse.** `end` klang in beiden Sets zu lange aus. Jetzt ist es nach 0,4 bis 0,6 s um 15 dB leiser, wie in den
  meisten Sets.
- **Ein schneller Lauf und ein langer tiefer Ton** lassen die Panflöte Nein sagen. Vier einzelne Töne waren nur eine
  Melodie, und bei zwei schnellen Läufen war der letzte Ton zu kurz.
- **Das Thema wandern lassen.** Mit fast nur gezupften Streichern war das Orchester im langen Denk-Ton verschenkt. Jetzt
  wechseln sich Streicher, Klarinette, Harfe, Fagott, Flöte, Horn, Glockenspiel und eine Solo-Geige ab.

*Cat* und *zen* ahmen die Natur nach. Die richtige Klangfarbe allein hat hier nicht gereicht:

- **Kätzisch sprechen.** Mit einem kurzen, tiefen „Brrr“ bei geschlossenem Maul stimmen Katzen zu, mit „Brrrr-dib“
  begrüßen sie Freunde. Ein steigendes `ack` wie in den anderen Sets hieße eher „Ich will was von dir“.
- **Schnurren summt.** Die Impulse gleichen sich fast völlig, jedenfalls unter 300 Hz. Schwankten sie stärker oder
  klangen sie länger nach, dann trommelte die Katze.
- **Tiefe Dauertöne wirken lauter**, als dB(A) sagt. Das Schnurren musste 4 bis 6 dB leiser werden als die anderen
  Denk-Töne.
- **Ein Tropfen schwillt an, bevor er platzt**, und dabei klettert die Tonhöhe. War er gleich am Anfang am lautesten,
  klang er wie ein Schuss.
- **Der Nachklang verrät das Material.** Derselbe Schlag auf Bambus klang mit 40 ms Rauschen nach Händeklatschen, mit
  einer Zeitkonstante von 50 ms nach Xylophon und mit 27 ms nach Bambus.
- **Anders anfangen.** `ack` hatte im Garten zuerst die gleichen zwei Tropfen wie `wake`, nur mit einem Hauch von Bambus
  davor, und war leicht damit zu verwechseln. Jetzt kommen erst zwei fallende Bambusschläge, dann ein Tropfen.

Die Klangfarben von Glockenspiel, Posaune und dem größten Teil des Orchesters folgen Messungen an echten Instrumenten aus
den [Musical Instrument Samples](https://theremin.music.uiowa.edu/MIS.html) der University of Iowa. Die Panflöte folgt
zwei Aufnahmen einer Siku, der Panflöte der Anden, auf Wikimedia Commons
([1](https://commons.wikimedia.org/wiki/File:Registro_sonoro_del_Siku_-_Bajo_Malta_-_Ira_-_Sonido_individual_de_cada_ca%C3%B1a.wav),
[2](https://commons.wikimedia.org/wiki/File:Registro_sonoro_del_Siku_-_Sanja_-_Arca_-_Sonido_individual_de_cada_ca%C3%B1a.wav)),
die Walrufe folgen einer Aufnahme von
[NOAA Fisheries](https://www.fisheries.noaa.gov/national/science-data/sounds-ocean-mammals). Katzen und Wassertropfen
wurden in den Sammlungen [ESC-50](https://github.com/karolpiczak/ESC-50) und
[FSD50K](https://zenodo.org/records/4060432) vermessen, und was Katzen sagen, stammt aus dem Projekt
[Meowsic](https://vr.humlab.lu.se/projects/meowsic/) der Universität Lund. Der Garten folgt Aufnahmen einer
[Wasserharfe](https://commons.wikimedia.org/wiki/File:Suikinkutsu_recording.ogg), eines
[Bambusrohrs](https://archive.org/details/aporee_20944_24300) und einer
[Klangschale](https://archive.org/details/hand-forged-nepalese-jambati-singing-bowl-385-hz-g4-133-mm-0109130532). In den
Tönen selbst steckt nichts aus diesen Aufnahmen.

## Lizenz

Code: [MIT](LICENSE). Tondateien in `sounds/`: [CC0 1.0](sounds/LICENSE), frei für alles, ohne Namensnennung.
