"""Private ROS2 domain for the referee, trusted controllers and SoccerX motion nodes."""
import json
import time

import rclpy
from rclpy.node import Node
from action_msgs.srv import CancelGoal
from builtin_interfaces.msg import Time
from geometry_msgs.msg import Pose, Twist
from rosgraph_msgs.msg import Clock
from std_msgs.msg import String
from std_srvs.srv import Trigger

import math

def quaternion(m):
    trace = m[0] + m[4] + m[8]
    if trace > 0:
        s = math.sqrt(trace + 1.0) * 2
        return [(m[7]-m[5])/s, (m[2]-m[6])/s, (m[3]-m[1])/s, s/4]
    i = max((0, 1, 2), key=lambda j: m[j*3+j])
    j, k = (i+1) % 3, (i+2) % 3
    s = math.sqrt(max(0., 1 + m[3*i+i]-m[3*j+j]-m[3*k+k])) * 2
    q = [0., 0., 0., 0.]
    q[i] = s/4
    q[j] = (m[3*i+j]+m[3*j+i])/s
    q[k] = (m[3*i+k]+m[3*k+i])/s
    q[3] = (m[3*k+j]-m[3*j+k])/s
    return q




class RosReferee:
    def __init__(self, names):
        rclpy.init(args=[])
        node = self.node = Node("arena_referee")
        self.state = node.create_publisher(String, "/match/state", 10)
        self.clock = node.create_publisher(Clock, "/clock", 10)
        self.poses = {p: node.create_publisher(Pose, f"/{p}/robot_pose", 10) for p in names}
        self.stop = {p: node.create_publisher(Twist, f"/{p}/cmd_vel", 10) for p in names}
        self.motion = {p: node.create_client(Trigger, f"/{p}/reset_motion") for p in names}
        self.cancel = {p: [node.create_client(CancelGoal, f"/{p}/{a}/_action/cancel_goal")
                           for a in ("dynup", "kick")] for p in names}
        self.pending = {}
        self.at = 0.
        self.step = 0

    def wait_ready(self):
        deadline = time.monotonic()+50
        for client in [*self.motion.values(), *(c for pair in self.cancel.values() for c in pair)]:
            if not client.wait_for_service(timeout_sec=max(.01, deadline-time.monotonic())):
                raise TimeoutError("Missing SoccerX service: " + client.srv_name)

    def publish(self, frame):
        self.state.publish(String(data=json.dumps(frame, allow_nan=False)))

    def reset(self, pair):
        for p in pair:
            self.stop[p].publish(Twist())
            # The original reset_motion service rejects a running kick or dynup.
            # Cancel those goals before retrying a reset, without stopping the other end.
            futures = [c.call_async(CancelGoal.Request()) for c in self.cancel[p]]
            self.pending[p] = (self.at, futures, None)

    def progress(self):
        for name, (start, cancels, future) in list(self.pending.items()):
            if self.at-start > 2.:
                raise TimeoutError(f"{name} motion reset did not complete")
            if not all(f.done() for f in cancels):
                continue
            if future is not None:
                if not future.done():
                    continue
                if future.result().success:
                    del self.pending[name]
                    continue
            self.stop[name].publish(Twist())
            self.pending[name] = (start, cancels, self.motion[name].call_async(Trigger.Request()))

    def tick(self, at, players):
        self.step += 1
        self.at = at
        ns = round(at*1e9)
        self.clock.publish(Clock(clock=Time(sec=ns//1_000_000_000, nanosec=ns%1_000_000_000)))
        if self.step % 10 == 0:
            for name, node in players.items():
                m = node.getPose()
                x, z, neg_y = m[3],m[7],m[11]
                q = quaternion(list(m[:3]) + [-v for v in m[8:11]] + list(m[4:7]))
                pose = Pose()
                pose.position.x, pose.position.y, pose.position.z = x, -neg_y, z
                pose.orientation.x, pose.orientation.y, pose.orientation.z, pose.orientation.w = q
                self.poses[name].publish(pose)
        for _ in range(4 if self.pending else int(self.step % 10 == 0)):
            rclpy.spin_once(self.node, timeout_sec=0)
        if self.pending:
            self.progress()
