# KINETIK Arena

**China–Germany Humanoid Robot Football** · **中德仿真足球机器人对抗赛** · **Deutsch-chinesischer Roboterfußball**

[Competition site · 赛事官网 · Turnierseite](https://yushuowang29.github.io/kinetik-arena/)　[Rulebook · 规则书 · Regelwerk](https://yushuowang29.github.io/kinetik-arena/rules.html)　[Player API · 编程接口 · Schnittstelle](PLAYER_API.md)　[Checksums · 校验值 · Prüfsummen](docs/downloads/SHA256SUMS)

| Player SDK v1 | Starter ZIP | Source and instructions |
| --- | --- | --- |
| **Python 3.10** | [KINETIK-python.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-python.zip) | [Python](starters/python/) |
| **C++17** | [KINETIK-cpp.zip](https://yushuowang29.github.io/kinetik-arena/downloads/KINETIK-cpp.zip) | [C++](starters/cpp/) |

## 中文

### 报名

**按官网显示的入口选择一种方式。** 公开名单只展示队名、队徽、人数和代表方。请勿把参赛代码、成员姓名、邀请码或日志提交到此公开仓库。

- **网页直报**　队长凭建队邀请码注册，填写队名、人数和成员名单，选择预设队徽或上传正方形图片。成员用队长分享的队内码注册并加入。
- **GitHub 私有仓库**　每队新建一个私有仓库，用 README 初始化 `main`，开启 Issues，授予赛事账号 `YushuoWang29` 写入权限。队长在官网填写仓库链接、队伍资料和邀请码，按提示在本队仓库创建加密报名 Issue。保留建队码和该账号。等赛事方核准后，在 **Commits** 核对 **KINETIK Arena / Registration**。

### 准备工程

1. 下载上表中的一个 ZIP，解压到独立目录。首次可将原版 ZIP 改名为 `team.zip` 提交。GitHub 的整个仓库压缩包包含网站，不能作为参赛工程提交。
2. 修改 `attack.py` 与 `defend.py` 或对应的 `.cpp` 文件中的 `decide`。两名球员各自运行。视觉识别、行走、射门和倒地起身都有可读示例。编写策略无需本地安装 ROS 2 或 Webots。
3. 在含 `arena.json` 的目录运行 `python3 check.py`，Windows 可用 `py check.py`。脚本检查目录结构并写出上一级的 `team.zip`，会替换同名旧文件。每个版本请单独保存。

### 提交、练习与锁版

工程 ZIP 最多 **64 MiB**，解压后最多 **256 MiB**、**2,048 项**。额外依赖须离线打包。编译和仿真服务离线时，任务等待服务恢复。构建失败时，先修复日志中的第一处错误，再提交修改版。

| 操作 | 网页直报 | GitHub 私有仓库 |
| --- | --- | --- |
| 提交 | 在队伍空间上传工程 ZIP，填写版本名和说明。默认构建成功后自动挑战基线队，也可取消勾选并自行预约。 | 在 `main` 根目录提交 `team.zip` 或含 `arena.json` 的完整源码，二选一。仓库归档也须不超过 64 MiB。同步服务空闲时处理最新提交，中间提交可能跳过。 |
| 查看结果 | 在版本旁查看构建日志。在练习记录中按版本查回放和日志。录像导出完成后可下载 MP4。 | 在 **Commits → Details** 或 **Releases** 查对应提交的 `build.log`。完赛后查看 `replay.mp4`、`team.log` 和 `result.json`。 |
| 队长锁版 | 在所选版本旁点击“锁定参赛版本”，核对版本名和摘要后确认。 | 在队伍空间填入 **40 位提交编号** 和原建队邀请码，用报名账号在本队仓库创建锁版 Issue。以 **KINETIK Arena / Tournament** 成功为准。锁版后停止自动试跑。 |

**锁版不可撤销。** 选定版本须与基线队打完一场 **300 秒**常规时间及必要的加赛，胜负不限。主裁确认参赛后队伍资料和名单冻结，只有已确认队伍参加抽签。

**比赛采用双端同步攻防。** 每队一名攻方和一名守方，两个半场各有一颗球。每次进球只复位该侧。常规时间共 300 仿真秒，以进球数决定胜负。机器人只能通过图像寻找球。模型、传感器、物理环境与电机限制统一。正式比赛使用队长锁定的版本，全程自主运行。

## English

### Registration

**Use the route shown on the competition site.** The directory lists only team name, logo, size and country. Keep submissions, member names, invitation codes and logs out of this public repository.

- **Web portal**　The captain registers with the organiser’s code, enters the team name, size and roster, then chooses a preset logo or uploads a square image. Members register with the separate team code from the captain.
- **Private GitHub repository**　Initialize a dedicated private repository on `main` with a README. Enable Issues and give `YushuoWang29` write access. The captain enters the repository URL, team details and invitation code on the competition site, then creates the encrypted issue in the private repository as instructed. Keep that code and account for locking. After approval, check **KINETIK Arena / Registration** under **Commits**.

### Prepare your project

1. Extract one starter ZIP into its own directory. For a first test, rename the original ZIP to `team.zip`. The repository-wide archive includes the website and will fail project validation.
2. Edit `decide` in `attack.py` and `defend.py`, or their C++ equivalents. The roles run independently. The examples cover vision, walking, shooting and fall recovery. Writing a strategy requires neither ROS 2 nor Webots on your computer.
3. Run `python3 check.py` in the directory containing `arena.json` or `py check.py` on Windows. This checks the project structure and replaces any existing `team.zip` in the parent directory. Keep a separate copy of each version.

### Submit, practise and lock

The project ZIP may contain up to **2,048 entries** and occupy **64 MiB** compressed and **256 MiB** unpacked. Bundle all extra dependencies for offline use. If the builder or simulator is offline, jobs wait for service to resume. Fix the first error in the build log and submit a revision.

| Action | Web portal | Private GitHub repository |
| --- | --- | --- |
| Submit | Upload the ZIP in Team space and add a version name and notes. A successful build requests a baseline match automatically. Clear the checkbox to book manually. | At the root of `main`, commit either `team.zip` or the source project with `arena.json`. The repository archive must also fit within 64 MiB. The sync service reads the latest commit when free and may skip intermediate commits. |
| Check results | Open the version’s build log. Filter practice history by version for replays and logs. Download the MP4 when export completes. | Find `build.log` under **Commits → Details** or **Releases**. After the match, look for `replay.mp4`, `team.log` and `result.json`. |
| Captain’s lock | Select **Lock for tournament** on the chosen version. Check the version name and digest before confirming. | Enter the **40-character commit ID** and original invitation code in Team space. Use the registration account to create the lock issue in your private repository. Check that **KINETIK Arena / Tournament** succeeds. This ends automatic practice. |

**The lock is final.** The selected version must complete one baseline match with **300 seconds** of regulation and any tie-break. A loss qualifies. Referee confirmation freezes team details and membership. Only confirmed teams enter the draw.

**Both halves play simultaneously.** Each team fields an attacker and a defender. Each half has its own ball and resets independently after a goal. The score after 300 simulated seconds determines the regular-time result. Locate the ball using the camera. All teams use the same robot model, sensors, physics and motor limits. Official matches run autonomously with the version locked by the captain.

## Deutsch

### Anmeldung

**Nutzt den auf der Turnierseite angezeigten Weg.** Im Verzeichnis stehen nur Teamname, Logo, Größe und Land. Veröffentlicht hier weder Einreichungen noch Namen, Einladungscodes oder Protokolle.

- **Webportal**　Die Teamleitung registriert sich mit dem Einladungscode des Veranstalters, trägt Teamname, Größe und Mitglieder ein und wählt ein Logo oder lädt ein quadratisches Bild hoch. Weitere Mitglieder nutzen den separaten Teamcode der Teamleitung.
- **Privates GitHub-Repository**　Legt ein eigenes privates Repository mit README auf `main` an. Aktiviert Issues und gebt `YushuoWang29` Schreibzugriff. Die Teamleitung trägt auf der Turnierseite die Repository-URL, die Teamdaten und den Einladungscode ein und erstellt das verschlüsselte Issue im eigenen Repository. Bewahrt den Code auf und verwendet weiterhin dasselbe Konto. Prüft nach der Freigabe unter **Commits** den Status **KINETIK Arena / Registration**.

### Projekt vorbereiten

1. Entpackt eine der beiden ZIP-Vorlagen in einem eigenen Ordner. Benennt die ZIP-Datei für den ersten Test in `team.zip` um. Das ZIP des gesamten Repositorys enthält auch die Website und besteht die Projektprüfung nicht.
2. Bearbeitet `decide` in `attack.py` und `defend.py` oder in den entsprechenden C++-Dateien. Beide Spieler laufen unabhängig voneinander. Die Beispiele zeigen Bilderkennung, Gehen, Schießen und Aufstehen. Für die Strategieentwicklung braucht ihr lokal weder ROS 2 noch Webots.
3. Führt im Ordner mit `arena.json` den Befehl `python3 check.py` aus, unter Windows alternativ `py check.py`. Das Skript prüft die Struktur und überschreibt eine vorhandene `team.zip` im übergeordneten Ordner. Sichert eure Versionen getrennt.

### Einreichen, testen und festlegen

Das Projekt-ZIP darf höchstens **2.048 Einträge** umfassen und **64 MiB** komprimiert sowie **256 MiB** entpackt belegen. Liefert alle zusätzlichen Abhängigkeiten für die Offline-Nutzung mit. Wenn Build-Dienst oder Simulation offline sind, bleiben die Aufträge in der Warteschlange. Behebt bei Fehlern zuerst die erste Ursache im Build-Protokoll und reicht eine korrigierte Version ein.

| Schritt | Webportal | Privates GitHub-Repository |
| --- | --- | --- |
| Einreichen | Ladet das ZIP im Teambereich mit Versionsnamen und Notizen hoch. Ein erfolgreicher Build fordert automatisch ein Baseline-Spiel an. Für eine manuelle Buchung den Haken entfernen. | Legt im Stammverzeichnis von `main` entweder `team.zip` oder die Quelldateien mit `arena.json` ab. Auch das Repository-Archiv ist auf 64 MiB begrenzt. Der Dienst liest nach dem laufenden Auftrag den neuesten Commit. Zwischenstände können übersprungen werden. |
| Ergebnisse | Öffnet das Build-Protokoll der Version. Filtert die bisherigen Testspiele nach Version, um Aufzeichnungen und Protokolle zu finden. Das MP4 ist nach dem Export verfügbar. | Unter **Commits → Details** oder **Releases** findet ihr `build.log`, nach Spielende auch `replay.mp4`, `team.log` und `result.json`. |
| Versionswahl durch die Teamleitung | Wählt **Turnierversion festlegen**. Prüft den Versionsnamen und die Prüfsumme vor der Bestätigung. | Gebt im Teambereich die **40-stellige Commit-ID** und den ursprünglichen Einladungscode ein. Erstellt das Issue im eigenen Repository mit dem Anmeldekonto. Prüft den Erfolg unter **KINETIK Arena / Tournament**. Die automatischen Testspiele enden damit. |

**Die Versionswahl ist endgültig.** Die Version muss ein Baseline-Spiel über **300 Sekunden** und etwaige Entscheidungsrunden vollständig beendet haben. Auch eine Niederlage zählt. Mit der Bestätigung durch die Spielleitung sind Teamdaten und Mitgliederliste gesperrt. Nur bestätigte Teams werden ausgelost.

**Auf beiden Spielfeldhälften wird gleichzeitig gespielt.** Jedes Team stellt einen Angreifer und einen Verteidiger. Jede Hälfte hat einen eigenen Ball. Nach einem Tor wird nur die betroffene Hälfte zurückgesetzt. Die reguläre Spielzeit beträgt 300 Simulationssekunden. Die Ballposition wird aus Kamerabildern bestimmt. Robotermodell, Sensoren, Physik und Motorgrenzen sind einheitlich. Offizielle Spiele laufen autonom mit der festgelegten Turnierversion.
