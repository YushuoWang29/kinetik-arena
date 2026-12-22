# Player API v1 · 球员接口 · Spielerschnittstelle

[Python](starters/python/) · [C++17](starters/cpp/) · [Home](README.md)

| | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `decide` | 进攻与防守各运行一个独立进程。根据当前帧返回动作 | Each player runs separately. Return an action for each observation | Die Spieler laufen getrennt. Liefert pro Beobachtung einen Befehl zurück |
| `vision` | 用摄像头找球。可以替换视觉算法，输入没有球的真值 | Detect the ball in the image. Replace the vision module freely. No ball coordinates are supplied | Erkennt den Ball im Kamerabild. Das Vision-Modul ist austauschbar. Es gibt keine vorgegebenen Ballkoordinaten |
| `seq` | SDK 自动匹配帧号。标准输出仅供 SDK 回传指令 | The SDK echoes the frame ID. Reserve stdout for the SDK | Das SDK übernimmt die Bildnummer. Standardausgabe für das SDK freihalten |
| `stderr` | 调试信息写到标准错误。单条动作须为一行 JSON，含换行最多 4096 字节 | Log to stderr. One JSON line per action, at most 4096 bytes including the newline | Protokolle an stderr schicken. Pro Befehl eine JSON-Zeile mit höchstens 4096 Bytes einschließlich Zeilenumbruch |

## 工程与资源 · Project and limits · Projekt und Grenzen

| | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `arena.json` | 根目录清单，UTF-8，最多 4096 字节。只保留模板中的 `api` 和 `language` 两项 | UTF-8 manifest at the root, at most 4096 bytes. Keep only the starter’s `api` and `language` keys | UTF-8-Manifest im Stammverzeichnis, höchstens 4096 Bytes. Nur `api` und `language` aus der Vorlage verwenden |
| Python 3.10 | `attack.py` 和 `defend.py`。将额外依赖及其全部依赖包以 Linux x86-64 兼容的 wheel 放入 `vendor/wheels/` | `attack.py` and `defend.py`. Put compatible Linux x86-64 wheels for all extra and transitive dependencies in `vendor/wheels/` | `attack.py` und `defend.py`. Alle zusätzlichen und indirekten Abhängigkeiten als passende Linux-x86-64-Wheels unter `vendor/wheels/` ablegen |
| C++17 | `attack.cpp` 和 `defend.cpp` 分别编译，共享 `shared/*.cpp`、`vendor/include/` 和 `vendor/lib/*.a` | `attack.cpp` and `defend.cpp` build separately with `shared/*.cpp`, `vendor/include/` and `vendor/lib/*.a` | `attack.cpp` und `defend.cpp` werden getrennt mit `shared/*.cpp`, `vendor/include/` und `vendor/lib/*.a` gebaut |
| ZIP | 64 MiB 压缩、256 MiB 解压、2,048 项。使用普通文件，无软链接、加密或根目录下的 `bin/`、`deps/` | 64 MiB compressed, 256 MiB unpacked, 2,048 entries. Regular files only. No symlinks, encryption or top-level `bin/` or `deps/` | 64 MiB komprimiert, 256 MiB entpackt, 2.048 Einträge. Nur reguläre Dateien. Keine symbolischen Links, Verschlüsselung oder Ordner `bin/` und `deps/` auf oberster Ebene |
| CPU · RAM | 每个构建任务及每名球员各限 1 核计算额度、2 GiB 内存。离线运行，须能在无 GPU 条件下执行 | Each build and each player has a quota equivalent to one CPU core and 2 GiB RAM. Programs must work offline without a GPU | Pro Build und Spieler gilt ein Kontingent von einem CPU-Kern und 2 GiB RAM. Programme müssen offline ohne GPU laufen |
| `/tmp` | 工程目录只读，模型及配置用相对路径读取。临时数据写入 `/tmp` | The project directory is read-only. Read models and settings by relative path. Write temporary files to `/tmp` | Das Projektverzeichnis ist schreibgeschützt. Modelle und Einstellungen über relative Pfade lesen. Temporäre Daten unter `/tmp` ablegen |
| 120 s · 15 s | 离线构建上限 120 秒，两个角色分别用两帧做启动检查，每个角色限 15 秒 | Offline build limit 120 seconds. Each role has 15 seconds to answer two startup frames | Offline-Build bis 120 Sekunden. Jede Rolle hat 15 Sekunden für die Antwort auf zwei Testbilder |

