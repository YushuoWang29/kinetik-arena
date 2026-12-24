# KINETIK Arena · Python 3.10

[安装 / Setup / Installation](../../README.md) · [接口 / API](../../PLAYER_API.md) · [team.py](team.py) · [sdk.py](sdk.py)

## 中文

1. 在 **Ubuntu 22.04 x86_64** 上解压完整开发包。打开含 `arena.py` 的根目录，在终端执行下方命令。只需安装一次。若当前位于 `starters/python`，先执行 `cd ../..`。
2. `check` 用五帧测试数据检查三名球员的输出。看到 **PASS** 后，`play` 会启动 **30 秒**的本地练习赛。第一个队名为红队，第二个为蓝队。完整比赛去掉 `--seconds 30` 即可。
3. 打开 [team.py](team.py)，修改 `decide`。把接应队员目标位置中的 `s.bx-.36` 改为 `s.bx+.30`，观察他是否开始跑到球前方。保留现有的边界限制。保存后重新执行最后两条命令。
4. **不要直接运行 team.py**。策略需要从启动器接收比赛帧。保留同目录的 `sdk.py`。调试输出写入 `stderr`，例如 `import sys` 后使用 `print(s.ms, file=sys.stderr)`。如需复制工程，复制整个 `starters/python` 目录。

## English

1. Unpack the complete kit on **Ubuntu 22.04 x86_64**. Run the commands below from the directory containing `arena.py`. Install once. From `starters/python`, first run `cd ../..`.
2. `check` checks all three actions on five synthetic frames. After **PASS**, start a **30-second** local practice match with `play`. Red comes first, blue second. Omit `--seconds 30` for the full match.
3. Edit `decide` in [team.py](team.py). Change the support player's target from `s.bx-.36` to `s.bx+.30`. Keep the existing bounds. Rerun the last two commands and watch whether the supporting player moves ahead of the ball.
4. **Start with the launcher.** Running the strategy alone leaves it waiting for input. Keep `sdk.py` alongside your source file. Send debug output to `stderr`. Copy the whole `starters/python` folder to create a team.

## Deutsch

1. Entpackt das vollständige Paket unter **Ubuntu 22.04 x86_64**. Führt die Befehle unten im Verzeichnis mit `arena.py` aus. Eine Installation genügt. Wechselt aus `starters/python` zuerst mit `cd ../..` dorthin.
2. `check` prüft die Befehle für alle drei Spieler anhand von fünf synthetischen Spielsituationen. Nach **PASS** startet ihr mit `play` ein **30 Sekunden** langes Testspiel. Rot steht zuerst, Blau danach. Lasst für ein vollständiges Spiel `--seconds 30` weg.
3. Bearbeitet `decide` in [team.py](team.py). Ändert beim freilaufenden Spieler `s.bx-.36` in `s.bx+.30`. Behaltet die Begrenzungen bei. Führt die letzten beiden Befehle erneut aus und beobachtet, ob der Mitspieler jetzt vor den Ball läuft.
4. **Verwendet das Startprogramm.** Allein gestartet wartet eure Strategie auf Eingaben. Lasst `sdk.py` im selben Verzeichnis. Schreibt Diagnosen nach `stderr`. Kopiert für ein eigenes Team das gesamte Verzeichnis `starters/python`.

## 命令 / Commands / Befehle

```bash
bash install.sh
bash doctor.sh
python3 arena.py check python
python3 arena.py play python low --seconds 30
```

**自建队伍 / Your own team / Eigenes Team**

```bash
cp -r starters/python my-python-team
python3 arena.py check ./my-python-team
python3 arena.py play ./my-python-team medium
python3 arena.py play high ./my-python-team
```

**Baseline** · `low` / `medium` / `high` · **Python 3.10** · `/usr/bin/python3`
