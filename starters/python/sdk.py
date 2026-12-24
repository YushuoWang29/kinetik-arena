"""KINETIK 3v3. Each frame is in team coordinates, attacking +x."""
from dataclasses import dataclass
from math import atan2, cos, hypot, sin
import sys


@dataclass(frozen=True)
class Pose:
    x: float
    y: float
    yaw: float
    up: bool


@dataclass(frozen=True)
class Frame:
    ms: int
    epoch: int
    goals: int
    against: int
    bx: float
    by: float
    height: float
    us: tuple[Pose, Pose, Pose]
    them: tuple[Pose, Pose, Pose]


def walk(forward=0., left=0., turn=0.):
    return (0, forward, left, turn, 0)


def kick(left=True, speed=1.25):
    return (1, .13, .08 if left else -.08, 0, speed)


def local(p, x, y):
    dx, dy = x-p.x, y-p.y
    c, s = cos(p.yaw), sin(p.yaw)
    return dx*c+dy*s, dy*c-dx*s


def go(p, x, y):
    """Pivot for large angles. Slow down near the target."""
    f, l = local(p, x, y)
    angle = atan2(l, f)
    if not p.up or hypot(f, l)<.035:
        return walk()
    return walk(0 if abs(angle)>.72 else min(.39, 1.6*max(0,f)),
                0 if abs(angle)>.72 else max(-.09,min(.09,l)),
                max(-2.6,min(2.6,2.7*angle)))


def run(decide):
    for line in sys.stdin:
        a = list(map(float, line.split()))
        if len(a)!=31:
            raise ValueError('Expected 31 fields in a KINETIK frame')
        team = tuple(Pose(*a[i:i+3],bool(a[i+3])) for i in range(7,31,4))
        state = Frame(*map(int,a[:4]), *a[4:7], team[:3],team[3:])
        commands = decide(state)
        if len(commands)!=3 or any(len(cmd)!=5 for cmd in commands):
            raise ValueError('Return three walk() or kick() commands')
        print(*(v for row in commands for v in row), flush=True)
