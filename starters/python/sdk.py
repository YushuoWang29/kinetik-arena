"""KINETIK Arena player API v1. No ROS installation is required in your submission."""
import json
import math
import sys
from dataclasses import dataclass

# Fixed six-byte marker for protocol v1.
PROTOCOL_V1 = bytes.fromhex("54 48 4d 4f 53 31")

JOINTS = ("neck","head", *(f"{side}_arm_{i}" for side in "LR" for i in range(1,4)),
          *(f"{side}_leg_{i}" for side in "LR" for i in range(1,7)))


@dataclass
class Frame:
    seq: int
    epoch: int
    elapsed: float
    me: tuple
    opponent: tuple
    goal: tuple
    imu: tuple
    joints: tuple
    width: int
    height: int
    focal: float
    image: bytes


class Baseline:
    """Optional visual memory and recovery policy, local to one robot."""
    def __init__(self):
        self.epoch=None
        self.cooldown=0.
        self.last_seen=-1.
        self.fallen_at=None
        self.rising_until=0.

    def recovery(self,f):
        if self.epoch!=f.epoch:
            self.__init__()
            self.epoch=f.epoch
        # The trunk can become vertical well before DynUp releases the motors.
        if f.elapsed<self.rising_until:
            return {"walk":[0,0,0]}
        roll,pitch,_=f.imu
        if math.cos(roll)*math.cos(pitch)>=.5:
            self.fallen_at=None
            return None
        self.last_seen=-1.
        if self.fallen_at is None:
            self.fallen_at=f.elapsed
        # A kick in progress can reject a stand request as busy.
        if f.elapsed-self.fallen_at<.20 or f.elapsed<self.cooldown:
            return {"walk":[0,0,0]}
        # Side falls recover with the supine animation. Re-evaluate on each retry.
        front=pitch>.60
        # 0.8 s preparation, 666 or 600 frames at 200 Hz, 0.5 s settle + margin.
        self.rising_until=f.elapsed+(4.85 if front else 4.52)
        return {"stand":"front" if front else "back"}

    def track(self,f,observed):
        x,y,yaw=f.me
        c,s=math.cos(yaw),math.sin(yaw)
        if observed is not None:
            dx,dy=observed
            self.estimate=(x+c*dx-s*dy,y+s*dx+c*dy)
            self.last_seen=f.elapsed
            return observed
        if not 0<=f.elapsed-self.last_seen<=.160000001:
            return None
        dx,dy=self.estimate[0]-x,self.estimate[1]-y
        return c*dx+s*dy,c*dy-s*dx


def frames(stream):
    while True:
        line = stream.readline()
        if not line:
            return
        v = line.split()
        if len(v)!=38 or v[0]!=PROTOCOL_V1:
            raise ValueError("Expected a protocol v1 observation")
        data = tuple(map(float,v[3:35]))
        w,h = int(v[35]),int(v[36])
        image = stream.read(w*h*4)
        if len(image)!=w*h*4:
            raise EOFError("Truncated BGRA frame")
        yield Frame(int(v[1]), int(v[2]), data[0], data[1:4], data[4:7],
                    data[7:9], data[9:12], data[12:32], w,h,float(v[37]),image)


def run(decide):
    for frame in frames(sys.stdin.buffer):
        action = decide(frame)
        print(json.dumps(dict(action,seq=frame.seq),allow_nan=False),flush=True)
