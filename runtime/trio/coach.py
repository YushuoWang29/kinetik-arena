"""Central tactics for preset-only scrimmages. Positions expressed in metres, Y left."""
from math import atan2, sin, cos, hypot, pi

def clip(x,m):
    return min(m,max(-m,x))

def angle(a):
    return atan2(sin(a),cos(a))

class Coach:
    def __init__(self,color,tier,pace):
        self.team=color
        self.tier=tier
        self.pace=pace
        self.sign=1 if color=='r' else -1
        self.primary='a'
        self.prev=None
        self.vx=self.vy=0.
        self.lane=0.
        self.start=None
        self.cooldown={}
        self.brakes={}
        self.next_shot={}
        self.previous_walk={}

    def play(self, poses, ball, now):
        self.start=self.start or now
        d=self.sign
        def rel(p):
            x,y,yaw,up=poses[p]
            return x*d,y*d,angle(yaw-(pi if d<0 else 0)),up
        friends={i:rel(self.team+i) for i in 'awd'}
        other={i:rel(('r' if d<0 else 'b')+i) for i in 'awd'}
        bx,by=ball[0]*d,-ball[2]*d
        if self.prev:
            self.vx=.75*self.vx+.25*(bx-self.prev[0])/.04
            self.vy=.75*self.vy+.25*(by-self.prev[1])/.04
        self.prev=bx,by
        bx+=clip(self.vx*.24,.18)
        by+=clip(self.vy*.24,.15)
        def cost(i):
            x,y,r,up=friends[i]
            return (hypot(x-bx,y-by)+max(0,x-bx)*.85+(.28 if i!=self.primary else 0)
                    + (2 if not up else 0) +(.32 if i=='w' and self.tier==1 else 0))
        self.primary=min('aw',key=cost)
        commands={}
        for i,(x,y,yaw,up) in friends.items():
            dist=hypot(bx-x,by-y)
            speed=self.pace
            rx,ry=ball[0]*d-x,-ball[2]*d-y
            fx,fy=rx*cos(yaw)+ry*sin(yaw),-rx*sin(yaw)+ry*cos(yaw)
            if now<self.cooldown.get(i,0):
                self.previous_walk.pop(i,None)
                commands[self.team+i]={'walk':[0.,0.,0.]}
                continue
            if up and i in (self.primary,'d') and abs(yaw)<1.28 and now>=self.next_shot.get(i,0):
                near=(.162<fx<.249 and abs(fy)<.128)
                opening=now-self.start<440 and near
                prepare=near and (.012<abs(fy)<.125 or i=='d') and hypot(self.vx,self.vy)<.25
                if opening or prepare or i in self.brakes:
                    wait=self.brakes.setdefault(i,now+(40 if opening else 640))
                    if now<wait:
                        self.previous_walk.pop(i,None)
                        commands[self.team+i]={'walk':[0.,0.,0.],'head':[0.,-1.12]}
                        continue
                    del self.brakes[i]
                    if near:
                        target=0. if opening else clip(angle(atan2(.42*(1 if fy>0 else -1)-by,max(.18,2.7-bx))-yaw),.08)
                        commands[self.team+i]={'kick':[.15,.08 if fy>0 else -.08,target],'head':[0.,-1.1]}
                        self.cooldown[i]=now+1440
                        self.next_shot[i]=now+3600
                        continue
            if i=='d':
                tx=-2.4 if self.tier<3 else -2.34+clip((-.9-bx)*.14,.15)
                ty=clip(by*(.21,.55,.77)[self.tier-1]+clip(self.vy*.3,.17),.56)
                if bx<-2.10 and abs(by)<.81 and self.tier>=2:
                    tx,ty=bx+.2,by
                face=clip(atan2(by-y,max(.5,bx-x)),.32)
            elif i==self.primary:
                # Approach from the goal side, then drive through a free lane.
                if abs(bx)<.9 and dist>.32:
                    self.lane=.44 if by>=0 else -.44
                goal_y=self.lane if self.tier>1 else 0.
                if self.tier==3 and abs(by)>.78:
                    goal_y=clip(by*.42,.48)
                if self.tier==3 and bx>.55 and abs(by)<.55:
                    goal_y=-.47 if other['d'][1]>0 else .47
                aim=clip(atan2(goal_y-by,max(.2,2.70-bx)),1.1)
                dx,dy=bx-x,by-y
                behind=dx*cos(aim)+dy*sin(aim)
                lateral=dy*cos(aim)-dx*sin(aim)
                if behind<.10 and dist>.20:
                    tx=bx-.31
                    ty=by+(.26 if y>=by else -.26) if behind<-.04 and abs(lateral)<.21 else by
                    face=aim
                else:
                    tx=bx-(.20 if dist>.43 else -.18)*cos(aim)
                    ty=by-(.20 if dist>.43 else -.18)*sin(aim)
                    face=angle(aim+clip(atan2(lateral,max(.28,behind))*.72,.88))
                    if behind>.2 and dist>.52:
                        face=atan2(ty-y,tx-x)
            else:
                side=-1 if by>.18 else (1 if by<-.18 else (1 if y>0 else -1))
                if self.tier==1:
                    tx,ty=clip(bx-.87,1.45),side*.94
                elif self.tier==2:
                    tx,ty=clip(bx-.42,1.6),side*.71
                else:
                    tx,ty=clip(bx+.46 if bx>-.6 else bx-.42,1.94),side*.75
                    if bx>1.45:
                        tx,ty=2.05,side*.43
                face=clip(atan2(by-y,max(.4,bx-x))*.44,.50)
            dx,dy=tx-x,ty-y
            # Separate attacking lanes. Never move the simulated bodies directly.
            if i!=self.primary:
                for j,(xx,yy,_,_) in friends.items():
                    gap=hypot(xx-x,yy-y)
                    if i!=j and 0<gap<.68:
                        dx+=(x-xx)*(.68-gap)*2/gap
                        dy+=(y-yy)*(.68-gap)*2/gap
            if i!='d':
                for xx,yy,_,_ in other.values():
                    gap=hypot(xx-x,yy-y)
                    if 0<gap<.55 and (dist>.36 or i!=self.primary):
                        dx+=(x-xx)*(.55-gap)*2/gap
                        dy+=(1 if y>=yy else -1)*(.55-gap)*1.5
            f=dx*cos(yaw)+dy*sin(yaw)
            l=-dx*sin(yaw)+dy*cos(yaw)
            turn=angle(face-yaw)
            vx=max(-min(.15,speed*.34),min(speed,f*1.38))
            gain=min(1.8,max(1.,speed/.285))
            vy=clip(l*.7,.06*gain)
            if speed>.46:
                # 2.84 Hz profile. Brake before the shooting foot arrives.
                if dist<.48:
                    vx=min(vx,.22)
                if abs(l)>.29 and f>0 and i!='d':
                    turn=clip(turn+.3*atan2(l,max(.24,f)),1.1)
                vy=clip(vy,.066)
            if abs(turn)>.55:
                vx*=.52
            if abs(vx)>.32:
                vy=clip(vy,.060)
                turn=clip(turn,.40)
            if hypot(dx,dy)<.065 and abs(turn)<.14:
                vx=vy=turn=0.
            walk=[vx,vy,clip(turn*1.45,.76 if speed>.46 else .70*gain)]
            if speed>.46:
                old=self.previous_walk.get(i,[0.,0.,0.])
                if not up:
                    walk=[0.,0.,0.]
                elif vx>.38:
                    walk[1]=clip(vy,.035)
                    walk[2]=clip(walk[2],.32)
                walk=[a+clip(b-a,dv) for a,b,dv in zip(old,walk,(.066,.018,.12))]
                self.previous_walk[i]=walk
            commands[self.team+i]={'walk':walk,'head':[0.,-.72]}
        return commands
