"""Dribble toward the open side. Only shoot after a fresh sighting at rest."""
import math
from sdk import Baseline,run
from vision import detect

class Striker(Baseline):
    def __init__(self):
        super().__init__()
        self.brake=None
        self.next_shot=0.
        self.search=1.


state=Striker()


def clip(x,limit):
    return min(limit,max(-limit,x))


def decide(frame):
    recovery=state.recovery(frame)
    if recovery:
        state.brake=None
        return recovery
    if frame.elapsed<state.cooldown:
        return {"walk":[0,0,0],"head":[0,-1.12]}
    px,py,yaw=frame.me
    gx,gy=frame.goal
    c,s=math.cos(yaw),math.sin(yaw)
    observed=detect(frame)
    if observed is not None:
        x,y=observed
        state.search=math.copysign(1.,y)
        if frame.elapsed-state.last_seen>.65 or state.last_seen<0:
            state.by=py+s*x+c*y
            state.lane=math.copysign(.65,state.by-gy)
        state.by+=.22*(py+s*x+c*y-state.by)
    ball=state.track(frame,observed)
    # Allow the walking engine to finish its last step, then measure AGAIN.
    # Never submit a remembered position or an unconstrained KDL endpoint.
    line=(gx-px)/c if abs(c)>.75 else -1.
    facing=0.<line<.63 and abs(py+s*line-gy)<1.06
    if state.brake is not None:
        if frame.elapsed<state.brake:
            return {"walk":[0,0,0],"head":[0,-1.28]}
        state.brake=None
        state.next_shot=frame.elapsed+2.8
        if observed and facing and .16<x<.25 and .023<abs(y)<.125:
            state.cooldown=frame.elapsed+1.85
            return {"kick":[.15,math.copysign(.08,y),0.],"head":[0,-1.28]}
    if (observed and facing and frame.elapsed>=state.next_shot
            and .19<x<.295 and .035<abs(y)<.115):
        state.brake=frame.elapsed+1.2
        return {"walk":[0,0,0],"head":[0,-1.28]}
    if ball is None:
        if state.last_seen>=0:
            age=frame.elapsed-state.last_seen
            if age<.70:
                return {"walk":[.14,0.,0.],"head":[0,-1.12]}
            pitch=-1.18 if age<3. else -.65
            return {"walk":[0,0,.22*state.search],"head":[.45*state.search,pitch]}
        return {"walk":[0,0,.16],"head":[0,-.65]}
    x,y=ball
    pitch=max(-1.3,min(-.28,-math.atan2(.46,max(.05,x-.10))))
    target=math.atan2(gy+state.lane-py,gx-px)-yaw
    aim=math.atan2(math.sin(target),math.cos(target))
    offset=y+c*(state.by-state.estimate[1])
    bearing=math.atan2(offset,max(.32,x))
    weight=clip((.68-x)/.48,.82) if x<.68 else 0.
    turn=clip(.48*((1-weight)*bearing+weight*aim),.18)
    lateral=clip(.12*offset,.021)
    speed=.15 if abs(bearing)<.42 else (.07 if abs(bearing)<.75 else 0.)
    return {"walk":[speed,lateral,turn],"head":[0,pitch]}


if __name__ == "__main__":
    run(decide)
