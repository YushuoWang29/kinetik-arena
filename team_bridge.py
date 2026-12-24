"""Team-side protocol for local, trusted practice on Ubuntu. No ROS dependency."""
from math import isfinite, pi, remainder
from pathlib import Path
import os
import select
import subprocess
import sys
import time

ROLES = 'awd'  # attacker, wing, goalkeeper
LEVELS = ('low', 'medium', 'high')


def observation(side, poses, ball, now, epoch, red, blue):
    sign = 1 if side == 'r' else -1
    other = 'b' if side == 'r' else 'r'
    score = (red, blue) if side == 'r' else (blue, red)
    row = [now, epoch, *score, sign*ball[0], -sign*ball[2], ball[1]]
    for color in (side, other):
        for role in ROLES:
            x, y, yaw, up = poses[color+role]
            row.extend((x*sign, y*sign, remainder(yaw-(pi if sign<0 else 0), 2*pi), int(up)))
    return ' '.join(map(str, row))+'\n'


def actions(line, side):
    values = list(map(float, line.split()))
    if len(values) != 15 or not all(map(isfinite, values)):
        raise ValueError('Expected three actions, each with 5 finite numbers. Log only to stderr.')
    commands = {}
    for i, name in enumerate(ROLES):
        kind, x, y, w, speed = values[i*5:i*5+5]
        if kind == 0 and -.24 <= x <= .54 and abs(y) <= .24 and abs(w) <= 3.2:
            cmd = dict(walk=[x, y, w])
        elif (kind == 1 and .08 <= x <= .22 and abs(y) <= .14
              and abs(w) <= .55 and .5 <= speed <= 1.5):
            cmd = dict(kick=[x, y, w], kick_speed=speed)
        else:
            raise ValueError(f'Invalid action for {name}: {kind,x,y,w,speed}. See PLAYER_API.md.')
        commands[side+name] = cmd
    return commands


class TeamProcess:
    """One independent process per side. Read exactly one response per decision."""
    primary = 'a'
    def __init__(self, side, executable, logfile, directory):
        self.side = side
        self.logfile = logfile
        file = Path(executable).resolve(strict=True)
        args = ['/usr/bin/python3', '-B', '-u', str(file)] if file.suffix=='.py' else [str(file)]
        self.first = True
        with open(logfile, 'ab') as log:
            self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=log, bufsize=0, cwd=directory)

    def play(self, poses, ball, now, epoch, red, blue):
        row = observation(self.side, poses, ball, now, epoch, red, blue)
        try:
            self.proc.stdin.write(row.encode('ascii'))
            response = bytearray()
            deadline = time.monotonic() + (10 if self.first else 2)
            self.first = False
            while not response.endswith(b'\n'):
                remaining = deadline-time.monotonic()
                if remaining <= 0 or not select.select([self.proc.stdout], [], [], remaining)[0]:
                    raise TimeoutError('No output; flush stdout every tick')
                data = os.read(self.proc.stdout.fileno(), 2048)
                if not data:
                    raise RuntimeError(f'Controller exited ({self.proc.poll()})')
                response.extend(data)
                if len(response)>2048:
                    raise ValueError('Controller response exceeds 2048 bytes')
            if response.count(b'\n') != 1:
                raise ValueError('Expected exactly one response per tick')
            return actions(response.decode('ascii'), self.side)
        except Exception as e:
            raise RuntimeError(f'Team {self.side} at {now} ms: {e}. See {self.logfile}') from e

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=1)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()
