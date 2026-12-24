"""Shared movement and combination play for the high-speed 3v3 laboratory.

All decisions are made from player poses and the current ball observation.
The match controller alone places the players at a restart. No strategy
has access to Webots, collision points, future samples or the referee.
"""
from math import atan2, copysign, cos, hypot, log, pi, sin
from coach import angle, clip
from steering import Steering


def unit(a):
    return cos(a), sin(a)


def bearing(a,b):
    return atan2(b[1]-a[1],b[0]-a[0])


def gap(a,b):
    return hypot(b[0]-a[0],b[1]-a[1])


def relative(p,t):
    c,s=unit(p[2])
    x,y=t[0]-p[0],t[1]-p[1]
    return c*x+s*y,c*y-s*x


def local(p,x,y):
    c,s=unit(p[2])
    return p[0]+x*c-y*s,p[1]+x*s+y*c


def path_margin(a,b,others):
    dx,dy=b[0]-a[0],b[1]-a[1]
    result=9.
    for x,y,_,up in others:
        t=((x-a[0])*dx+(y-a[1])*dy)/max(.001,dx*dx+dy*dy)
        if 0.03<t<1.12:
            result=min(result,hypot(a[0]+t*dx-x,a[1]+t*dy-y)-(.21 if up else .27))
    return result


def lane_sign(spot,seq):
    return -copysign(1,spot[1]) if abs(spot[1])>.18 else (1 if seq%4<2 else -1)


def direct(spot,tier,seq):
    # Attack the net first from an advanced dead ball. Volt also takes
    # longer shots, Orbit usually prefers the extra pass from midfield.
    x,y=spot[:2]
    if tier==9:
        # Take a central free shot or the short angle in the attacking half.
        # Save the wall pass for deeper restarts with a viable receiving lane.
        return x>=.44 or (x>=-.16 and abs(y)<.65)
    return tier in (6,7) or x>.49 or seq%5 in ((1,3,4) if tier==4 else (2,4))


def corner(spot,seq):
    return (2.77,lane_sign(spot,seq)*(.08,.38,-.31,.295,-.25)[seq%5])


def restart_shot(spot,tier,seq):
    if tier==9:
        x,y=spot
        if abs(y)>.44 and x>.34:
            # A diagonal shot already travels across the face of goal.
            # Aim inside the near post, leaving room for the outward foot bias.
            return (2.77,copysign(.30,y))
        return (2.77,lane_sign(spot,seq)*.08)
    return (2.77,0.) if tier==6 else corner(spot,seq)


def formation(spot,owner,seq,opts):
    """Set up a passing triangle, allowing both teams the same space at restarts."""
    if min(opts['red'],opts['blue'])<4:
        return {}
    x,y=spot[0]*owner,spot[1]*owner
    attack,defend=('r','b') if owner==1 else ('b','r')
    lane=lane_sign((x,y),seq)
    wide=.65
    # A short diagonal to the wing. The receiver is angled into the return lane.
    wx=min(1.92,x+1.34)
    wy=y+lane*wide
    # With the right foot the same hip angle sends the ball wider.
    bias=.12 if lane<0 else .048
    a=atan2(wy-y,wx-x)-lane*(.123 if lane<0 else .095)
    wing=atan2(y-.02*lane-wy,x+.44-wx)
    if direct((x,y),opts['red' if owner==1 else 'blue'],seq):
        a=bearing((x,y),restart_shot((x,y),opts['red' if owner==1 else 'blue'],seq))-bias*lane
        wx=min(x+.73,1.70)
        wy=lane*(.93 if y*lane<.10 else 1.01)
        wing=bearing((wx,wy),(2.48,.12*lane))
    foot=(x,y,a)
    dy=.064 if direct((x,y),opts['red' if owner==1 else 'blue'],seq) else .082
    out={attack+'a':(*local(foot,-.228,-dy*lane),a),
         attack+'w':(wx,wy,wing),attack+'d':(-2.41,0.,0.),
         defend+'d':(-2.41,0.,0.)}
    used=[(x,y),out[attack+'a'],out[attack+'w'],(-2.41,0.),(2.41,0.)]
    for i,candidates in [('a',[(1.20,-.53*lane),(1.02,.89*lane),(-.35,-.93*lane)]),
                         ('w',[(1.70,.77*lane),(1.52,-.94*lane),(-.35,.91*lane)])]:
        candidates.extend([(cx,cy) for cx in (1.84,1.14,.54,-.36) for cy in (-1.2,1.2,.05)])
        px,py=next(p for p in candidates if min(gap(p,q) for q in used)>.64)
        used.append((px,py))
        out[defend+i]=(-px,-py,clip(atan2(py-y,max(.6,px-x)),.55))
    return out


