# KINETIK Arena · 3v3

[中文](README.md) · [English](EN.md) · [Deutsch](DE.md) · [Competition](https://yushuowang29.github.io/kinetik-arena/?lang=en) · [Rules](docs/rulebook-en.pdf) · [Player API](PLAYER_API.md)

**One function controls your team.** Edit `decide` in [Python](starters/python/team.py) or [C++](starters/cpp/team.cpp). Your two forwards and goalkeeper play with one shared ball. You choose positioning, passes and shots. The runtime handles walking and recovery.

## 1 · Prepare Ubuntu

Use **Ubuntu 22.04 x86_64** with about **10 GB** free. Initial setup requires internet and sudo. Open a new terminal as a normal user outside Conda or other ROS workspaces. Practice locally with trusted code. No sign-up, invitation or cloud machine is required.

**Already have a ZIP?** Extract one package under your home directory. Each includes the runtime source, both starters and all three opponents. Open a terminal in the extracted directory containing `arena.py`. Avoid spaces and colons in the path. Go to step 2.

**Starting from GitHub?** Run the following commands.

```bash
sudo apt update
sudo apt install -y git
git clone --depth 1 https://github.com/YushuoWang29/kinetik-arena.git ~/kinetik
cd ~/kinetik
```

## 2 · Install and check

```bash
bash install.sh
python3 arena.py check python cpp
```

The installer gets system packages, downloads and verifies **Webots R2025a** and world assets, builds the **ROS 2 Humble** motion nodes and runs `doctor.sh`. Wait for **Ready.** before the second command. Two **PASS** results confirm five test frames in Python and C++17. Physics starts in step 3. Reinstalling is unnecessary for strategy edits.

## 3 · Play a baseline

Choose one command. **Red comes first, blue second.** Start with 30 seconds. Omit `--seconds 30` for **five simulated minutes**. Webots closes at full time and the score appears in the terminal.

| Match | Command |
|---|---|
| Python · Low | `python3 arena.py play python low --seconds 30` |
| C++ · Medium | `python3 arena.py play cpp medium --seconds 30` |
| Python · High | `python3 arena.py play python high` |
| C++ · High | `python3 arena.py play cpp high` |
| Python · C++ | `python3 arena.py play python cpp` |
| Two baselines | `python3 arena.py play medium high` |

Add `--headless` without a graphical desktop. Each game gets a new timestamped folder in `runs/`. Read `outcome.json` for scores and timing and `game.jsonl` for player and ball states, commands, goals and restarts. `settings.json` records each team and the SHA-256 of any custom entry file under `teams`. Use `--headless` if graphics are slow. Local practice allows draws and does not start knockout overtime.

## 4 · Make your team

Copy the whole starter directory, including its SDK. For C++, replace `starters/python` with `starters/cpp` below. Compilation is automatic. Use the launcher. An isolated team process waits for game input.

```bash
cp -r starters/python my_team
python3 arena.py check ./my_team
python3 arena.py play ./my_team medium --seed 3
```

Try changing the support target in `decide` from `s.bx-.36` to `s.bx+.30`. Save, rerun the last two commands and watch the support player move ahead of the ball. Your team always attacks towards **+X**. Log to stderr. The SDK owns stdout.

- [Python](starters/python/README.md) · [C++17](starters/cpp/README.md) · [Coordinates, fields & limits](PLAYER_API.md)
- [Baseline guide](BASELINE.md) · [Packages](runtime/packages.txt)
- [Troubleshooting, mirrors & recording](runtime/SETUP.md) · [Credits](runtime/NOTICE.md)

Run `bash doctor.sh` first when troubleshooting. Without a window, try `python3 arena.py play python low --headless --seconds 5`. Compiler diagnostics include file names and lines. For launch failures check `webots.log`, `motion.log` and your `red.log` or `blue.log` in that match folder.
