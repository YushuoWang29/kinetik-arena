# KINETIK Arena · Baseline

[中文](README.md) · [English](EN.md) · [Deutsch](DE.md) · [API](PLAYER_API.md)

在解压目录打开终端，首次运行先执行 `bash install.sh`。从下面选择一行。左侧为红队，右侧为蓝队。每次只运行一场，默认时长 300 秒。

Open a terminal in the unpacked kit. First run `bash install.sh`. Pick one line below. Red plays blue, in that order. Run one match at a time. The default duration is 300 seconds.

Öffnet ein Terminal im entpackten Paket. Führt zuerst `bash install.sh` aus. Wählt eine Zeile. Rot steht vor Blau. Startet die Spiele einzeln. Die Standarddauer beträgt 300 Sekunden.

```bash
python3 arena.py play python low --seconds 30
python3 arena.py play cpp medium --seconds 30
python3 arena.py play ./my_team high
python3 arena.py play high python
python3 arena.py play high high --seed 2
```

| ID | 对手策略 | Behaviour | Spielweise |
|---|---|---|---|
| `low` | 主攻手追球，另一名前锋在后方接应 | One main striker with deeper cover | Fester Angreifer mit Absicherung |
| `medium` | 动态交换主攻，选择空当射门 | Rotate the press and choose open shooting lanes | Wechselndes Pressing und freie Schusswege |
| `high` | 预判来球、换位、传切与封堵 | Anticipation, support runs, passes and blocks | Antizipation, Laufwege, Pässe und Blocks |

[Levels](runtime/trio/levels.py) · [Tactics](runtime/trio/tactics.py) · [High](runtime/trio/combination.py) · [Steering](runtime/trio/steering.py) · [Referee](runtime/trio/match.py)

`./my_team` 指按主指南创建的目录。用相同的 `--seed` 比较策略，再交换红蓝两边。种子控制开球站位、号码与战术分支，ROS 2 调度可能使两次轨迹不同。

`./my_team` is the folder created in the main guide. Compare with the same `--seed`, then swap sides. A seed selects the line-up, shirt numbers and tactical branches. ROS 2 scheduling can affect trajectories.

`./my_team` bezeichnet den Ordner aus der Hauptanleitung. Vergleicht mit demselben `--seed` und tauscht danach die Seiten. Der Startwert bestimmt Aufstellung, Rückennummern und Taktikvarianten. Die ROS-2-Ausführung kann die Trajektorien beeinflussen.
