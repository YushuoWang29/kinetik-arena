"""Continuous single-ball 3v3. Positions in pitch coordinates, in metres."""
import math
from pitch import HALF_X, HALF_Z, MOUTH, CLEARANCE


def center_lineup(sequence, board=False):
    # The seed only mirrors lanes. Nobody is a designated kicker.
    lane=1 if sequence%2==0 else -1
    home={'a':(-.94,.16*lane,-.06*lane),
          'w':(-.63,-.83*lane,.14*lane),'d':(-2.41,0.,0.)}
    if board:
        # A mirrored compact front two, both still inside their own half.
        home.update(a=(-.93,.29*lane,-.31*lane),w=(-.19,-.71*lane,.05*lane))
    return {c+i:[s*x,s*y,math.remainder(a+(math.pi if s<0 else 0.),2*math.pi),True]
            for i,(x,y,a) in home.items() for c,s in [('r',1),('b',-1)]}


def crossing(ball, touched):
    x,height,z=ball
    if abs(x)>HALF_X+.07:
        if touched and abs(z)<=MOUTH-.07 and height<CLEARANCE-.07:
            return 'goal_red' if x>0 else 'goal_blue'
        return 'out'
    if abs(z)>HALF_Z+.07:
        return 'out'
    return ''
