"""Indoor boards and a possession-neutral round clock for the 3v3 arena."""
from pitch import HALF_X, HALF_Z, MOUTH, CLEARANCE

ROUND_MS = 120_000
BOX_X, BOX_Y = round(HALF_X-.74, 3), 1.19
CONTACT = '''contactProperties [
  ContactProperties {
    material1 "robocup soccer ball"
    material2 "boards"
    coulombFriction [ 0.08 ]
    bumpSound "" rollSound "" slideSound ""
    bounce 0.84
    bounceVelocity 0.02
  }
]'''


def zone(ball):
    x, _, z = ball
    if abs(x)<BOX_X or abs(z)>BOX_Y:
        return 0
    return 1 if x>0 else -1


class Round:
    """Sample at every physical step after checking goal and full time."""
    def __init__(self, kickoff=0):
        self.deadline = kickoff + ROUND_MS
        self.extension = 0

    def check(self, t, ball):
        if t < self.deadline:
            return ''
        attack = zone(ball)
        if self.extension:
            return '' if self.extension==attack else 'exit'
        self.extension = attack
        return '' if attack else 'timeout'


BEVEL = .24


def corners():
    # Tangent to both rails at 45 degrees. Offset box outward by half thickness.
    for sx in (-1,1):
        for sz in (-1,1):
            inset=BEVEL/2-.08/(2**.5)
            x,z=sx*(HALF_X-inset),sz*(HALF_Z-inset)
            ident=('w' if sx<0 else 'e')+('n' if sz<0 else 's')
            yield ident,(x,2.5,z),(.16,5.,BEVEL*2**.5+.10),-sx*sz*.7853981634


def panels():
    """Inner faces coincide with the lines. The entire goal mouth stays open."""
    h, w = 5., .16
    for sign, name, end in [(-1,'north','west'), (1,'south','east')]:
        yield name, (0,h/2,sign*(HALF_Z+w/2)), (2*(HALF_X+w),h,w)
        x = sign*(HALF_X+w/2)
        for side, suffix in [(-1,'N'), (1,'S')]:
            yield end+'-'+suffix,(x,h/2,side*(HALF_Z+MOUTH)/2),(w,h,HALF_Z-MOUTH)
        yield end+'-H',(x,(h+CLEARANCE)/2,0),(w,h-CLEARANCE,2*MOUTH)


def wall_id(name):
    return 'BOARD_'+name.upper().replace('-','_')


def solids():
    def vector(v):
        return ' '.join(f'{c:.6f}' for c in v)
    return '\n'.join(f'''DEF {wall_id(name)} Solid {{
      name "{name}" translation {vector(center)} contactMaterial "boards"
      boundingObject Box {{ size {vector(size)} }}
    }}''' for name,center,size in panels())+'\n'+'\n'.join(f'''DEF {wall_id(name)} Solid {{
      name "{name}" translation {vector(center)} rotation 0 1 0 {yaw} contactMaterial "boards"
      boundingObject Box {{ size {vector(size)} }}
    }}''' for name,center,size,yaw in corners())
