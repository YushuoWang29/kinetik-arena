# KINETIK Arena

**China–Germany Humanoid Robot Football** · **中德仿真足球机器人对抗赛** · **Deutsch-chinesischer Roboterfußball**

[Competition site · 赛事官网 · Turnierseite](https://yushuowang29.github.io/kinetik-arena/)　[Rulebook · 规则书 · Regelwerk](https://yushuowang29.github.io/kinetik-arena/rules.html)　[Player API · 编程接口 · Schnittstelle](PLAYER_API.md)　[Checksums · 校验值 · Prüfsummen](docs/downloads/SHA256SUMS)

| Player SDK v1 | Starter ZIP | Source and instructions |
| --- | --- | --- |
| **Python 3.10** | [KINETIK-python.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-python.zip) | [Python](starters/python/) |
| **C++17** | [KINETIK-cpp.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-cpp.zip) | [C++](starters/cpp/) |

## 中文

**报名和提交使用本队的私有仓库。** 建立启用 Issues 的独立私有仓库，使用 README 初始化 `main`。邀请赛事账号 `YushuoWang29` 为协作者。到官网填写仓库地址、队伍信息和赛事邀请码，在本队仓库确认创建加密报名 Issue。若使用自定义队徽，请按页面提示复制加密内容。公开名单只展示队名、队徽、人数和代表方。请勿把代码、名单、邀请码或日志发到此公开仓库。

1. 下载上表中的一个 ZIP，解压到独立目录。首次可将原版 ZIP 改名为 `team.zip` 提交。GitHub 的整个仓库压缩包包含网站，不能作为参赛工程提交。
2. 修改 `attack.py` 与 `defend.py` 或对应的 `.cpp` 文件中的 `decide`。两名球员各自运行。视觉识别、行走、射门和倒地起身都有可读示例。编写策略无需本地安装 ROS 2 或 Webots。
3. 在含 `arena.json` 的目录运行 `python3 check.py`，Windows 可用 `py check.py`。脚本检查目录结构并写出上一级的 `team.zip`，会替换同名旧文件。每个版本请单独保存。
4. 通过官网的队伍空间上传 `team.zip`，在 GitHub 确认提交到 `main` 根目录。也可以直接推送包含 `arena.json` 的完整源码。两种方式任选其一。服务器在开放时段自动读取最新提交。每队同时只试跑一个版本，忙时多次更新以最新版本为准。提交历史保留每次修改。
5. 在本队仓库的 **Commits** 看状态，点 **Details** 或 **Releases** 查看对应提交的文件。构建失败时下载 `build.log`，从第一个错误开始修正再提交。完成比赛后下载 `replay.mp4`、`team.log` 和 `result.json`。

6. 队长在队伍空间输入已完成试跑的 40 位提交编号和原始建队邀请码，使用报名时的 GitHub 账号创建锁版请求。在提交记录中确认 **KINETIK Arena / Tournament** 成功。锁定后不能更改，后续提交不再触发试跑。

**比赛采用双端同步攻防。** 每队一名攻方和一名守方，两个半场各有一颗球。每次进球只复位该侧。常规时间共 300 仿真秒，以进球数决定胜负。机器人只能通过图像寻找球。模型、传感器、物理环境与电机限制统一。正式比赛使用队长锁定的版本，全程自主运行。

## English

**Use a dedicated private repository.** Initialize `main` with a README, enable Issues and invite `YushuoWang29` as a collaborator. Enter the repository URL, team details and invitation code on the competition site. Confirm the encrypted issue in your own repository. If prompted, copy the encrypted content into the issue body. Only team name, logo, size and country are public. Keep code, member names, codes and logs out of this public repository.

1. Extract one starter ZIP into its own directory. For a first test, rename the original ZIP to `team.zip`. The repository-wide archive includes the website and will fail project validation.
2. Edit `decide` in `attack.py` and `defend.py`, or their C++ equivalents. The roles run independently. The examples cover vision, walking, shooting and fall recovery. Writing a strategy requires neither ROS 2 nor Webots on your computer.
3. Run `python3 check.py` in the directory containing `arena.json` or `py check.py` on Windows. This checks the project structure and replaces any existing `team.zip` in the parent directory. Keep a separate copy of each version.
4. Open Team space on the competition site, upload `team.zip` and commit to the root of `main` on GitHub. Alternatively push the source with `arena.json` at the root. Choose one format. During practice hours the server picks up the latest commit when your previous run ends. All commits remain in version history.
5. Check **Commits** for progress and **Details** or **Releases** for private results. After a failed build, correct the first error in `build.log` and commit again. A finished match includes `replay.mp4`, `team.log` and `result.json`.

6. The captain locks a tested version in Team space with its 40-character commit ID and the original invitation code. Create the issue with the GitHub account used for registration. Check that **KINETIK Arena / Tournament** succeeds. The lock is final and ends automatic practice for that team.

**Both halves play simultaneously.** Each team fields an attacker and a defender. Each half has its own ball and resets independently after a goal. The score after 300 simulated seconds determines the regular-time result. Locate the ball using the camera. All teams use the same robot model, sensors, physics and motor limits. Official matches run autonomously with the version locked by the captain.

## Deutsch

**Nutzt ein eigenes privates Repository.** Legt `main` mit einer README an, aktiviert Issues und ladet `YushuoWang29` zur Mitarbeit ein. Gebt die Repository-URL, Teamdaten und den Einladungscode auf der Turnierseite ein. Bestätigt das verschlüsselte Issue im eigenen Repository. Fügt bei Bedarf den verschlüsselten Text ein. Nur Teamname, Logo, Größe und Land sind öffentlich. Veröffentlicht hier weder Code noch Namen, Einladungscodes oder Protokolle.

1. Entpackt eine der beiden ZIP-Vorlagen in einem eigenen Ordner. Benennt die ZIP-Datei für den ersten Test in `team.zip` um. Das ZIP des gesamten Repositorys enthält auch die Website und besteht die Projektprüfung nicht.
2. Bearbeitet `decide` in `attack.py` und `defend.py` oder in den entsprechenden C++-Dateien. Beide Spieler laufen unabhängig voneinander. Die Beispiele zeigen Bilderkennung, Gehen, Schießen und Aufstehen. Für die Strategieentwicklung braucht ihr lokal weder ROS 2 noch Webots.
3. Führt im Ordner mit `arena.json` den Befehl `python3 check.py` aus, unter Windows alternativ `py check.py`. Das Skript prüft die Struktur und überschreibt eine vorhandene `team.zip` im übergeordneten Ordner. Sichert eure Versionen getrennt.
4. Öffnet den Teambereich der Turnierseite. Ladet `team.zip` hoch und bestätigt den Commit im Hauptverzeichnis von `main` auf GitHub. Alternativ könnt ihr die Quelldateien mit `arena.json` im Hauptverzeichnis direkt pushen. Wählt nur eine Variante. Während der Trainingszeiten startet nach dem letzten Spiel der neueste Stand. Alle Commits bleiben erhalten.
5. Unter **Commits** seht ihr den Status, unter **Details** oder **Releases** die privaten Ergebnisse. Behebt bei Fehlern die erste Ursache in `build.log` und erstellt einen neuen Commit. Nach Spielende stehen `replay.mp4`, `team.log` und `result.json` bereit.

6. Die Teamleitung legt im Teambereich eine getestete Version fest. Gebt die 40-stellige Commit-ID und den ursprünglichen Einladungscode ein. Erstellt das Issue mit dem GitHub-Konto der Anmeldung. Prüft den Erfolg unter **KINETIK Arena / Tournament**. Die Wahl ist endgültig und beendet automatische Testspiele.

**Auf beiden Spielfeldhälften wird gleichzeitig gespielt.** Jedes Team stellt einen Angreifer und einen Verteidiger. Jede Hälfte hat einen eigenen Ball. Nach einem Tor wird nur die betroffene Hälfte zurückgesetzt. Die reguläre Spielzeit beträgt 300 Simulationssekunden. Die Ballposition wird aus Kamerabildern bestimmt. Robotermodell, Sensoren, Physik und Motorgrenzen sind einheitlich. Offizielle Spiele laufen autonom mit der festgelegten Turnierversion.
