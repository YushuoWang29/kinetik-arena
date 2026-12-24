# KINETIK Arena · 3v3

[中文](README.md) · [English](EN.md) · [Deutsch](DE.md) · [赛事官网](https://yushuowang29.github.io/kinetik-arena/?lang=zh) · [规则书](docs/rulebook-zh.pdf) · [球员接口](PLAYER_API.md)

**一个函数控制一支球队。** 打开 [Python](starters/python/team.py) 或 [C++](starters/cpp/team.cpp)，修改 `decide` 就可以指挥两名前锋和门将。六台机器人共用一个球。门将、跑位、传球、射门都由你决定，步态与倒地起身由运行环境处理。

## 1 · 准备 Ubuntu

使用 **Ubuntu 22.04 x86_64**，预留约 **10 GB** 磁盘空间。第一次安装需要联网和 sudo 权限。请用普通用户打开新终端，退出 Conda 和其他 ROS 工作区。用本地可信代码即可练习，无需注册、邀请码或云主机。

**已下载 ZIP** 时，只解压一个包到主目录。每个下载都带有运行环境源码、两份模板和三档对手。打开解压后包含 `arena.py` 的目录，在此处启动终端。路径中不要有空格或冒号，直接进入第 2 步。

**从 GitHub 开始** 时，在终端执行以下命令。

```bash
sudo apt update
sudo apt install -y git
git clone --depth 1 https://github.com/YushuoWang29/kinetik-arena.git ~/kinetik
cd ~/kinetik
```

## 2 · 安装并检查

```bash
bash install.sh
python3 arena.py check python cpp
```

第一条安装系统依赖，下载并校验 **Webots R2025a** 和场景资源，构建 **ROS 2 Humble** 运动节点并自动运行 `doctor.sh`。看到 **Ready.** 后执行第二条。两个 **PASS** 表示 Python 与 C++17 各完成五帧输入输出检查，尚未启动仿真。只改策略时无需重装。软件源连接失败时，请用[国内镜像安装命令](runtime/SETUP.md)重试。

## 3 · 与 baseline 开赛

挑一行运行。**第一个队名为红队，第二个为蓝队。** 先试 30 秒，去掉 `--seconds 30` 即为完整的 **5 分钟仿真赛**。Webots 窗口会在比赛结束后自动关闭，终端输出比分。

| 对阵 | 命令 |
|---|---|
| Python · 初级 | `python3 arena.py play python low --seconds 30` |
| C++ · 中级 | `python3 arena.py play cpp medium --seconds 30` |
| Python · 高级 | `python3 arena.py play python high` |
| C++ · 高级 | `python3 arena.py play cpp high` |
| Python · C++ | `python3 arena.py play python cpp` |
| 两支官方队 | `python3 arena.py play medium high` |

没有图形桌面时加 `--headless`。每场在 `runs/` 下自动新建时间戳目录。`outcome.json` 是比分和耗时，`game.jsonl` 记录六名球员、球、指令、进球与复位。`settings.json` 的 `teams` 记录双方身份及自编策略入口文件的 SHA-256。图形模式较慢时用 `--headless` 跑分。命令行练习允许平局，不会自动进入淘汰赛加时。

## 4 · 写自己的球队

复制整个模板目录以保留 SDK。下面以 Python 为例。C++ 将 `starters/python` 换成 `starters/cpp`，程序会自动编译。不要直接启动 `team.py` 或 `team.cpp`，单独启动的程序会等待比赛输入。

```bash
cp -r starters/python my_team
python3 arena.py check ./my_team
python3 arena.py play ./my_team medium --seed 3
```

从修改接应点开始。把 `decide` 里接应队员的 `s.bx-.36` 改成 `s.bx+.30`，保存后重新执行最后两行，观察他是否从球后接应变成前插。己方始终向 **+X** 进攻。不要往标准输出打印调试信息，日志写到标准错误。

- [Python](starters/python/README.md) · [C++17](starters/cpp/README.md) · [坐标、字段与动作限制](PLAYER_API.md)
- [三档 baseline 与对战](BASELINE.md) · [依赖清单](runtime/packages.txt)
- [安装排障、换源、录像](runtime/SETUP.md) · [第三方资源](runtime/NOTICE.md)

遇到问题先运行 `bash doctor.sh`。看不到窗口时试 `python3 arena.py play python low --headless --seconds 5`。编译错误请看终端中的文件名和行号。启动异常时检查该场目录中的 `webots.log`、`motion.log` 和本队的 `red.log` 或 `blue.log`。
