"""3v3 high-level pair. All motion is gait or ROS kick, from observed poses only."""
from math import copysign, cos, sin
from tactics import (angle, bearing, gap, relative, local, clip, path_margin)


def field(dest):
    return clip(dest[0],2.49), clip(dest[1],1.55)


def other(i):
    return 'a' if i=='w' else 'w'


class Pair:
    def __init__(self,team):
        self.t=team
        self.side=-copysign(1.,team.friends['a'][1])
        self.relay=getattr(team,'relay',team.team=='r')
        self.link_run=(team.seq%3!=0)
        self.playback=None
        self.aim=None
        self.foot=1
        self.run=None
        self.anchor=None
        self.return_lane=None
        self.slot=None
        self.release_until=0
        self.contest=None
        self.tackle_until=0

    def select(self):
        t=self.t
        if t.t-t.begin<3800 and gap(t.spot,t.b)<.24 and t.friends['a'][3]:
            return 'a'
        ball=t.predict(.60)
        def cost(i):
            p=t.friends[i]
            turn=abs(angle(bearing(p,ball)-p[2]))
            return (gap(p,ball)+.15*turn+.4*max(0.,p[0]-ball[0])+
                    (.35 if i!=t.primary else 0)+ (0 if p[3] else 3)+
                    (.54 if t.t-t.kicks.get(i,-3000)<1150 else 0))
        if t.friends[t.primary][3] and t.t<t.lock_until:
            return t.primary
        return min('aw',key=cost)

    def station(self,j):
        t=self.t
        p=t.friends[j]
        bx,by=t.predict(.45)
        if abs(by)>.53:
            self.side=-copysign(1.,by)
        if abs(by)>.93:
            # Offer an inside pass; don't send the second forward to the rail.
            dest=(min(bx+.78,2.03),clip(by*.16,.27))
        elif bx< -1.40:
            dest=(-.89,clip(.34*by,.66)+self.side*.45)
        elif bx>1.18:
            dest=(min(2.08,bx+.35),self.side*.43)
        else:
            offset=.86 if self.relay else 1.05
            dest=(bx+offset,clip(.64*by+self.side*(.62 if self.relay else .73),1.22))
        if self.slot is None or self.slot[0]!=j or gap(self.slot[1],dest)>.42:
            self.slot=(j,dest)
        dest=self.slot[1]
        t.label(j,'support',dest)
        # A receiver can lay off an incoming diagonal ball without turning around.
        if abs(by)>1. and bx>-.35:
            face=bearing(dest,(2.70,0.))
        elif self.link_run and bx<.90:
            face=bearing(dest,(dest[0]-.77,by))
        else:
            face=bearing(dest,(dest[0]+.56,by))
        if self.run and self.run[0]==j and self.run[1]>t.t:
            dest=self.run[2]
            t.label(j,'receive',dest)
            face=bearing(dest,(2.70,0))
        if t.t-t.kicks.get(j,-3000)<1380:
            return t.hold(j)
        if gap(p,dest)<.135 and abs(angle(face-p[2]))<.27:
            return t.hold(j)
        return t.drive(j,dest,face)

    def support_line(self,i,j):
        t=self.t
        p,q=t.friends[i],t.friends[j]
        bx,by=t.b
        target=local(q,.15,0.)
        if self.slot and self.slot[0]==j:
            x,y=self.slot[1]
            target=(q[0]+clip(x-q[0],.23),q[1]+clip(y-q[1],.18))
        reachable=(q[3] and .47<gap(q,t.b)<2.06 and q[0]>bx-.31 and
                   (q[0]>bx+.30 or abs(q[1])<abs(by)-.32))
        quality=path_margin(t.b,target,t.rivals.values())
        return target,reachable and quality>-.085

    def choose(self,i,j):
        t=self.t
        p=t.friends[i]
        b=t.b
        bx,by=b
        # Lock the passing lane / far post during the last few steps.
        if self.aim:
            actor,until,spot,kind,target=self.aim
            if actor==i and t.t<until and gap(spot,b)<.27 and (kind!='pass' or t.friends[j][3]):
                return kind,target
        keeper=t.rivals['d']
        side=-copysign(1.,keeper[1])
        def grade(g):
            clear=min(.44,path_margin(b,g,t.rivals.values()))
            return clear-.21*abs(angle(bearing(b,g)-p[2]))-.11*abs(g[1]-by)
        goal=max([(2.77,z) for z in (.43*side,.04,-.43*side)],key=grade)
        receiver,open_lane=self.support_line(i,j)
        want_link=bx<(.92 if self.relay else .18) or abs(by)>1.01 or grade(goal)<-.12
        if t.t<self.release_until:
            return ('shot',goal) if bx>.65 else ('carry',(bx+1.50,.54*by))
        if (self.relay and t.t-t.begin<6200 and gap(b,t.spot)<.11 and
                i=='a' and t.friends[j][3]):
            kind,target='pass',(.88,.69*self.side)
        elif self.run and self.run[0]==j and t.t<self.run[1] and open_lane:
            kind='return'
            target=receiver
        elif (open_lane and want_link and abs(angle(bearing(b,receiver)-p[2]))<1.77 and
              (bx<1.44 or abs(by)>1.05)):
            kind,target='pass',receiver
        elif bx>-.1 and abs(by)<1.42 and bx<2.56:
            kind,target='shot',goal
        else:
            kind,target='carry',(min(2.74,bx+1.35),by*.56)
        if gap(p,b)<.64:
            self.aim=(i,t.t+1360,b,kind,target)
        return kind,target

    def send(self,i,j,kind,target,foot):
        t=self.t
        self.aim=None
        self.contest=None
        self.tackle_until=0
        if kind in ('pass','return'):
            b=t.b
            self.playback=(i,j,t.t,b,target,kind)
            if kind=='pass':
                self.run=(i,t.t+6100,field((b[0]+.44,clip(b[1]*.68+.41*copysign(1.,target[1]-b[1]),1.12))))
            else:
                self.return_lane=self.run[2] if self.run else target
                self.run=None
            t.primary=j
            t.lock_until=t.t+2200
        command=t.launch(i,target,kind,foot,j if kind in ('pass','return') else '')
        if kind=='return':
            command['kick_speed']=.78
        elif kind=='pass' and abs(target[1]-t.b[1])>.91:
            command['kick_speed']=1.20
        return command

    def follow(self):
        if not self.playback:
            return None
        t=self.t
        i,j,start,b,aim,kind=self.playback
        w=t.friends[j]
        a=t.friends[i]
        age=t.t-start
        if kind=='return':
            # Keep the original passer running forward during the lay-off.
            # The ball may still be travelling *towards* the second player.
            if age>2650 or not w[3] or (age>1410 and
                    (gap(t.b,w)<.21 or t.speed<.14 or gap(t.b,a)<.22)):
                self.playback=None
                t.lock_until=t.t+400 if gap(w,t.b)<.5 else t.t
                return None
            t.label(j,'receive',self.return_lane,i)
            dest=self.return_lane
            if age>1060 and t.speed>.18:
                # Track the real line, without turning away from the net.
                point=t.predict(.32)
                dest=field((max(self.return_lane[0],point[0]-.18),clip(point[1],1.5)))
            ca=t.hold(i) if age<1240 else self.station(i)
            if age>960 and .04<relative(w,t.b)[0]<.60 and gap(w,t.b)<.60:
                # Meet a lay-off running onto goal instead of reselecting a pass.
                dest=field((t.b[0]+.38,t.predict(.16)[1]))
                t.label(j,'shot',(2.77,.0))
                t.plans[t.team+j]['push']=True
            return {i:ca,j:t.drive(j,dest,0.,.45)}
        if age>1020 and w[3] and a[3] and t.speed<.28 and gap(b,t.b)>.36:
            f,l=relative(w,t.predict(.52))
            if .13<f<.26 and abs(l)<.13 and abs(angle(bearing(w,self.run[2])-w[2]))<.83:
                return {i:self.station(i),j:self.send(j,i,'return',self.run[2],copysign(1.,l))}
        if (age>3650 or not w[3] or not a[3] or
                age>1260 and (gap(t.b,b)<.10 or t.speed<.085 or
                gap(t.b,w)>gap(w,b)+.20)):
            if gap(t.b,b)<.16:
                self.release_until=t.t+3200
                t.primary=i
                self.aim=None
            self.playback=self.run=None
            t.lock_until=t.t
            return None
        channel=self.run[2]
        t.label(i,'receive',channel,j)
        ca=t.hold(i) if age<1080 else t.drive(i,channel,0.,.39)
        t.label(j,'receive',aim,i)
        incoming=age>480 and t.speed>.10 and gap(t.b,b)>.048
        if not self.link_run and kind=='pass' and t.b[0]>-.40:
            # Run through the diagonal to play the next touch towards goal.
            if age>710 and gap(t.b,w)<.39 and relative(w,t.b)[0]>.07:
                self.playback=None
                self.run=None
                t.lock_until=t.t+1500
                return {i:ca,j:self.attack(j,i)}
            dest=field((aim[0]-.22,aim[1]+.04*copysign(1.,aim[1]-b[1])))
            face=bearing(dest,(dest[0]+.70,0.))
            if age>680 and t.speed>.13 and gap(t.b,w)<.60:
                cross=t.predict(.32)
                dest=field((cross[0]+.19,cross[1]))
                t.label(j,'shot',(2.77,0.))
                t.plans[t.team+j]['push']=True
            return {i:ca,j:t.drive(j,dest,face,.46)}
        if not incoming:
            stance=field((aim[0]+.037,aim[1]*.856))
            return {i:ca,j:t.drive(j,stance,bearing(stance,(channel[0]-.45,channel[1])),.35)}
        v=t.vx,t.vy
        arrival=sum((w[k]-t.b[k])*v[k] for k in (0,1))/max(.01,t.speed**2)
        if arrival<-.18 or (age>1180 and gap(w,t.b)<.28 and t.speed<.24):
            self.playback=None
            t.lock_until=t.t+560
            return None
        target=(channel[0]-.17,channel[1]) if kind=='pass' else (2.77,0.)
        face=bearing(w,target)
        pf,pl=relative(w,t.predict(.84))
        if .115<pf<.265 and abs(pl)<.150 and abs(angle(face-w[2]))<.72 and arrival<1.9:
            self.playback=None
            t.primary=j
            action='return' if kind=='pass' else 'shot'
            return {i:ca,j:self.send(j,i,action,target,copysign(1.,pl))}
        foot=t.predict(min(1.8,max(0.,arrival)))
        dest=field(local((*foot,face),-.14,0))
        if arrival<.80:
            # Meet the ball instead of attempting a late pivot.
            dest=field((foot[0]+.07*v[0]/t.speed,foot[1]+.07*v[1]/t.speed))
            face=w[2]
        return {i:ca,j:t.drive(j,dest,face,.40)}

    def challenge(self,i,j,dist,fx,fy,rival):
        """Solve a blocked approach with the player's feet, never a ball reset."""
        t=self.t
        b,p=t.b,t.friends[i]
        if self.contest is None or gap(b,self.contest[0])>.16 or self.contest[2]!=i:
            self.contest=(b,t.t,i)
        age=t.t-self.contest[1]
        if (age>3000 and dist<.48 and t.t-t.begin>6100 and
                (dist<.34 or rival<.43) and t.t>self.tackle_until):
            self.tackle_until=t.t+1920
            self.aim=None
            self.contest=None
        if t.t>=self.tackle_until or dist>.54:
            return
        # The player behind the ball steps out of the other player's path.
        # Do not wait face-to-face for a perfect shooting stance.
        if p[0]>b[0]+.10 and rival<.39 and abs(b[1])<1.38:
            dest=field((b[0]-.18,b[1]+copysign(.44,p[1]-b[1])))
            t.label(i,'hunt',dest)
            return t.drive(i,dest,bearing(p,dest),.30)
        if .145<fx<.245 and abs(fy)<.133 and abs(p[2])<1.32:
            self.tackle_until=0
            kind='shot' if b[0]>.68 and abs(angle(bearing(b,(2.77,0))-p[2]))<.47 else 'carry'
            return self.send(i,j,kind,(2.77,0.),copysign(1.,fy))
        face=bearing(p,b)
        if abs(face)>1.96 and b[0]<-1.6:
            face=0.
        dest=local((*b,face),.12,0.)
        t.label(i,'carry',b)
        t.plans[t.team+i]['push']=True
        return t.drive(i,dest,face,.238)

    def attack(self,i,j):
        t=self.t
        p=t.friends[i]
        b=t.b
        bx,by=b
        if not p[3] or t.t-t.kicks.get(i,-4000)<1450:
            return t.hold(i)
        dist=gap(p,b)
        fx,fy=relative(p,b)
        rival=min((gap(q,b) for q in t.rivals.values() if q[3]),default=9.)
        if not self.relay and t.t-t.begin<4400 and dist<.68 and gap(b,t.spot)<.12:
            dest=(-.83,.085*self.side)
            t.label(i,'screen',dest)
            return t.drive(i,dest,0.,.18)
        intervention=self.challenge(i,j,dist,fx,fy,rival)
        if intervention:
            return intervention
        # Screen a contested shooting lane instead of charging a planted opponent.
        if (rival<.36 and rival+.11<dist and t.speed<.21 and bx> -2.10 and
                p[0]<bx and abs(by)<1.42):
            dest=(bx-.77,clip(.65*by,1.18))
            t.label(i,'screen' if gap(p,dest)<.57 else 'hunt',dest)
            return t.drive(i,dest,bearing(dest,b))
        kind,target=self.choose(i,j)
        link=kind in ('pass','return')
        aim=bearing(b,target)
        f,s=relative((*p[:2],aim),b)
        if self.anchor is None or self.anchor[0]!=i or gap(self.anchor[1],b)>.26:
            self.foot=copysign(1.,s if abs(s)>.04 else self.side)
            self.anchor=i,b
        foot=self.foot
        if abs(s)>.18:
            foot=self.foot=copysign(1.,s)
        if abs(by)>1.45:
            foot=copysign(1.,by)
        heading=aim-(.14 if link else .076)*foot
        error=angle(heading-p[2])
        # Sprint through a rolling opportunity, or continue with short touches.
        if (link and abs(by)>1.0 and abs(by)<1.54 and f>.08 and
                abs(error)<.58 and .16<fx<.59 and abs(fy)<.17):
            # A moving square ball to the runner instead of a stationary wind-up.
            t.label(i,kind,target,j)
            t.plans[t.team+i]['push']=True
            return t.drive(i,local((*b,aim),.31,-.022*foot),aim,.474)
        if (abs(by)>1.51 or (abs(bx)>2.42 and abs(by)>.85)) and .146<fx<.245 and abs(fy)<.12 and t.speed<.22:
            # Free a trapped ball with a foot strike against the board.
            # This is the player's own action; the referee never moves it.
            if abs(by)>1.47 or bx<0:
                escape=(bx+1.3,by*.47)
            else:
                escape=(2.77,.0)
            action=self.send(i,j,'clear' if bx<0 else 'carry',escape,copysign(1.,fy))
            action['kick_speed']=1.52
            return action
        if (not link and .045<fx<.89 and abs(fy)<.18 and abs(error)<.58
                and (t.speed>.045 or bx>.55 or kind=='carry' or rival<.46)):
            if bx<.89 and kind=='shot':
                kind='carry'
            t.label(i,kind,target)
            t.plans[t.team+i]['push']=True
            return t.drive(i,local((*b,aim),.39,-.018*foot),aim,(.52 if kind=='shot' else .37) if rival>.45 else .26)
        pf,pl=relative(p,t.predict(.63))
        if (kind!='carry' and .150<pf<.245 and .024<abs(pl)<.105 and .104<fx<.52 and
                abs(error)<(.29 if link else .34) and (t.speed<.48 or fx>.24)):
            if t.speed<.09 and abs(pl)<.114:
                since=t.braking.setdefault(i,t.t)
                if t.t-since<(600 if link else 240):
                    t.label(i,kind,target,j if link else '')
                    return t.hold(i)
            t.braking.pop(i,None)
            return self.send(i,j,kind,target,copysign(1.,pl if abs(pl)>.01 else foot))
        t.braking.pop(i,None)
        if not link and dist<1.32 and .1<fx and abs(fy)<.27 and abs(angle(aim-p[2]))<.80 and abs(by)<1.4:
            # Advance to the leading edge of the ball, facing through it.
            finish=bx>.75 and abs(error)<.52
            t.label(i,'shot' if finish else 'carry',target)
            t.plans[t.team+i]['push']=True
            return t.drive(i,local((*b,aim),.28,0.),aim,.50 if finish or dist>.61 else .33)
        if dist>.49 or (dist>.34 and fx<-.22):
            # A loose ball behind a runner calls for a turn or an interception,
            # not a prolonged walk backwards along the full length of the field.
            horizon=next((u for u in (.2,.44,.72,1.02,1.35,1.8) if
                          gap(p,t.predict(u))<.23+.34*u),1.8)
            est=t.predict(horizon)
            dest=field(local((*est,heading),-.17,-.067*foot))
            if f<.16 and abs(s)<.34:
                dest=field(local((*est,heading),-.13,-.38*foot))
            t.label(i,'hunt',dest)
            return t.drive(i,dest,bearing(p,dest))
        if abs(by)>1.49 or (abs(bx)>2.40 and abs(by)>.76):
            # Strike into the board from the infield side when there is
            # physically no room to step around and face down the line.
            if abs(by)>1.49:
                heading=copysign(.69 if abs(bx)<2.15 else .31,by)
            elif bx<0:
                heading=copysign(2.21,by)
            else:
                heading=-copysign(.96,by)
            if fx>.11 and abs(fy)<.15 and abs(angle(heading-p[2]))<.52:
                t.label(i,'carry',target)
                t.plans[t.team+i]['push']=True
                return t.drive(i,(bx+.10*cos(heading),by+.10*sin(heading)),heading,.29)
            dest=field(local((*b,heading),-.196,0.))
        elif f<.09 and abs(s)<.23:
            dest=field(local((*b,aim),-.16,-.32*foot))
        elif .02<fx<.16 and abs(fy)<.145 and abs(error)<.48:
            t.label(i,kind,target,j if link else '')
            t.plans[t.team+i]['push']=True
            dest=field(local((*b,aim),.22,-.05*foot))
            return t.drive(i,dest,aim,.34)
        else:
            dest=field(local((*b,heading),-.201,-.072*foot))
        if not link and abs(by)<1.35 and rival>.38 and abs(fy)<.22 and .08<fx<.43 and abs(error)<1.0:
            t.label(i,'carry',target)
            t.plans[t.team+i]['push']=True
            return t.drive(i,local((*b,aim),.22,0.),aim,.32)
        t.label(i,'set',target)
        return t.drive(i,dest,heading,.32)

    def play(self):
        t=self.t
        pair=self.follow()
        if pair:
            return pair
        i=self.select()
        if i!=t.primary:
            self.tackle_until=0
            self.contest=None
            t.lock_until=t.t+760
            t.primary=i
        j=other(i)
        support=self.station(j)
        return {i:self.attack(i,j),j:support}