### 最小清单 · Minimal manifests · Minimale Manifeste

**Python**

```json
{"api":1,"language":"python"}
```

**C++17**

```json
{"api":1,"language":"cpp"}
```

## 控制循环 · Control loop · Steuerung

### 输入 · Observations · Beobachtungen

| Field | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `epoch` | 本侧进攻序号，变化时重置本回合状态。0 为启动试帧，也要响应 | Local attempt number. Reset attempt state when it changes. Reply to the startup probe at 0 as well | Angriffsnummer der eigenen Hälfte. Bei Änderung den Zustand des Angriffs zurücksetzen. Auch auf den Starttest bei 0 antworten |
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
| `stand` | 趴倒用 `front`，仰倒用 `back`。不得同时请求 `kick` | `front` for face down, `back` for face up. Do not combine with `kick` | `front` bei Bauchlage, `back` bei Rückenlage. Nicht mit `kick` kombinieren |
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

### 诊断 · Troubleshooting · Fehlersuche

| Log | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `SyntaxError`, `error:` | 找到第一处出错的文件和行号，检查前一行的括号与标点 | Check the first reported file and line, including the line above it | Prüft die erste gemeldete Datei und Zeile sowie die Zeile davor |
| `ModuleNotFoundError` | 在 `vendor/wheels/` 补齐 Linux x86-64、CPython 3.10 的离线依赖 | Include all compatible offline wheels for Linux x86-64, CPython 3.10 in `vendor/wheels/` | Legt alle passenden Wheels für Linux x86-64 und CPython 3.10 unter `vendor/wheels/` ab |
| `undefined reference` | 检查 `shared/*.cpp` 和 `vendor/lib/*.a` 中的实现 | Check implementations in `shared/*.cpp` and `vendor/lib/*.a` | Prüft die Implementierungen in `shared/*.cpp` und `vendor/lib/*.a` |
| `Command sequence mismatch` | 保留模板的 `run`，移除额外标准输出 | Keep the starter’s `run` loop and remove extra stdout messages | Behaltet die Schleife `run` bei und entfernt zusätzliche Ausgaben auf stdout |
| `Kick target must be within 0.5 m` | 使用相对坐标，等平面距离严格小于 0.5 m 再射门 | Use robot-relative coordinates and wait until the planar distance is strictly below 0.5 m | Nutzt roboterrelative Koordinaten und wartet auf einen horizontalen Abstand unter 0,5 m |
| `stopped until next attempt` | 检查退出、超时或无效动作。故障球员本回合停控，下次本侧开球时平台尝试重启 | Check for a crash, timeout or invalid action. Control stops for this attempt. The platform tries to restart the player at the next local kick-off | Auf Absturz, Zeitüberschreitung oder ungültige Aktion prüfen. Die Steuerung fällt für diesen Angriff aus. Beim nächsten Anstoß dieser Hälfte wird ein Neustart versucht |

**时效 · Timing · Zeitgrenzen**

- **中文**　返回动作时，观测所属回合必须仍在进行，且观测经过的仿真时间不得超过 0.25 秒。过期动作会被丢弃。正常运行中，单次请求超过 2 秒现实时间未响应会触发停控。
- **English**　The action must refer to the current attempt and an observation at most 0.25 simulation seconds old. Older actions are discarded. During normal play, a request left unanswered for more than 2 seconds of real time stops player control.
- **Deutsch**　Der Befehl muss zum laufenden Angriff gehören. Die Beobachtung darf höchstens 0,25 Sekunden Simulationszeit zurückliegen. Ältere Befehle werden verworfen. Im laufenden Betrieb wird die Steuerung nach mehr als 2 Sekunden Echtzeit ohne Antwort gestoppt.
