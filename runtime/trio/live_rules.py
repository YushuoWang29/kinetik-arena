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


class Stoppage:
    def __init__(self):
        self.anchor=None

    def stuck(self,t,b,speed,players,last_swing=-2000):
        if t%200:
            return False
        nearest=min(math.hypot(p[0]-b[0],p[1]+b[2]) for p in players.values())
        if nearest>.42:
            # An unclaimed ball is not trapped. Give the runners time to arrive.
            self.anchor=None
            return False
        if self.anchor is None or math.dist(self.anchor,b)>.145:
            self.anchor,self.since=tuple(b),t
        if t-self.since<4200 or speed>=.05:
            return False
        # Do not move a contested ball away during a kick's wind-up.
        # The hard deadline keeps repeated requests from stopping play.
        if t-last_swing<1200 and t-self.since<5600:
            return False
        return True


def placement(reason,ball,players,sequence):
    """Nearest safe infield return or a local release into open space.

    No possession, score, shirt colour, tier or facing input. No impulse.
    Avoid the footprint of a fallen body, and never place a ball on a foot.
    """
    def clip(x,limit):
        return max(-limit,min(limit,x))
    if reason not in ('out','stalled','drill'):
        raise ValueError(reason)
    out=reason=='out'
    bx,by=ball[0],-ball[2]
    ax,ay=clip(bx,HALF_X-.36),clip(by,HALF_Z-.36)
    if out:
        # Return a missed shot along the flank, away from the six-yard area.
        ax=clip(ax,1.86)
        ay=math.copysign(max(1.15,abs(ay)),ay)
    spots=[]
    for radius in ([0.,.12,.23,.36,.51,.68,.86,1.06,1.30,1.56,1.82] if out else
                   [.52,.61,.71,.84,1.0,1.2,1.46,1.74,2.]):
        for k in range(32 if radius else 1):
            # Rotate equally good choices between interventions.
            a=2*math.pi*((k+sequence*11)%32)/32
            x=ax+radius*math.cos(a)
            y=ay+radius*math.sin(a)
            if abs(x)>HALF_X-.36 or abs(y)>HALF_Z-.36:
                continue
            if abs(x)>2.10 and abs(y)<1.02:
                continue
            if out and (abs(x)>1.92 or (abs(x)>1.40 and abs(y)<1.04)):
                continue
            travel=math.hypot(x-bx,y-by)
            if not out and travel<.48:
                continue
            distance=min(math.hypot(x-p[0],y-p[1])-(0 if p[3] else .27)
                         for p in players.values())
            if distance<.46:
                continue
            cost=travel-(.23 if out else .59)*min(.85,distance)
            spots.append((cost,(x,y)))
        if spots:
            break
    if not spots:
        raise RuntimeError('No free patch for the ball')
    _,spot=min(spots,key=lambda s:s[0])
    return spot, min(math.dist(p[:2],spot) for p in players.values())


def ball_changed(coach):
    """Discard stale ball estimates only. Keep the same coach and motion state."""
    coach.vx=coach.vy=0.
    if hasattr(coach,'old'):
        coach.old=coach.exchange=None
        coach.lock_until=0
        coach.braking.clear()
    else:
        coach.prev=None
        coach.brakes.clear()
