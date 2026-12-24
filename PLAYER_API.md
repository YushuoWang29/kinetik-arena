# KINETIK Arena · 3v3

[中文](#zh) · [English](#en) · [Deutsch](#de) · [Python](starters/python/README.md) · [C++17](starters/cpp/README.md) · [安装 / Setup / Installation](README.md)

<a id="zh"></a>
## 中文

**每队只写一个 `decide(s)`。** 输入是一帧全场信息，输出按固定顺序给两名前锋和一名门将各一个动作。两名前锋可互换主攻和接应职责，无需改变数组顺序。入口分别是 [team.py](starters/python/team.py) 和 [team.cpp](starters/cpp/team.cpp)。本地启动器负责通信和编译。

1. **先判断位置。** 每队都从中点向 **+X** 进攻，面向对方球门时左侧为 **+Y**。己方球门中心为 `(-2.70, 0)`，对方为 `(2.70, 0)`。换成蓝队后，坐标、朝向、比分与双方顺序都会自动转换。无需再镜像。位置和球高用米，角度用弧度。可以直接读取球和全部六名球员，无需识别图像。
2. **再选择动作。** `go` 接受球场坐标，`walk` 和踢球参数相对机器人身体。先用 `local(p, s.bx, s.by)` 计算球在身前、身左的距离。想朝球门射门，应先调整身体朝向再踢。发出踢球请求后，能否触球取决于实际步态、距离和时机。倒地时返回 `walk()`，运行时自动尝试起身。
3. **处理时间。** 正常比赛每 **40 毫秒仿真时间** 调用一次，约 **25 Hz**。开球准备、进球停顿和复位时可能跳帧。请用相邻 `ms` 的差值推算速度。每轮从中圈重开后 `epoch` 增加，清空球速、传球目标和上次角色分配等缓存，避免把复位误判为快速移动。碰墙反弹期间沿用同一轮。
4. **检查返回值。** 参考[接口表](#api)。超出限幅、缺少某人的动作或输出非有限数都会让本地练习报错。用 `stderr` 打调试日志，`stdout` 专供 SDK。每个队伍进程首帧响应超时为 **10 秒**，后续每帧为 **2 秒**。这是排错保护，策略应尽快返回。

<a id="en"></a>
## English

**Write one `decide(s)` per team.** Each call provides the entire pitch. Return an action for each forward, then one for the keeper. The forwards can exchange tactical roles while retaining their array indices. Edit [team.py](starters/python/team.py) or [team.cpp](starters/cpp/team.cpp). The launcher handles communication and compilation.

1. **Read the pitch.** Both teams attack along **+X**, with **+Y** to the left when facing the opposing goal. Our goal centre is `(-2.70, 0)`, theirs is `(2.70, 0)`. The SDK already rotates positions and headings for blue and puts your team and score first. Distances and ball height are in metres, angles in radians. The ball and all six poses are available directly.
2. **Choose actions.** Give `go` a pitch target. Walking and kicking use the robot's local frame. Use `local(p, s.bx, s.by)` to find the ball's forward and left offsets. Face your target before kicking. Contact depends on distance, gait and timing. Return `walk()` for a fallen player while the runtime attempts recovery.
3. **Track time.** Decisions normally arrive every **40 ms of simulation time** (**25 Hz**). Kickoffs, goals and resets can introduce gaps. Use differences in `ms` for velocity estimates. Each centre restart increments `epoch`. Discard ball history, passing targets and role assignments when this happens. Rebounds keep the same epoch.
4. **Check your response.** The [API tables](#api) list all bounds. Missing actions, non-finite values or out-of-range commands stop local practice with an error. Send diagnostics to `stderr` and leave `stdout` to the SDK. The local watchdog waits **10 seconds** for the first reply and **2 seconds** thereafter. Return promptly to keep play smooth.

<a id="de"></a>
## Deutsch

**Schreibt eine Funktion `decide(s)` für das ganze Team.** Sie erhält den Zustand des gesamten Feldes. Gebt jeweils eine Aktion für beide Stürmer und danach eine für den Torwart zurück. Die Stürmer dürfen ihre Aufgaben tauschen, ihre Indizes bleiben gleich. Bearbeitet [team.py](starters/python/team.py) oder [team.cpp](starters/cpp/team.cpp). Das Startprogramm übernimmt Kommunikation und Kompilierung.

1. **Spielfeld lesen.** Beide Teams greifen in Richtung **+X** an. Beim Blick auf das gegnerische Tor zeigt **+Y** nach links. Die eigene Tormitte liegt bei `(-2.70, 0)`, die gegnerische bei `(2.70, 0)`. Für Blau werden Positionen und Winkel bereits gedreht. Das eigene Team und seine Tore stehen immer zuerst. Alle Entfernungen und die Ballhöhe sind in Metern angegeben, Winkel im Bogenmaß. Die Daten des Balls und aller sechs Spieler sind direkt verfügbar.
2. **Aktionen wählen.** `go` erwartet ein Ziel auf dem Feld. Geh- und Schussbefehle beziehen sich auf den Roboter. Mit `local(p, s.bx, s.by)` erhaltet ihr den Abstand nach vorne und nach links. Richtet den Spieler vor dem Schuss auf das Ziel aus. Der Ballkontakt hängt von Abstand, Gangphase und Zeitpunkt ab. Bei einem Sturz gebt ihr `walk()` zurück. Das System versucht automatisch aufzustehen.
3. **Zeit beachten.** Im laufenden Spiel erfolgt alle **40 ms Simulationszeit** ein Aufruf (**25 Hz**). Bei Anstößen, Toren und Neustarts entstehen Pausen. Nutzt die Differenz der `ms`-Werte für Geschwindigkeitsschätzungen. Bei jedem neuen Anstoß steigt `epoch`. Löscht dann gespeicherte Ballpositionen, Passziele und Rollenzuweisungen. Beim Abprallen an der Bande bleibt `epoch` gleich.
4. **Ausgabe prüfen.** Die [Tabellen](#api) zeigen die Grenzwerte. Fehlende Aktionen, nicht endliche Zahlen und ungültige Werte führen im lokalen Spiel zu einem Fehler. Verwendet `stderr` für Diagnosen und überlasst `stdout` dem SDK. Die lokale Zeitüberwachung wartet **10 Sekunden** auf die erste Antwort und danach jeweils **2 Sekunden**. Für ein flüssiges Spiel sollte eure Strategie schnell antworten.

<a id="api"></a>
## Frame · 输入 / Input / Eingabe

| Field | 中文 | English | Deutsch |
|---|---|---|---|
| `s.ms` | 全场已过毫秒数 | Elapsed match time in ms | Spielzeit in ms |
| `s.epoch` | 回合编号，从 0 开始 | Round index starting at 0 | Rundennummer ab 0 |
| `s.goals`, `s.against` | 己方、对方进球 | Goals for and against | Eigene Tore und Gegentore |
| `s.bx`, `s.by`, `s.height` | 球心位置、离地高度 | Ball centre and height | Ballmittelpunkt und Höhe |
| `s.us[0..2]` | 己方前锋、边锋、门将 | Our forward, wing, keeper | Eigener Stürmer, Flügelspieler, Torwart |
| `s.them[0..2]` | 对方，顺序相同 | Opponents in the same order | Gegner in gleicher Reihenfolge |
| `p.x`, `p.y` | 球员场上位置 | Player position | Spielerposition |
| `p.yaw` | 朝向，0 为 +X，左转为正 | Heading, 0 along +X, positive left | Blickrichtung, 0 entlang +X, links positiv |
| `p.up` | 站立判定 | Upright flag | Steht aufrecht |

## Actions · 动作 / Commands / Befehle

| SDK | 中文 | English | Deutsch |
|---|---|---|---|
| `local(p,x,y)` | 返回前向、左向距离 | Forward and left offsets | Abstand nach vorne und links |
| `go(p,x,y)` | 走向场上坐标 | Walk to a pitch point | Feldpunkt anlaufen |
| `walk()` | 零步速 | Zero walking velocity | Gehgeschwindigkeit null |
| `walk(forward,left,turn)` | 前进、左移、左转 | Forward, left, turn left | Vorwärts, links, Linksdrehung |
| `kick(left,speed)` | 左侧或右侧踢球，默认左侧、1.25 | Kick on left or right, default left at 1.25 | Links oder rechts schießen, Standard links mit 1,25 |

### 限幅 / Limits / Grenzwerte

| Action | Kind | x | y | ω / angle | speed |
|---|---:|---|---|---|---|
| `walk` | 0 | −0.24 … +0.54 m/s | −0.24 … +0.24 m/s | −3.2 … +3.2 rad/s | 0 |
| `kick` | 1 | 0.08 … 0.22 m | −0.14 … +0.14 m | −0.55 … +0.55 rad | 0.5 … 1.5 |

**踢球参数 / Kick parameters / Schussparameter** · `kick(true, 1.25)` → `[1, 0.13, 0.08, 0, 1.25]` · `kick(false, 1.25)` → `[1, 0.13, -0.08, 0, 1.25]` · Python 使用 `True` / `False`。

## 示例 / Examples / Beispiele

**守门员横向跟球 · Keeper tracking · Seitliches Verschieben des Torwarts**

在现有循环中替换门将的远距离防守分支。 · Replace the keeper's deep-guard branch inside the existing loop. · Ersetzt in der Schleife den Zweig für die Torverteidigung bei entferntem Ball.

```python
if i == 2 and s.bx > -1.96:
    target_y = max(-.56, min(.56, s.by * .45))
    _, left = local(p, -2.42, target_y)
    commands[i] = walk(0, max(-.20, min(.20, left * 2)), max(-1., min(1., -p.yaw)))
```

```cpp
if (i == 2 && s.bx > -1.96) {
    const double target_y = std::clamp(s.by * .45, -.56, .56);
    const double left = local(p, -2.42, target_y).second;
    out[i] = walk(0, std::clamp(left * 2, -.20, .20), std::clamp(-p.yaw, -1., 1.));
}
```

**底层协议 / Wire format / Datenformat** · [team_bridge.py](team_bridge.py) · [sdk.py](starters/python/sdk.py) · [sdk.hpp](starters/cpp/sdk.hpp)

```text
stdin  (31)  ms epoch goals against bx by height [x y yaw up] × 6
stdout (15)  [kind x y angle_or_turn speed] × 3
```

每次读取一行，输出一行并刷新，最多 2048 字节。 · Read one line, return one flushed line of up to 2048 bytes. · Eine Zeile lesen, eine Zeile mit höchstens 2048 Bytes ausgeben und den Puffer leeren.