class Team:
    def __init__(self,team,tier,pace,seq,opening,drag,balanced=False):
        self.team,self.tier=team,tier
        self.balanced=balanced
        self.pace,self.seq,self.opening=pace,seq,opening
        self.sign=1 if team=='r' else -1
        self.friction=-log(1-drag)
        self.primary='a'
        self.previous={}
        self.old=None
        self.vx=self.vy=0.
        self.kicks={}
        self.plans={}
        self.begin=None
        self.phase='setup' if opening else 'open'
        self.run_until=0
        self.lock_until=0
        self.braking={}
        self.exchange=None
        self.agile=tier>=6
        self.continuous=False
        self.board=False
        self.pair=None
        self.steering={i:Steering() for i in 'awd'}
        self.down_at={}

    def predict(self,dt):
        # Ground roll, refitted each update rather than extrapolating through a bounce.
        from math import exp
        k=(1-exp(-self.friction*dt))/max(.001,self.friction) if self.friction else dt
        x,y=self.b[0]+self.vx*k,self.b[1]+self.vy*k
        if self.board:
            if abs(y)>1.68:
                y=copysign(1.68-.84*(abs(y)-1.68),y)
            if abs(x)>2.63 and abs(y)>.71:
                x=copysign(2.63-.84*(abs(x)-2.63),x)
        return x,y

    def label(self,i,kind,target,to=''):
        self.plans[self.team+i]=dict(kind=kind,to=self.team+to if to else '',
            target=[round(t*self.sign,3) for t in target[:2]])

    def hold(self,i):
        self.previous[i]=[0.,0.,0.]
        return {'walk':[0.,0.,0.],'head':[0.,-.93]}

    def launch(self,i,target,kind,foot,to=''):
        self.label(i,kind,target,to)
        # Aim with the body. Off-axis kicks after a sprint can exceed the
        # workspace of the leg even on the faster drive.
        reach=.15 if self.t-self.begin<120 else .13
        self.kicks[i]=self.t
        if kind=='pass' and self.phase=='open':
            self.exchange=(i,to,self.t,self.b)
            self.lock_until=self.t+3100
            self.primary=to
        self.previous[i]=[0.,0.,0.]
        self.braking.pop(i,None)
        cmd={'kick':[reach,.08*foot,0.],'head':[0.,-1.08]}
        if self.continuous and kind=='shot':
            cmd['kick_speed']=1.48
        return cmd

    def drive(self,i,dest,face,limit=None,keep=False):
        p=self.friends[i]
        if not p[3] and self.agile:
            return self.hold(i)
        # Leave a passing lane when two bodies would run into one another.
        # Keep the goalkeeper and the designated receiver on their lines.
        kind=self.plans.get(self.team+i,{}).get('kind','')
        near=9.
        if self.balanced and not keep and kind in ('support','hunt','carry'):
            nx,ny=dest
            for ally,players in [(True,self.friends),(False,self.rivals)]:
                for key,q in players.items():
                    if ally and key==i:
                        continue
                    dx,dy=p[0]-q[0],p[1]-q[1]
                    radius=hypot(dx,dy)
                    if not self.continuous or dx*cos(p[2])+dy*sin(p[2])<.02:
                        near=min(radius,near)
                    pad=.50 if ally or kind=='support' or not q[3] else .325
                    if self.continuous:
                        pad=.66 if not q[3] else (.56 if ally or kind=='support' else .38)
                        # Go around a body before there is too little room
                        # to brake. Use the same side until we pass it.
                        rx,ry=dest[0]-p[0],dest[1]-p[1]
                        norm=max(.01,hypot(rx,ry))
                        along=-(rx*dx+ry*dy)/norm
                        lateral=(rx*dy-ry*dx)/norm
                        if (0.<along<min(norm,.78) and abs(lateral)<pad*.75 and
                                (not q[3] or ally or kind=='support' or norm>along+.28)):
                            shift=copysign(pad*.88-abs(lateral),lateral or self.lane)
                            nx-=ry/norm*shift
                            ny+=rx/norm*shift
                    if radius<pad:
                        scale=(pad-radius)/max(.02,radius)
                        nx+=scale*dx
                        ny+=scale*dy
                        if radius<pad-.055 and kind=='support':
                            ny+=copysign(.16,dy)
            dest=(clip(nx,2.51),clip(ny,1.57))
        if self.board and not keep:
            # Bound the radial closing speed even while lining up or receiving.
            # In particular, give a fallen body space to extend the arms.
            nx,ny=dest
            for q in (*[q for k,q in self.friends.items() if k!=i],*self.rivals.values()):
                d=gap(p,q)
                if d>(.52 if q[3] else .86) or d<.001:
                    continue
                ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d
                radial=(nx-p[0])*ux+(ny-p[1])*uy
                room=d-(.342 if q[3] else .64)
                if radial>room:
                    nx-=(radial-room)*ux
                    ny-=(radial-room)*uy
                if radial>0:
                    near=min(d,near)
            dest=clip(nx,2.55),clip(ny,1.59)
        forward,side=relative(p,dest)
        yaw=angle(face-p[2])
        far=hypot(forward,side)
        top=limit or self.pace
        if self.agile and (kind!='receive' or self.continuous):
            if far<(.036 if keep else .044) and abs(yaw)<.095:
                return self.hold(i)
            control=self.steering[i]
            control.live=self.continuous
            control.board=self.board
            order=control.order(p,forward,side,face,top,kind,near,self.t)
            if self.t-self.down_at.get(i,-3000)<960:
                # A rising body can look upright before the feet have settled.
                order=(clip(order[0],.14),clip(order[1],.07),clip(order[2],.59))
            self.previous[i]=control.blend(self.previous.get(i,[0.,0.,0.]),order)
            if kind:
                self.plans[self.team+i]['motion']=control.mode
            head=clip(angle(bearing(p,self.b)-p[2]),.74)
            return {'walk':self.previous[i],'head':[head,-clip(atan2(.44,max(.17,gap(p,self.b))),1.18)]}
        vx=min(top,max(-.19,1.46*forward))
        vy=clip((2.65 if keep else 1.41)*side,.24 if keep else .17)
        omega=clip(1.42*yaw,.76)
        if abs(yaw)>.68:
            vx=clip(vx,.19)
            vy=clip(vy,.077)
        if abs(vx)>.32:
            vy=clip(vy,.045)
            omega=clip(omega,.48)
        elif abs(vy)>.125:
            vx=clip(vx,.125)
            omega=clip(omega,.32)
        if far<(.039 if keep else .056) and abs(yaw)<.122:
            return self.hold(i)
        if self.balanced and kind in ('support','hunt','carry'):
            if near<.45:
                vx=clip(vx,.18)
            # Keep full speed on straight runs. The combination of an
            # extended supporting leg and fast yaw is much less stable.
            if abs(yaw)>.50:
                vx=clip(vx,.19)
            if abs(vx)>.31:
                vy=clip(vy,.025)
                omega=clip(omega,.29)
            else:
                vx=max(-.14,vx)
                vy=clip(vy,.107)
                omega=clip(omega,.59)
            if abs(omega)>.36:
                vy=clip(vy,.052)
                vx=clip(vx,.17)
        old=self.previous.get(i,[0.,0.,0.])
        walk=[a+clip(b-a,dv) for a,b,dv in zip(old,(vx,vy,omega),(.066,.038,.125))]
        self.previous[i]=walk
        # Track the visible ball separately from the direction of travel.
        head=clip(angle(bearing(p,self.b)-p[2]),.74)
        return {'walk':walk,'head':[head,-clip(atan2(.44,max(.17,gap(p,self.b))),1.18)]}

    def keeper(self):
        i='d'
        p=self.friends[i]
        x,y,a,_=p
        bx,by=self.b
        fx,fy=relative(p,self.b)
        moving=self.vx<-.08
        intercept=by
        if moving and bx>x:
            intercept+=self.vy*min(3.4,(bx-x-.15)/max(.08,-self.vx))
        elif bx>-1.65:
            intercept=by*.68/max(.8,(bx+2.7)*.58)
        if self.t-self.kicks.get(i,-4000)<1300:
            return self.hold(i)
        if self.board and abs(by)>.90:
            dest=(-2.38,clip(intercept,.53))
            self.label('d','guard',dest)
            return self.drive(i,dest,0.,.22,True)
        if bx<-1.10 and abs(by)<1.12 and p[3]:
            wide=.84 if by>=0 else -.84
            target=(-.1,wide)
            self.label(i,'clear',target)
            # Strike a slow ball. With a fast incoming ball, lead by the
            # swing duration only if the predicted contact is in reach.
            # Stop lateral gait just before a predictable shot, then
            # meet it with the leading foot rather than trapping it.
            pf,pl=relative(p,self.predict(.68))
            if .145<pf<.215 and abs(pl)<.123 and abs(a)<.52 and fx>.135 and self.vx<.08:
                return self.launch(i,target,'clear',copysign(1.,pl if abs(pl)>.014 else by))
            if moving and .215<=pf<.43 and abs(pl)<.091 and abs(a)<.45:
                return self.hold(i)
            if fx<.105 and abs(fy)<.26:
                return self.drive(i,(max(-2.61,bx-.208),by-.055*copysign(1,by)),0.,.23,True)
            if fx<.39 and abs(fy)<.175 and self.vx>-.24:
                self.plans[self.team+i]['push']=True
                return self.drive(i,(bx+.22,by-.046*copysign(1,fy)),clip(by*.15,.17),.30,True)
        dest_x=-2.41
        if bx<-1.52 and abs(by)<.90 and not moving:
            dest_x=min(-1.87,max(-2.56,bx-.186))
        dest=(dest_x,clip(intercept,.655))
        self.label('d','guard',dest)
        return self.drive(i,dest,clip(by*.074,.14),.24,True)

    def chase(self,i,goal):
        p=self.friends[i]
        bx,by=self.b
        # Find the earliest reachable point instead of chasing the tail
        # of a cross or drifting past a fast ball coming straight at us.
        dt=next((t for t in (.12,.26,.44,.68,.96,1.25,1.53)
                 if gap(p,self.predict(t))<.19+.295*t),1.53)
        est=self.predict(dt)
        if self.agile and gap(p,self.b)<.57 and gap(p,est)<.21:
            est=self.b
        dest=(clip(est[0],2.49),clip(est[1],1.58))
        face=bearing(p,dest)
        if gap(p,dest)<.56 or (abs(angle(face-p[2]))>2.0 and gap(p,dest)<.84):
            face=bearing(self.b,goal)
        self.label(i,'hunt',dest)
        return self.drive(i,dest,face)

    def follow_pass(self):
        """First-time return for a live pass, or release the receiver to shoot."""
        if not self.exchange:
            return
        i,j,start,spot=self.exchange
        a,w=self.friends[i],self.friends[j]
        age=self.t-start
        f,l=relative(w,self.predict(.67))
        closing=self.vx*cos(w[2])+self.vy*sin(w[2])
        if (age>3600 or not w[3] or not a[3] or
            age>1450 and (self.speed<.11 or gap(w,self.b)>gap(w,spot)+.2)):
            self.exchange=None
            self.lock_until=self.t
            return
        channel=(min(2.21,spot[0]+.72),clip(spot[1]*.79,1.21))
        self.label(i,'receive',channel,j)
        ca=self.hold(i) if age<1140 else self.drive(i,channel,0.,.48)
        self.label(j,'receive',self.b,i)
        if (self.continuous and age>760 and .105<f<.256 and abs(l)<.128
                and self.speed>.17 and abs(angle(bearing(self.predict(.67),(2.70,0.))-w[2]))<.48):
            self.exchange=None
            return {i:ca,j:self.launch(j,(2.70,0.),'shot',copysign(1.,l if abs(l)>.012 else -self.vy))}
        if age>680 and .10<f<.25 and abs(l)<.137 and closing<-.09:
            self.exchange=None
            if abs(angle(bearing(self.b,(2.7,0))-w[2]))<.58:
                cw=self.launch(j,(2.77,0.),'shot',copysign(1.,l))
            elif abs(angle(bearing(self.b,channel)-w[2]))<.63:
                cw=self.launch(j,channel,'return',copysign(1.,l),i)
                self.primary=i
                self.lock_until=self.t+2450
            else:
                return
            return {i:ca,j:cw}
        if self.continuous and age<800 and self.speed<.16:
            from flow import collect
            return {i:ca,j:collect(self,i,j)}
        if self.continuous and age>=640 and self.speed>.16:
            from flow import intercept
            move=intercept(self,j)
            if move is None:
                self.exchange=None
                self.lock_until=self.t
                return
            return {i:ca,j:move}
        # Move across the line of the pass, leaving the incoming channel free.
        step=local(w,0.,clip(l,.21))
        return {i:ca,j:self.drive(j,step,w[2],.16) if age>960 and abs(l)>.14 else self.hold(j)}

    def opening_play(self):
        a,w=self.friends['a'],self.friends['w']
        lane=self.lane
        now=self.t-self.begin
        x,y=self.spot
        if self.phase=='setup':
            if direct(self.spot,self.tier,self.seq) or gap(w,self.b)>1.56 or w[0]<a[0]:
                self.phase='open'
                return {'a':self.launch('a',restart_shot(self.spot,self.tier,self.seq),'shot',lane),
                        'w':self.drive('w',(2.04,lane*.45),-.4*lane)}
            target=local(w,.19,-.045*lane)
            self.label('w','receive',target,'a')
            self.phase='sent'
            self.kicks['a']=self.t
            return {'a':self.launch('a',target,'pass',lane,'w'),'w':self.hold('w')}
        if self.phase not in ('sent','return'):
            return
        if now>6800 or not a[3] or not w[3] or (now>1800 and self.phase=='sent' and gap(w,self.b)>.82):
            self.phase='open'
            return
        runner=(min(2.26,x+.60),y+.045*lane)
        if self.phase=='return' and self.vx<-.10:
            # Use the observed exit angle, not the intended one. Run
            # toward the line of the ball and face goal before receiving.
            dt=min(1.5,max(0.,(self.b[0]-a[0]-.22)/(.19-self.vx)))
            runner=(runner[0],y+clip(self.predict(dt)[1]-y,.26))
        self.label('a','receive',runner,'w')
        ca=self.hold('a') if now<940 else self.drive('a',runner,-.065*lane,.51)
        if self.phase=='sent':
            self.label('w','receive',self.b,'a')
            f,l=relative(w,self.b)
            pf,pl=relative(w,self.predict(.62))
            approach=self.vx*cos(w[2])+self.vy*sin(w[2])
            if now>620 and ((.08<pf<.23 and abs(pl)<.15 and approach<-.08)
                           or (.147<f<.255 and abs(l)<.135 and self.speed<.25)):
                self.phase='return'
                foot=copysign(1,pl if abs(pl)>.025 else -lane)
                return {'a':ca,'w':self.launch('w',runner,'return',foot,'a')}
            if f<.07 and now>1200 or now>3100:
                self.phase='open'
                return
            return {'a':ca,'w':self.hold('w')}
        if self.t-self.kicks.get('w',0)>720:
            pf,pl=relative(a,self.predict(1.03))
            if .115<pf<.32 and abs(pl)<.155 and self.vx<-.13 and abs(a[2])<.63:
                self.phase='open'
                self.primary='a'
                return {'a':self.launch('a',(2.77,.38*lane),'shot',copysign(1.,pl)),'w':self.hold('w')}
        if self.t-self.kicks.get('w',0)>1610 or (self.t-self.kicks.get('w',0)>850 and self.vx>-.04):
            self.phase='open'
            self.primary='a'
            self.lock_until=self.t+1700
            return
        return {'a':ca,'w':self.hold('w')}

    def attack_target(self,i,j):
        p=self.friends[i]
        q=self.friends[j]
        a=p[2]
        bx,by=self.b
        side=1 if self.rivals['d'][1]<0 else -1
        goals=[(2.77,z) for z in (.49*side,-.49*side,.14*side)]
        goal=max(goals,key=lambda g:min(.6,path_margin(self.b,g,self.rivals.values()))-.15*abs(g[1]-by))
        receiver=local(q,.20,0.)
        # Pass when the support runner has a clear channel or an opponent
        # closes down a shot. Only the robot's own motion makes contact.
        link=(q[3] and .46<gap(q,self.b)<2.12 and q[0]>bx-.32 and bx<1.9 and
            path_margin(self.b,receiver,self.rivals.values())>.035 and
            abs(angle(bearing(self.b,receiver)-a))<(.70 if self.tier in (5,8,9) else .58) and
            (self.tier in (5,8,9) or path_margin(self.b,goal,self.rivals.values())<.12 or bx<-.62))
        if self.tier==9 and link:
            # Use a clear shot when already facing goal. A pass still wins
            # if the lane is blocked, or our teammate is better placed.
            direct_lane=path_margin(self.b,goal,self.rivals.values())
            in_range=gap(self.b,goal)<2.8 and abs(angle(bearing(self.b,goal)-a))<.52
            link=not (in_range and direct_lane>.06) and (direct_lane<.12 or q[0]>bx+.18)
        if self.continuous and self.tier==9:
            from flow import outlet
            receiver,link=outlet(self,i,j,goal)
        return goal,receiver,link

    def attack(self,i,j):
        if self.continuous:
            from flow import attack
            return attack(self,i,j)
        p=self.friends[i]
        x,y,a,up=p
        bx,by=self.b
        goal,receiver,link=self.attack_target(i,j)
        aim=bearing(self.b,goal)
        fx,fy=relative(p,self.b)
        gap_ball=gap(p,self.b)
        target=receiver if link else goal
        kind='pass' if link else 'shot'
        self.label(i,'carry',target)
        if self.t-self.kicks.get(i,-3000)<1320:
            return self.hold(i)
        if not up:
            return self.hold(i)
        ready=.158<fx<.247 and abs(fy)<.127
        if ready and self.speed<.27 and abs(angle(bearing(self.b,target)-a))<.76:
            since=self.braking.setdefault(i,self.t)
            self.label(i,kind,target,j if link else '')
            if self.t-since>=640:
                return self.launch(i,target,kind,copysign(1.,fy),j if link else '')
            return self.hold(i)
        self.braking.pop(i,None)
        if gap_ball>.47 and (self.agile or bx>x-.10 or gap_ball>.84):
            return self.chase(i,goal)
        if link:
            aim=bearing(self.b,receiver)
        forward,lateral=relative((x,y,aim),self.b)
        if forward<.10 and gap_ball>.15:
            dest=local((bx,by,aim),-.27,-copysign(.265,lateral) if abs(lateral)<.21 else 0.)
        else:
            dest=local((bx,by,aim),.11 if abs(lateral)<.135 else -.18,-clip(lateral*.45,.07))
        face=aim+clip(lateral*.88,.41)
        return self.drive(i,dest,face,.22 if gap_ball<.42 else .36)

    def play(self,poses,ball,now):
        self.t=now
        self.plans={}
        d=self.sign
        def rel(name):
            x,y,r,up=poses[name]
            return x*d,y*d,angle(r-(pi if d<0 else 0.)),up
        self.friends={i:rel(self.team+i) for i in 'awd'}
        for i,p in self.friends.items():
            if not p[3]:
                self.down_at[i]=now
        self.rivals={i:rel(('b' if d==1 else 'r')+i) for i in 'awd'}
        self.b=bx,by=ball[0]*d,-ball[2]*d
        if self.begin is None:
            self.begin=now
            self.spot=self.b
            self.lane=lane_sign(self.b,self.seq)
        if self.old:
            self.vx=.32*self.vx+.68*(bx-self.old[0])/.04
            self.vy=.32*self.vy+.68*(by-self.old[1])/.04
        self.old=self.b
        self.speed=hypot(self.vx,self.vy)
        commands={'d':self.keeper()}
        commands.update(self._outfield(now))
        return {self.team+k:v for k,v in commands.items()}

    def _outfield(self,now):
        if self.board and self.tier==9:
            from combination import Pair
            if self.pair is None:
                self.pair=Pair(self)
            return self.pair.play()
        bx,by=self.b
        commands={}
        pattern=self.opening_play() or self.follow_pass()
        if pattern:
            commands.update(pattern)
        else:
            def cost(i):
                p=self.friends[i]
                return (gap(p,self.predict(.48))+.43*max(0,p[0]-bx)+.15*abs(angle(bearing(p,self.b)-p[2]))
                        +(0. if p[3] else 2.5)+(.24 if i!=self.primary else 0.))
            if self.continuous and now-self.begin<3700 and gap(self.spot,self.b)<.22 and self.friends['a'][3]:
                self.primary='a'
            elif now>=self.lock_until:
                self.primary=min('aw',key=cost)
            i=self.primary
            j='a' if i=='w' else 'w'
            commands[i]=self.attack(i,j)
            p=self.friends[j]
            sign=1 if by<-.15 else (-1 if by>.15 else copysign(1,p[1]))
            dx=.95 if self.tier in (5,8,9) else .67
            tx,ty=clip(bx+dx,2.13),sign*(.55 if bx>.7 else .75)
            if bx>1.42:
                tx=2.12
                ty=sign*.41
            if bx<-.85:
                tx=clip(bx-.30,1.76)
                ty=clip(.34*by,.48)
            if self.t-self.kicks.get(j,-3000)<1400:
                commands[j]=self.hold(j)
            else:
                face=clip(bearing(p,(max(bx,p[0]+.4),by))*.48,.95)
                turn,side=(.72,.40) if self.balanced else (.65,.45)
                if gap(p,(tx,ty))>turn and abs(tx-p[0])<side:
                    face=bearing(p,(tx,ty))
                if gap(p,(tx,ty))<.44 and bx<.9 and p[0]>bx+.32:
                    face=bearing(p,self.b)
                self.label(j,'support',(tx,ty))
                if self.continuous:
                    if -1.88<bx<1.12:
                        tx=min(1.92,bx+.94)
                        ty=clip(by+sign*.59,1.26)
                    face=bearing(p,(2.7,0.)) if gap(p,(tx,ty))<.47 else bearing(p,(tx,ty))
                    self.label(j,'support',(tx,ty))
                commands[j]=self.drive(j,(tx,ty),face,self.pace if self.continuous else (.38 if self.balanced else .46))
        return commands
