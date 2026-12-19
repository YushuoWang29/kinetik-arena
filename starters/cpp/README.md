# KINETIK Arena · Player SDK v1
**Python 3.10 · C++17 · Linux x86-64**  
[中文](#中文) · [English](#english) · [Deutsch](#deutsch)

## 中文

### 第一次提交

1. 从官网下载一个模板，解压到单独的文件夹。第一次直接提交原版，验证自己的操作流程。
2. 打开 `attack.py` 和 `defend.py`，或 C++ 版的 `attack.cpp` 和 `defend.cpp`。参赛代码在 `decide` 中，每次收到一帧返回一条指令。两名球员独立运行。
3. 在模板文件夹执行 `python3 check.py`，Windows 可使用 `py check.py`。脚本检查文件结构，生成或替换上一级的 `team.zip`。提交前请先移走同名旧包。
4. 登录队伍页上传 `team.zip`。平台自动在隔离环境编译、检查依赖，并用两帧图像分别试跑进攻和防守。构建通过后选择该版本挑战官方队伍。提交新版本会保留旧版本，队长在正式赛前锁定一个版本。
5. 若失败，先读最早出现的文件名和行号。程序日志写到 `stderr`，保留 `stdout` 给 SDK。试跑通过只说明接口能响应，实战能力请通过练习确认。

### 一次改动

在进攻入口的 `decide` 末尾，找到给 `speed` 赋值的那一行。只把其中的 `.15` 改成 `.12`，保留 `kick` 中的参数。重新打包后，比较两版接近球的用时和带球时的稳定性。

进攻示例会把球带向球门一侧。进入近射位置后，机器人停步 **1.2 秒**，再次看清球且仍对准球门才射门。短暂失去球时继续向前，随后朝最后看见球的一侧转头找球。防守示例沿门线横移，看不到球且视觉记忆过期后改为跟随对手。

可替换 `vision.py` 或 `vision.hpp`。示例使用 BGRA 图像、焦距、头部关节角和 IMU 姿态估算球相对本机的位置。遮挡、场线和机器人部件都可能造成误判。

### 文件与依赖

- ZIP 根目录直接放 `arena.json` 和两个入口文件，保留模板中的 SDK 和用到的模块。文件名仅用 ASCII 字母、数字、下划线、短横线、加号、波浪号和非开头的点。禁止符号链接。压缩后不超过 **64 MiB**，解压后不超过 **256 MiB**，最多 **2,048** 项。
- Python 用 `vendor/wheels/*.whl` 放离线依赖及其全部依赖。选择兼容 **CPython 3.10 / Linux x86-64** 的 wheel。基础镜像安装 Python 标准库、NumPy 和 OpenCV 的 Python 包。
- C++ 支持 `shared/*.cpp`、`vendor/include/` 和 `vendor/lib/*.a`。权重和配置文件可放 `models/` 与 `config/`。文件使用相对路径，项目目录只读，临时数据写入 `/tmp`。容器没有外网、ROS 访问权限或默认 GPU 配额。

## English

### First submission

1. Download one template and unpack it into a dedicated folder. Upload the unchanged template first to check your workflow.
2. Open `attack.py` and `defend.py`, or `attack.cpp` and `defend.cpp`. Each player runs in a separate process. Edit `decide` to return one command per observation.
3. Run `python3 check.py` in this folder, or `py check.py` on Windows. This checks the structure and writes `team.zip` one level up. Move any previous file of that name before running the check.
4. Upload `team.zip` to your team page. The platform builds it offline, checks dependencies and runs both roles on two test frames. Select a successful version to challenge the baseline. Each upload creates a new version. The captain locks one version before the tournament.
5. If the build fails, find the earliest file and line number in the log. Send debug messages to `stderr` and reserve `stdout` for the SDK. Use practice matches to assess performance.

### One experiment

Find the assignment to `speed` near the end of the attacker's `decide` function. Change `.15` to `.12` on that line only. Leave the `kick` parameters unchanged. Repack and compare how quickly each version reaches the ball and how steadily it dribbles.

The attacker dribbles towards one side of the goal. At close range it stops for **1.2 seconds** and shoots only if it sees the ball again while still facing the goal. After losing sight of the ball, it moves forward briefly and then turns its head towards the side where it last saw the ball. The defender moves along the goal line and tracks the opponent once the visual estimate expires.

You can replace `vision.py` or `vision.hpp`. The detector estimates the ball position relative to the player using BGRA images, focal length, head joint angles and IMU orientation. Occlusions, pitch lines and robot parts can cause mistakes.

### Files and dependencies

- Put `arena.json` and both entries directly at the ZIP root. Include the SDK and your imported modules. Use ASCII letters, digits, underscores, hyphens, plus signs, tildes and non-leading dots. No symlinks. The limits are **64 MiB** compressed, **256 MiB** expanded and **2,048** entries.
- Put all offline Python wheels, including transitive dependencies, in `vendor/wheels/`. Target **CPython 3.10 / Linux x86-64**. The image includes the Python standard library, NumPy and Python OpenCV.
- C++ uses `shared/*.cpp`, `vendor/include/` and `vendor/lib/*.a`. Use relative paths for `models/` and `config/`. The project is read-only. Write scratch data to `/tmp`. Player containers have no network, ROS access or default GPU allocation.

## Deutsch

### Erste Abgabe

1. Eine Vorlage herunterladen und in einem eigenen Ordner entpacken. Zuerst die unveränderte Vorlage einreichen, um den Ablauf zu prüfen.
2. `attack.py` und `defend.py` oder `attack.cpp` und `defend.cpp` öffnen. Beide Spieler laufen in getrennten Prozessen. Die Funktion `decide` liefert für jede Beobachtung einen Befehl.
3. Im Ordner der Vorlage `python3 check.py` ausführen, unter Windows auch `py check.py`. Das Skript prüft die Struktur und erstellt `team.zip` im übergeordneten Ordner. Eine ältere Datei mit demselben Namen vorher verschieben.
4. `team.zip` auf der Teamseite hochladen. Die Plattform baut das Projekt offline, prüft die Abhängigkeiten und testet beide Rollen mit zwei Bildern. Mit einer erfolgreichen Version kann das Team gegen die Baseline antreten. Jede Abgabe erhält eine neue Version. Die Teamleitung legt vor dem Turnier eine Version fest.
5. Bei Fehlern zuerst nach der ersten Datei und Zeilennummer im Protokoll suchen. Debugmeldungen gehören nach `stderr`. Der SDK-Datenstrom läuft über `stdout`. Die Spielstärke lässt sich im Training beurteilen.

### Erster Versuch

Am Ende von `decide` im Angriff die Zuweisung an `speed` suchen. Nur in dieser Zeile `.15` durch `.12` ersetzen. Die Parameter für `kick` unverändert lassen. Das Paket neu erstellen und vergleichen, wie schnell beide Versionen den Ball erreichen und wie stabil sie dribbeln.

Der Angreifer dribbelt auf eine Torseite zu. In Schussposition hält er **1,2 Sekunden** an und schießt nur, wenn er den Ball erneut erkennt und weiterhin aufs Tor ausgerichtet ist. Verliert er den Ball aus dem Blick, geht er kurz weiter und dreht dann den Kopf zur Seite, auf der er den Ball zuletzt gesehen hat. Der Verteidiger bewegt sich entlang der Torlinie und folgt dem Gegner, sobald die letzte Schätzung der Ballposition veraltet ist.

Die Ballerkennung in `vision.py` oder `vision.hpp` kann ersetzt werden. Sie schätzt die Ballposition relativ zum Roboter anhand des BGRA-Bildes, der Brennweite, der Kopfgelenkwinkel und der IMU-Orientierung. Verdeckungen, Feldlinien und Roboterteile können die Erkennung stören.

### Dateien und Abhängigkeiten

- `arena.json` und beide Einstiegspunkte direkt ins ZIP-Stammverzeichnis legen. SDK und benötigte Module mitliefern. ASCII-Buchstaben, Ziffern, Unterstriche, Bindestriche, Pluszeichen, Tilden und Punkte außer am Anfang verwenden. Keine symbolischen Links. Maximal **64 MiB** komprimiert, **256 MiB** entpackt und **2.048** Einträge.
- Alle Python-Wheels einschließlich indirekter Abhängigkeiten in `vendor/wheels/` ablegen. Zielplattform ist **CPython 3.10 / Linux x86-64**. Die Python-Standardbibliothek, NumPy und OpenCV für Python sind vorinstalliert.
- C++ nutzt `shared/*.cpp`, `vendor/include/` und `vendor/lib/*.a`. Relative Pfade für `models/` und `config/` verwenden. Das Projekt ist schreibgeschützt. Temporäre Dateien in `/tmp` speichern. In den Spielercontainern gibt es keinen Netzwerkzugang, keinen ROS-Zugriff und standardmäßig keine GPU.

## API

### 输入 · Observations · Beobachtungen

| Field | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `epoch` | 本侧进攻序号，变化时清理旧状态。0 为启动试帧 | Reset memory on each change. 0 is a startup probe | Bei Änderung Zustand zurücksetzen. 0 ist ein Starttest |
| `elapsed` | 全场仿真秒数 | Simulation seconds | Simulationszeit in Sekunden |
| `me`, `opponent` | 同半场两台机器人的 [x, y, 航向] | Both local players [x, y, yaw] | Beide Spieler der Feldhälfte [x, y, Gierwinkel] |
| `goal` | 本侧球门中心 [x, y] | Goal centre on this half [x, y] | Tormitte dieser Hälfte [x, y] |
| `imu` | 横滚、俯仰、航向 | Roll, pitch, yaw | Roll-, Nick-, Gierwinkel |
| `joints` | 20 个实测关节角 | 20 measured joint angles | 20 gemessene Gelenkwinkel |
| `image`, `width`, `height`, `focal` | BGRA 字节、宽、高、焦距，单位为像素 | BGRA bytes, width, height, focal length in pixels | BGRA-Bytes, Breite, Höhe, Brennweite in Pixeln |

### 输出 · Actions · Befehle

| Field | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `walk` | 前进、向左、自转 [m/s, m/s, rad/s] | Forward, left, turn | Vorwärts, links, drehen |
| `head` | 颈部偏航、头部俯仰，向下为负 | Yaw, pitch. Down is negative | Gieren, nicken. Nach unten negativ |
| `kick` | 本机坐标下的球位 x、y 与射门偏航角，球距小于 0.5 m | Local ball x, y and kick yaw. Range below 0.5 m | Ballposition x, y im Roboterrahmen und Schusswinkel. Abstand unter 0,5 m |
| `stand` | 趴倒用 front，仰倒用 back | front for face down, back for face up | front bei Bauchlage, back bei Rückenlage |
| `joints` | 单独发送 20 个关节目标，不与其它指令组合 | Send 20 targets alone | 20 Sollwinkel als einzigen Befehl senden |

**单位 · Units · Einheiten** — m, rad.  
**关节顺序 · Joint order · Reihenfolge** — neck, head, L_arm_1…3, R_arm_1…3, L_leg_1…6, R_leg_1…6.

```python
# Python
return {"walk": [0.05, 0.0, 0.0], "head": [0.0, -0.5]}
```

```cpp
// C++17
Command action;
action.walk = V3{0.05, 0., 0.};
action.head = V2{0., -0.5};
return action;
```
