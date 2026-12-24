"""Internal command sink. Reuse the real velocity, kick and DynUp action clients."""
import os
from pathlib import Path
import json
import math
from runner.ros_adapter import Agent as Motion, attitude

class Agent(Motion):
    def __init__(self,node,namespace):
        from rclpy.action import ActionClient
        from std_msgs.msg import String
        from geometry_msgs.msg import Twist
        from bitbots_msgs.action import Kick,DynUp
        self.node, self.name = node,namespace
        self.frame = self.epoch = self.handle = None
        self.active = self.busy = self.diagnostic = False
        self.generation = self.action_id = 0
        self.Kick,self.DynUp,self.Twist=Kick,DynUp,Twist
        self.vel=node.create_publisher(Twist,"cmd_vel",10)
        self.kicker=ActionClient(node,Kick,"kick")
        self.recover=ActionClient(node,DynUp,"dynup")
        self.state=node.create_subscription(String,"/match/state",self.receive,1)
        (Path(os.environ['ARENA_RUN_DIR'])/(namespace+'.ready')).touch()

    def receive(self,msg):
        frame=json.loads(msg.data)
        if frame['epoch']!=self.epoch:
            self.zero()
            self.fall = None
            self.prone_retry = False
            self.hold = 0
            self.epoch=frame['epoch']
        self.frame=frame

    def tick(self):
        if self.frame is None:
            return
        cmd=self.frame['cmd'][self.name]
        self.frame=None
        t=self.node.robot.getTime()
        roll,pitch,_=attitude(self.node.imu.getQuaternion())
        if t < self.hold or self.busy:
            return
        if math.cos(roll)*math.cos(pitch)<.52:
            self.fall = self.fall or t
            cmd={'walk':[0.,0.,0.]}
            prone=pitch>.6
            if prone and self.prone_retry and .24<t-self.fall<.72:
                # A hand can be pinned under the ribcage after a collision.
                # Free both elbows before the next attempt. No base movement.
                self.apply(cmd)
                self.motors(('L_arm_1','L_arm_2','L_arm_3','R_arm_1','R_arm_2','R_arm_3'),
                            (0.,1.25,2.1,0.,-1.25,-2.1))
                return
            if t-self.fall>.24:
                self.prone_retry=prone
                cmd={'stand':'front' if prone else 'back'}
                # Action completion is signalled by Motion.busy. Only debounce
                # a rejected request, never block walking for another 4.5 s.
                self.hold=t+.32
                self.fall=None
        else:
            self.fall=None
            self.prone_retry=False
        self.foot_speed=cmd.get('kick_speed',1.)
        self.apply(cmd)

    def send_action(self,client,goal):
        if client is self.kicker:
            goal.kick_speed=self.foot_speed
        super().send_action(client,goal)

    def close(self):
        self.kicker.destroy()
        self.recover.destroy()
