"""Start the six motion stacks, each under an independent ROS namespace."""
import json
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription, LaunchService
from launch.actions import EmitEvent, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch_ros.actions import Node

PROJECT = Path(__file__).resolve().parents[1]/"model"
PLAYERS = "ra rw rd ba bw bd".split()


def description():
    desc = Path(get_package_share_directory("kinetik_urdf"))
    urdf = (desc/"urdf"/"kinetik_urdf.urdf").read_text()
    srdf = (desc/"config"/"kinetik_urdf.srdf").read_text()
    actions = []
    # Use one fixed gait for all players. r1.yaml and b1.yaml are identical.
    base = str(PROJECT/"config"/"r1.yaml")
    profile = json.loads((PROJECT/"config/shortstep.json").read_bytes())
    gait = {"walking."+name: value for name,value in profile.items()}
    for name in PLAYERS:
        motion = Node(package="soccerx_motion", executable="motion_node",
                      namespace=name, output="screen",
                      parameters=[base, dict(use_sim_time=True, robot_description=urdf,
                                              robot_description_semantic=srdf,
                                              startup_hold=.04, optimization_lockstep=True, **gait)])
        # The referee provides poses. No player consumes ROS TF or needs a
        # state publisher. Drive IK directly from the 8 ms simulation clock.
        actions.append(RegisterEventHandler(OnProcessExit(
            target_action=motion,
            on_exit=[EmitEvent(event=Shutdown(reason=f"Lost {name} motion stack"))])))
        actions.append(motion)
    return LaunchDescription(actions)


if __name__ == "__main__":
    service = LaunchService()
    service.include_launch_description(description())
    raise SystemExit(service.run())
