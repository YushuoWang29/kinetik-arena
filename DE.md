# KINETIK Arena · 3v3

[中文](README.md) · [English](EN.md) · [Deutsch](DE.md) · [Turnier](https://yushuowang29.github.io/kinetik-arena/?lang=de) · [Regelwerk](docs/rulebook-de.pdf) · [Spieler-API](PLAYER_API.md)

**Eine Funktion steuert euer Team.** Bearbeitet `decide` in [Python](starters/python/team.py) oder [C++](starters/cpp/team.cpp). Zwei Stürmer und ein Torwart spielen mit einem gemeinsamen Ball. Ihr entscheidet über Laufwege, Pässe und Schüsse. Die Laufsteuerung und das Aufstehen übernimmt die Simulation.

## 1 · Ubuntu vorbereiten

Verwendet **Ubuntu 22.04 x86_64** mit etwa **10 GB** freiem Speicher. Für die Ersteinrichtung braucht ihr Internet und sudo. Öffnet als normale Benutzer ein Terminal außerhalb von Conda und anderen ROS-Umgebungen. Für das lokale Training mit vertrauenswürdigem Code braucht ihr weder Anmeldung noch Einladung oder Cloud-Rechner.

**ZIP bereits heruntergeladen?** Entpackt ein Paket im eigenen Home-Verzeichnis. Jedes Paket enthält den Quellcode der Laufzeitumgebung, beide Vorlagen und alle drei Gegner. Öffnet ein Terminal im Ordner mit `arena.py`. Vermeidet Leerzeichen und Doppelpunkte im Pfad. Weiter mit Schritt 2.

**Start über GitHub** — führt diese Befehle aus.

```bash
sudo apt update
sudo apt install -y git
git clone --depth 1 https://github.com/YushuoWang29/kinetik-arena.git ~/kinetik
cd ~/kinetik
```

## 2 · Installieren und prüfen

```bash
bash install.sh
python3 arena.py check python cpp
```

Das Skript installiert Systempakete, lädt **Webots R2025a** und die Szenendaten mit Prüfsummenprüfung, baut die Bewegungsknoten für **ROS 2 Humble** und startet `doctor.sh`. Wartet auf **Ready.** und führt danach den zweiten Befehl aus. Zweimal **PASS** bestätigt je fünf Eingabeschritte für Python und C++17. Die Simulation startet in Schritt 3. Strategieänderungen erfordern keine Neuinstallation.

## 3 · Gegen die Baseline antreten

Wählt einen Befehl. **Rot steht zuerst, Blau danach.** Startet mit 30 Sekunden. Ohne `--seconds 30` dauert das Spiel **fünf Simulationsminuten**. Webots schließt sich am Ende. Das Ergebnis erscheint im Terminal.

| Begegnung | Befehl |
|---|---|
| Python · Einfach | `python3 arena.py play python low --seconds 30` |
| C++ · Mittel | `python3 arena.py play cpp medium --seconds 30` |
| Python · Schwer | `python3 arena.py play python high` |
| C++ · Schwer | `python3 arena.py play cpp high` |
| Python · C++ | `python3 arena.py play python cpp` |
| Zwei Baselines | `python3 arena.py play medium high` |

Ohne grafischen Desktop ergänzt ihr `--headless`. Jedes Spiel erzeugt einen neuen Zeitstempelordner unter `runs/`. In `outcome.json` stehen Ergebnis und Laufzeit. `game.jsonl` enthält Positionen, Befehle, Tore und Neustarts. Unter `teams` in `settings.json` stehen die Teams und der SHA-256-Wert eigener Einstiegsdateien. Bei langsamer Grafik hilft `--headless`. Lokale Trainingsspiele dürfen unentschieden enden und haben keine automatische K.-o.-Verlängerung.

## 4 · Eigenes Team entwickeln

Kopiert den gesamten Vorlagenordner einschließlich SDK. Für C++ unten `starters/python` durch `starters/cpp` ersetzen. Die Kompilierung läuft automatisch. Verwendet das Startprogramm. Ein einzeln gestartetes Team wartet auf Spieldaten.

```bash
cp -r starters/python my_team
python3 arena.py check ./my_team
python3 arena.py play ./my_team medium --seed 3
```

Ändert das Ziel für den freilaufenden Spieler in `decide` von `s.bx-.36` auf `s.bx+.30`. Speichert und wiederholt die letzten beiden Befehle. Beobachtet, ob er nun vor den Ball läuft. Die eigene Mannschaft greift stets in Richtung **+X** an. Schreibt Diagnosen nach stderr. Das SDK nutzt stdout.

- [Python](starters/python/README.md) · [C++17](starters/cpp/README.md) · [Koordinaten, Felder und Grenzen](PLAYER_API.md)
- [Baseline-Leitfaden](BASELINE.md) · [Paketliste](runtime/packages.txt)
- [Fehlersuche, Paketquellen und Aufnahme](runtime/SETUP.md) · [Quellen](runtime/NOTICE.md)

Bei Problemen zuerst `bash doctor.sh` ausführen. Ohne Fenster hilft `python3 arena.py play python low --headless --seconds 5`. Compilerfehler enthalten Datei und Zeile. Prüft bei Startproblemen `webots.log`, `motion.log` und eure `red.log` oder `blue.log` im Spielordner.
