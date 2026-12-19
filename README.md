# KINETIK Arena

**China–Germany Humanoid Robot Football** · **中德仿真足球机器人对抗赛** · **Deutsch-chinesischer Roboterfußball**

[Competition site · 赛事官网 · Turnierseite](https://yushuowang29.github.io/kinetik-arena/)　[Rulebook · 规则书 · Regelwerk](https://yushuowang29.github.io/kinetik-arena/rules.html)　[Player API · 编程接口 · Schnittstelle](PLAYER_API.md)　[Checksums · 校验值 · Prüfsummen](docs/downloads/SHA256SUMS)

| Player SDK v1 | Starter ZIP | Source and instructions |
| --- | --- | --- |
| **Python 3.10** | [KINETIK-python.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-python.zip) | [Python](starters/python/) |
| **C++17** | [KINETIK-cpp.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-cpp.zip) | [C++](starters/cpp/) |

## 中文

**参赛代码只提交到主办方的队伍空间。** 这里是公开的模板与说明。请勿在 Issue、PR 或公开分支中上传队伍策略、权重、邀请码或日志。在线练习的开放时间和入口以官网为准。

1. 下载上表中的一个 ZIP，解压到独立目录。首次可以直接向队伍空间提交原版 ZIP。GitHub 的整个仓库压缩包包含网站，不能作为参赛工程提交。
2. 修改 `attack.py` 与 `defend.py` 或对应的 `.cpp` 文件中的 `decide`。两名球员各自运行。视觉识别、行走、射门和倒地起身都有可读示例。编写策略无需本地安装 ROS 2 或 Webots。
3. 在含 `arena.json` 的目录运行 `python3 check.py`，Windows 可用 `py check.py`。脚本检查目录结构并写出上一级的 `team.zip`，会替换同名旧文件。每个版本请单独保存。
4. 在队伍空间上传 `team.zip`。平台离线构建并试跑攻守两个入口。失败时从日志最早的编译或依赖错误开始修正，再重新上传。成功后可挑战官方基线队，查看私有回放和本队日志。

**比赛采用双端同步攻防。** 每队一名攻方和一名守方，两个半场各有一颗球。每次进球只复位该侧。常规时间共 300 仿真秒，以进球数决定胜负。机器人只能通过图像寻找球。模型、传感器、物理环境与电机限制统一。正式比赛使用队长锁定的版本，全程自主运行。

## English

**Use the private team portal for submissions.** This repository is public. Keep team strategies, weights, invitation codes and logs out of issues, pull requests and public branches. The competition site lists portal availability.

1. Extract one starter ZIP into its own directory. You can submit that ZIP unchanged to test the upload flow. The repository-wide archive includes the website and will fail project validation.
2. Edit `decide` in `attack.py` and `defend.py`, or their C++ equivalents. The roles run independently. The examples cover vision, walking, shooting and fall recovery. Writing a strategy requires neither ROS 2 nor Webots on your computer.
3. Run `python3 check.py` in the directory containing `arena.json` or `py check.py` on Windows. This checks the project structure and replaces any existing `team.zip` in the parent directory. Keep a separate copy of each version.
4. Upload `team.zip` in the portal. The server builds it offline and probes both players. If it fails, fix the first compiler or dependency error in the log and submit a new version. A successful build unlocks private baseline matches, replays and team logs.

**Both halves play simultaneously.** Each team fields an attacker and a defender. Each half has its own ball and resets independently after a goal. The score after 300 simulated seconds determines the regular-time result. Locate the ball using the camera. All teams use the same robot model, sensors, physics and motor limits. Official matches run autonomously with the version locked by the captain.

## Deutsch

**Reicht euren Code im geschützten Teambereich ein.** Dieses Repository ist öffentlich. Strategien, Modellgewichte, Einladungscodes und Protokolle gehören weder in Issues und Pull Requests noch in öffentliche Branches. Auf der Turnierseite seht ihr, wann das Portal geöffnet ist.

1. Entpackt eine der beiden ZIP-Vorlagen in einem eigenen Ordner. Für einen ersten Test könnt ihr die Vorlage unverändert hochladen. Das ZIP des gesamten Repositorys enthält auch die Website und besteht die Projektprüfung nicht.
2. Bearbeitet `decide` in `attack.py` und `defend.py` oder in den entsprechenden C++-Dateien. Beide Spieler laufen unabhängig voneinander. Die Beispiele zeigen Bilderkennung, Gehen, Schießen und Aufstehen. Für die Strategieentwicklung braucht ihr lokal weder ROS 2 noch Webots.
3. Führt im Ordner mit `arena.json` den Befehl `python3 check.py` aus, unter Windows alternativ `py check.py`. Das Skript prüft die Struktur und überschreibt eine vorhandene `team.zip` im übergeordneten Ordner. Sichert eure Versionen getrennt.
4. Ladet `team.zip` im Teambereich hoch. Der Server baut das Projekt offline und testet beide Programme. Behebt bei Fehlern zuerst den ersten Compiler- oder Abhängigkeitsfehler im Protokoll. Nach erfolgreicher Prüfung könnt ihr private Testspiele gegen die Baseline starten und eure Wiederholungen und Protokolle ansehen.

**Auf beiden Spielfeldhälften wird gleichzeitig gespielt.** Jedes Team stellt einen Angreifer und einen Verteidiger. Jede Hälfte hat einen eigenen Ball. Nach einem Tor wird nur die betroffene Hälfte zurückgesetzt. Die reguläre Spielzeit beträgt 300 Simulationssekunden. Die Ballposition wird aus Kamerabildern bestimmt. Robotermodell, Sensoren, Physik und Motorgrenzen sind einheitlich. Offizielle Spiele laufen autonom mit der festgelegten Turnierversion.
