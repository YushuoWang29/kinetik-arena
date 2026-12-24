"""Edit decide(). Positions are in metres, our goal is always on the left."""
from math import hypot
from sdk import Frame, walk, kick, local, go, run


def decide(s: Frame):
    # 0 and 1 are the forwards. Send the nearest upright one to the ball.
    def distance(i):
        p = s.us[i]
        return hypot(s.bx-p.x, s.by-p.y) + (0 if p.up else 10)

    striker = min((0,1), key=distance)
    commands = [walk(), walk(), walk()]
    for i, p in enumerate(s.us):
        if not p.up:
            continue  # automatic get-up
        if i == 2 and s.bx > -1.96:
            # Goalkeeper shuffles along the goal line.
            target = max(-.60, min(.60, s.by*.62))
            commands[i] = walk(max(-.12,min(.12,-2.42-p.x)),
                               max(-.20,min(.20,(target-p.y)*2)),
                               max(-1.4,min(1.4,-2*p.yaw)))
        elif i != 2 and i != striker:
            # Change this target to experiment with an overlapping run.
            commands[i] = go(p, max(-1.6,min(1.9,s.bx-.36)), -.68 if s.by>0 else .68)
        else:
            f, l = local(p,s.bx,s.by)
            if .09<f<.24 and abs(l)<.14 and abs(p.yaw)<.52:
                commands[i] = kick(l>=0)
            elif p.x>s.bx-.04 and abs(s.by-p.y)<.42 and s.bx>-2.20:
                commands[i] = go(p,s.bx-.34,s.by+(-.32 if s.by>0 else .32))
            else:
                commands[i] = go(p,s.bx,s.by)
    return commands


if __name__=='__main__':
    run(decide)
