#!/usr/bin/env bash
set -eo pipefail
source "$(dirname "$0")/runtime/env.sh"
cd "$KIT"
/usr/bin/python3 - <<'PY'
from pathlib import Path
import sys,os,json,hashlib
assert sys.version_info[:2]==(3,10),sys.version
import launch,launch_ros,rclpy,numpy
from PIL import Image
from ament_index_python.packages import get_package_prefix
from bitbots_msgs.action import DynUp, Kick
from bitbots_msgs.msg import JointCommand
from rosgraph_msgs.msg import Clock
from std_srvs.srv import Trigger
from motion import description
from levels import LEVELS
from play import stage
from jersey import roster
from tempfile import TemporaryDirectory
from types import SimpleNamespace
assert len(description().entities)==12
assert len(LEVELS)==3
assert os.access(Path(get_package_prefix("soccerx_motion"))/"lib/soccerx_motion/motion_node",os.X_OK)
assert list((Path(get_package_prefix("moveit_kinematics"))/"lib").glob("*kdl*kinematics*.so"))
assert Path(os.environ['WEBOTS_HOME'],"lib/controller/python/controller/__init__.py").is_file()
for rel,v in json.loads(Path('runtime/assets.json').read_text()).items():
    assert hashlib.sha256((Path('runtime/model/vendor')/rel).read_bytes()).hexdigest()==v['sha256'],rel
with TemporaryDirectory() as project:
    opts=SimpleNamespace(width=1280,motor=2.,torque=1.6,drag=.18,
                         numbers=roster('ra rw rd ba bw bd'.split(),0))
    world=stage(Path(project),opts).read_text()
    assert world.count('controller "arena_player"')==6 and 'DEF BALL' in world
print('ROS 2, motion, baseline, generated world and model assets OK')
PY
xvfb-run -a glxinfo -B |grep -E 'OpenGL renderer|OpenGL version'
timeout 35 xvfb-run -a "$WEBOTS_HOME/webots" --version 2>&1 |grep R2025a
echo 'Ready.'
