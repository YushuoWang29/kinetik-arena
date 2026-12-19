"""Move along the goal line toward the ball, or track the opponent when hidden."""
from math import sin,cos
from sdk import Baseline,run
from vision import detect

state=Baseline()


def decide(frame):
    recovery=state.recovery(frame)
    if recovery:
        return recovery
    ball=state.track(frame,detect(frame))
    _,py,yaw=frame.me
    target=frame.opponent[1] if not ball else py+sin(yaw)*ball[0]+cos(yaw)*ball[1]
    error=max(-.75,min(.75,target))-py
    vy=max(-.025,min(.025,.15*error*cos(yaw))) if abs(error)>.08 else 0.
    return {"walk":[0,vy,0],"head":[0,-.5]}


if __name__ == "__main__":
    run(decide)
