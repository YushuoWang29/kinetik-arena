# Player API v1 · 球员接口 · Spielerschnittstelle

[Python](starters/python/) · [C++17](starters/cpp/) · [Home](README.md)

| | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `decide` | 进攻与防守各运行一个独立进程。根据当前帧返回动作 | Each player runs separately. Return an action for each observation | Die Spieler laufen getrennt. Liefert pro Beobachtung einen Befehl zurück |
| `vision` | 用摄像头找球。可以替换视觉算法，输入没有球的真值 | Detect the ball in the image. Replace the vision module freely. No ball coordinates are supplied | Erkennt den Ball im Kamerabild. Das Vision-Modul ist austauschbar. Es gibt keine vorgegebenen Ballkoordinaten |
| `seq` | SDK 自动匹配帧号。标准输出仅供 SDK 回传指令 | The SDK echoes the frame ID. Reserve stdout for the SDK | Das SDK übernimmt die Bildnummer. Standardausgabe für das SDK freihalten |
| `stderr` | 调试信息写到标准错误。单条动作须为一行 JSON，含换行最多 4096 字节 | Log to stderr. One JSON line per action, at most 4096 bytes including the newline | Protokolle an stderr schicken. Pro Befehl eine JSON-Zeile mit höchstens 4096 Bytes einschließlich Zeilenumbruch |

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

### 诊断 · Troubleshooting · Fehlersuche

| Log | 中文 | English | Deutsch |
| --- | --- | --- | --- |
| `SyntaxError`, `error:` | 找到第一处出错的文件和行号，检查前一行的括号与标点 | Check the first reported file and line, including the line above it | Prüft die erste gemeldete Datei und Zeile sowie die Zeile davor |
| `ModuleNotFoundError` | 在 `vendor/wheels/` 补齐 Linux x86-64、CPython 3.10 的离线依赖 | Include all compatible offline wheels for Linux x86-64, CPython 3.10 in `vendor/wheels/` | Legt alle passenden Wheels für Linux x86-64 und CPython 3.10 unter `vendor/wheels/` ab |
| `undefined reference` | 检查 `shared/*.cpp` 和 `vendor/lib/*.a` 中的实现 | Check implementations in `shared/*.cpp` and `vendor/lib/*.a` | Prüft die Implementierungen in `shared/*.cpp` und `vendor/lib/*.a` |
| `Command sequence mismatch` | 保留模板的 `run`，移除额外标准输出 | Keep the starter’s `run` loop and remove extra stdout messages | Behaltet die Schleife `run` bei und entfernt zusätzliche Ausgaben auf stdout |
| `Kick target must be within 0.5 m` | 使用相对坐标，等平面距离严格小于 0.5 m 再射门 | Use robot-relative coordinates and wait until the planar distance is strictly below 0.5 m | Nutzt roboterrelative Koordinaten und wartet auf einen horizontalen Abstand unter 0,5 m |
