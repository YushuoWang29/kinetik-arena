# 3v3 本机环境 · Local setup · Lokale Einrichtung

在仓库或完整运行包的根目录执行命令。首次安装需联网并能使用 **sudo**。建议把工程放到 `~/kinetik` 等没有空格、冒号的目录，预留 **10 GB**。请先退出 Conda 和其他 ROS 工作区。只运行你信任的本地策略。

Run from the kit root on **Ubuntu 22.04 amd64**. Choose a path without spaces or colons. Allow about **10 GB** of free disk space. The first installation requires internet access and sudo privileges. Use a fresh shell outside Conda or other ROS workspaces. Run trusted team code only.

Alle Befehle im Stammverzeichnis des Pakets unter **Ubuntu 22.04 amd64** ausführen. Einen Pfad ohne Leerzeichen oder Doppelpunkte wählen und etwa **10 GB** freihalten. Für die erste Installation sind Internetzugang und sudo erforderlich. Eine neue Shell ohne Conda und andere ROS-Umgebungen verwenden. Nur vertrauenswürdigen Teamcode ausführen.

## 安装与检查 · Installation · Einrichtung

```bash
bash install.sh
bash doctor.sh
bash run.sh runs/first-check --red low --blue medium --seconds 10 --headless
bash run.sh runs/first-game --red high --blue medium
```

**Ready.** 表明依赖检查通过。第三条命令验证六机仿真，第四条在 Webots 窗口中运行 300 秒仿真比赛。每场换一个新目录，避免覆盖旧结果。选手程序入口见[主指南](../README.md)。

**Ready.** confirms dependency checks. The third command tests the six-player simulation. The fourth opens Webots for a 300-second match. Pick a new output folder on every run. See the [main guide](../README.md) for playing your own team.

**Ready.** bestätigt die Prüfung der Abhängigkeiten. Der dritte Befehl testet sechs Roboter. Der vierte startet ein Spiel über 300 Simulationssekunden im Webots-Fenster. Für jedes Spiel einen neuen Ausgabeordner verwenden. Eigene Teams sind in der [Hauptanleitung](../README.md) beschrieben.

| 组件 · Component · Komponente | 版本和来源 · Version and source · Version und Quelle |
| --- | --- |
| Python / C++ | System Python 3.10, Pillow, NumPy, GNU C++17, CMake, colcon |
| ROS | ROS 2 Humble, MoveIt 2 KDL, Fast DDS, [APT packages](packages.txt) |
| Webots | [R2025a Linux x86-64](https://github.com/cyberbotics/webots/releases/download/R2025a/webots-R2025a-x86-64.tar.bz2), [assets](assets.json), [credits](NOTICE.md) |
| OpenGL | X11 / XWayland desktop or Xvfb, Mesa for software rendering |
| Game | [3v3 referee](trio/match.py), [levels](trio/levels.py), [gait](model/config/shortstep.json), [ROS motion](../ros/src/soccerx_motion/src/motion_node.cpp) |

## 下载与重装 · Downloads · Downloads

安装器用临时 APT 源安装软件包，不改写系统源配置。默认使用 Ubuntu 官方源和 ROS 2 官方签名源。若本地网络受限，可以选择一条合适的命令重新安装。只要系统包已就绪，重新构建可用最后一条命令。所有外部下载校验均须通过。

APT installs system packages using a temporary source list. The defaults are the Ubuntu and ROS 2 signed upstream repositories. If a mirror is unreachable, choose an alternative below. Use the final command for rebuilds once all packages are installed. Keep checksum verification enabled.

APT installiert Systempakete mit einer temporären Quellenliste. Voreingestellt sind die signierten Ubuntu- und ROS-2-Paketquellen. Bei Bedarf einen anderen Spiegel wählen. Die letzte Zeile baut das Projekt mit bereits installierten Systempaketen neu. Prüfsummen beibehalten.

```bash
# Ubuntu and ROS 2 mirrors in China
ARENA_UBUNTU_MIRROR=https://mirrors.tuna.tsinghua.edu.cn/ubuntu ARENA_ROS_MIRROR=https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu bash install.sh

# ROS 2 mirror only
ARENA_ROS_MIRROR=https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu bash install.sh

# Rebuild with one compiler job
ARENA_BUILD_JOBS=1 bash install.sh --build-only
```

| 网络受限时预存文件 · Preload · Vorab laden | 目标路径 · Destination · Ziel |
| --- | --- |
| [ROS archive public key](https://raw.githubusercontent.com/ros/rosdistro/master/ros.key) | `.deps/ros.key` |
| Webots R2025a Linux archive | `.deps/webots-R2025a-x86-64.tar.bz2` |
| [Four upstream assets](assets.json) | `runtime/model/vendor/` + each JSON key, including `projects/` |

## 排障 · Troubleshooting · Fehlersuche

| 现象 · Symptom · Problem | 处理 · Remedy · Lösung |
| --- | --- |
| 显示错误 · No display · Keine Anzeige | `bash run.sh runs/no-display --headless --seconds 10` |
| 已安装 Webots · Existing Webots · Vorhandenes Webots | `export WEBOTS_HOME=/usr/local/webots` in each shell before install and run. R2025a only. Use `unset WEBOTS_HOME` for the bundled installer. |
| 内存紧张 · Low memory · Speichermangel | `ARENA_BUILD_JOBS=1 bash install.sh --build-only` |
| 端口占用 · Port busy · Port belegt | `ROS_DOMAIN_ID=77 bash run.sh runs/other --headless` |
| 检查失败 · Failure · Fehler | `bash doctor.sh`, then inspect `motion.log`, `webots.log` and `failed` if present in the output folder. |
| 比分和轨迹 · Score and state · Ergebnis und Verlauf | `outcome.json`, `game.jsonl` |

### 录像 · Recording · Aufnahme

使用额外磁盘空间。Extra storage required. Zusätzlicher Speicherplatz erforderlich.

```bash
bash run.sh runs/film --red medium --blue high --headless --capture 40 --seconds 15
cd runs/film
python3 - <<'PY'
from pathlib import Path
for i, p in enumerate(sorted(Path("snapshots").glob("*.jpg"), key=lambda p: int(p.stem))):
    dst = Path(f"frame-{i:05}.jpg")
    if not dst.exists():
        dst.symlink_to(p)
PY
ffmpeg -framerate 25 -i 'frame-%05d.jpg' -c:v libx264 -pix_fmt yuv420p film.mp4
```
