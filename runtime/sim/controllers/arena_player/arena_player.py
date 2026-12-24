"""One trusted controller per Kinetik. Never import submission code here."""
import math
import json
import os
from pathlib import Path
import sys
import traceback

from controller import Robot


LEG_JOINTS = frozenset(f"{s}_leg_{i}" for s in "LR" for i in range(1, 7))


def complete_leg_target(msg):
    return (LEG_JOINTS.issubset(msg.joint_names)
            and all(map(math.isfinite, msg.velocities)))


def poll(executor, agent, node, at, guarded):
    # The motion node timestamps IK with the exact /clock step in lockstep.
    # Drain the normal four callbacks during actions, resets and camera ticks
    # so that state and action responses still precede the policy decision.
    early = (guarded and agent.active and not agent.busy
             and not getattr(node, "_arena_joint_override", False)
             and (node.counter + 1) % node.camera_stride != 0)
    previous = node.leg_stamp
    for count in range(1, 5):
        executor.spin_once(timeout_sec=0)
        # Never infer freshness from a timeout, a head goal, or a leg
        # message from the preceding step. Allow only nanosecond rounding.
        if (early and agent.active and not agent.busy
                and previous < node.leg_stamp and abs(at - node.leg_stamp) <= 1e-9):
            break
    return count


def main():
    name = sys.argv[1]
    if name not in ("ra", "rw", "rd", "ba", "bw", "bd"):
        raise ValueError("Invalid robot namespace")
    robot = Robot()
    import rclpy
    from soccerx_robot import Bridge, NAMES, stamp
    from sensor_msgs.msg import JointState
    from field_agent import Agent

    class PlayerBridge(Bridge):
        leg_stamp = -1.

        def command(self, msg):
            if not getattr(self, "_arena_joint_override", False):
                # Bridge.command sets last_command_stamp only on acceptance.
                # Isolate that acknowledgement from a previous head message.
                previous = self.last_command_stamp
                self.last_command_stamp = -1.
                super().command(msg)
                if self.last_command_stamp < 0:
                    self.last_command_stamp = previous
                elif complete_leg_target(msg):
                    self.leg_stamp = self.last_command_stamp

        def publish(self):
            # The adapter reads directly from the active camera. Avoid a second
            # full BGRA copy unless a trusted ROS monitor actually needs it.
            self.camera_enabled = False
            if (self.counter+1) % self.camera_stride == 0:
                self.camera_enabled = bool(self.camera_pub.get_subscription_count() or
                                           self.info_pub.get_subscription_count())
            if self.camera_enabled or self.imu_pub.get_subscription_count():
                return super().publish()
            # Motion needs joint feedback every 8 ms. Player observations read
            # the IMU directly. Only construct a ROS Imu if a monitor needs it.
            self.counter += 1
            values = [sensor.getValue() for sensor in self.joint_sensors]
            if all(map(math.isfinite, values)):
                self.joint_state.header.stamp = stamp(self.robot.getTime())
                self.joint_state.position = values
                self.joint_pub.publish(self.joint_state)

    rclpy.init(args=[])
    node = PlayerBridge(robot, name, camera_enabled=False)
    node.joint_state = JointState()
    node.joint_state.name = NAMES
    node.joint_sensors = tuple(node.sensors[n] for n in NAMES)
    period = int(os.environ["ARENA_CAMERA_MS"])
    node.camera_stride = period // node.step_ms
    node.camera.disable()
    executor = rclpy.executors.SingleThreadedExecutor()
    executor.add_node(node)
    agent = None
    try:
        agent = Agent(node, name)
        while robot.step(node.step_ms) != -1:
            poll(executor, agent, node, robot.getTime(), True)
            node.publish()
            agent.tick()
    finally:
        if agent:
            agent.close()
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    RUN = Path(os.environ["ARENA_RUN_DIR"])
    try:
        main()
    except Exception:
        (RUN/"failed").write_text(traceback.format_exc(), encoding="utf-8")
        raise
