"""Pose feedback in SI units. Only writes ordinary gait velocity commands."""
from math import atan2, copysign, hypot
from coach import angle, clip

PIVOT=3.20
CURVE=2.15
STRAFE=.24


class Steering:
    def __init__(self):
        self.turn=0.
        self.mode='stand'
        self.last=None
        self.brake_until=0
        self.reverse_after=0
        self.pivot_start=None
        self.live=False
        self.board=False
        self._field=False
        self._slot=False
        self._curve=False
        self._kind=None
        self._release=0

    def order(self,pose,forward,side,face,limit,kind,near,now):
        self._field=self.board and kind not in ('guard','clear')
        if self._field:
            return self._board_order(forward,side,angle(face-pose[2]),limit,kind,near,now)
        dist=hypot(forward,side)
        target=atan2(side,forward)
        final=angle(face-pose[2])
        if self.last is None or now-self.last>160:
            self.turn=0.
            self.brake_until=0
        if not self.turn:
            self.pivot_start=None
        self.last=now
        if kind=='guard' or kind=='clear':
            # Keep the keeper's chest towards the field. Large yaw corrections
            # take precedence over translation after a dive or collision.
            self.turn=0.
            if abs(final)>.69:
                self.mode='recover_yaw'
                return 0.,0.,clip(3.8*final,PIVOT)
            self.mode='shuffle'
            if abs(side)>.105:
                # Keep both feet in the fast side-step phase until close
                # enough to the intercept to correct depth and heading.
                return clip(.80*forward,.04),clip(2.75*side,STRAFE),clip(.68*final,.11)
            return (clip(1.60*forward,limit if abs(side)<.06 else .085),
                    clip(2.75*side,STRAFE),clip(1.5*final,.24 if abs(side)>.06 else .67))
        # Lead runners face the path during travel, then square up at the
        # destination. Do not backpedal to chase a distant ball.
        if self.live and kind in ('set','screen','receive'):
            # Square to the strike line using a short backward or side step,
            # never an about-face to cover the last few centimetres.
            self.turn=0.
            if abs(final)>.84:
                self.mode='align'
                return 0.,0.,clip(3.4*final,2.54)
            self.mode='backstep' if forward<-.06 else 'position'
            cap=min(limit,.23)
            return clip(2.35*forward,cap),clip(2.45*side,.23 if kind=='receive' else .18),clip(2.60*final,.75)
        if kind=='pivot':
            error=final
        elif kind=='hunt':
            error=target
        elif kind in ('carry','support'):
            blend=clip((dist-(.18 if kind=='carry' else .14))/.24,.5)+.5
            if abs(target)>1.7 and dist>.30:blend=1.
            error=angle(final+blend*angle(target-final))
        else:
            error=final
        if self.turn and abs(error)<.69:
            self.turn=0.
        if abs(error)>1.27 and not self.turn:
            self.turn=copysign(1.,error)
            self.pivot_start=now
        if self.turn:
            # Don't reverse the first planted foot on +/-pi sensor jitter.
            if abs(error)<2.77:
                self.turn=copysign(1.,error)
            self.mode='pivot'
            # Ease off during the second half of a sustained U-turn.
            cap=2.68 if now-self.pivot_start>=1080 else PIVOT
            return 0.,0.,self.turn*min(cap,4.3*abs(error))
        if kind=='pivot':
            self.mode='align'
            return 0.,0.,clip(4.3*error,PIVOT)
        if kind=='support' and dist<.135:
            self.mode='align'
            return 0.,0.,clip(3.75*final,PIVOT)
        if kind=='carry' and dist<.275:
            self.mode='position'
            return (min(limit,max(-.092,1.22*forward)),clip(1.65*side,.158),
                    clip(2.35*final,.90 if abs(side)<.1 else .48))
        speed=min(limit,max(0.,forward*1.54))
        if self.live:
            if near<.36:speed=min(speed,.205)
            elif near<.46:speed=min(speed,.32)
        elif near<.48:speed=min(speed,.18)
        elif near<.62:speed=min(speed,.31)
        if abs(error)>(.45 if self.live else .34):
            self.mode='curve'
            return min(.176,speed),clip(side,.035),clip(3.25*error,1.8 if self.live else CURVE)
        if abs(side)>.17 and forward<.26:
            self.mode='shuffle'
            return clip(speed,.105),clip(1.8*side,STRAFE),clip(1.7*error,.28)
        self.mode='run'
        return speed,clip(1.3*side,.027 if speed>.30 else .095),clip(2.15*error,.31 if speed>.30 else .67)

    def blend(self,old,order):
        if self.board and self._field:
            return self._board_blend(old,order)
        # Brake the extended leg before applying full hip rotation.
        vx,vy,w=order
        if self.live:
            if old[0]>.31:
                self.reverse_after=self.last+560
            if self.last<self.reverse_after and vx<0:
                vx=0.
        if abs(old[0])>.27 and abs(w)>.65:
            self.brake_until=self.last+120
        if self.last<self.brake_until:
            w=clip(w,.32)
            vy=clip(vy,.028)
        if abs(old[2])>.7:
            vx=clip(vx,.18)
            vy=clip(vy,.06)
        ramp=(.057 if self.live else .068) if vx>old[0] else .058
        out=[a+clip(b-a,d) for a,b,d in zip(old,(vx,vy,w),(ramp,.052,.395))]
        if self.mode in ('pivot','curve','run') and out[0]<0:
            out[0]=0.
        return out

    def _board_order(self,f,s,face,limit,kind,near,now):
        """Use the path bearing to travel, and the tactical heading at a station."""
        if self.last is None or now-self.last>160 or now<self.last:
            self.turn=0.
            self.pivot_start=None
            self._kind=None
            self.brake_until=self.reverse_after=self._release=0
        if kind!=self._kind:
            self._slot=self._curve=False
        self.last=now
        self._kind=kind
        distance=hypot(f,s)
        path=atan2(s,f)
        if kind in ('support','receive'):
            self._slot=distance<(.55 if self._slot else .42)
        elif kind=='hunt':
            # The approach waypoint can jump across the feet when the ball
            # passes a shoulder. Step around it without chasing its azimuth.
            self._slot=distance<(.42 if self._slot else .34) and (f<.14 or abs(s)>.11)
        elif kind=='carry':
            self._slot=distance<(.34 if self._slot else .26)
        else:
            self._slot=kind in ('set','screen')

        if self._slot and kind=='hunt':
            # Do not turn through pi to cover a small negative forward error.
            error=0. if abs(s)<.020 else clip(atan2(s,max(.24,f)),.54)
        elif self._slot or kind=='pivot':
            error=face
        else:
            error=path

        # A direction latch across +/-pi prevents alternate feet from being
        # ordered to initiate opposite turns on consecutive 40 ms ticks.
        if self.turn and (abs(error)<.65 or (self.turn*error<0 and abs(error)<2.50)):
            self.turn=0.
            self._release=now+160
        if not self.turn and abs(error)>1.36 and now>=self._release:
            self.turn=copysign(1.,error)
            self.pivot_start=now
        if self.turn:
            self.mode='pivot'
            self._curve=False
            cap=2.35 if self._slot or near<.44 else (2.68 if now-self.pivot_start>=1080 else PIVOT)
            return 0.,0.,self.turn*min(cap,3.9*abs(error))
        if kind=='pivot' or (self._slot and abs(error)>.90):
            self.mode='align'
            return 0.,0.,clip(3.35*error,2.15)

        if self._slot:
            self._curve=False
            if abs(f)<.023:f=0.
            if abs(s)<.020:s=0.
            if abs(error)<.065:error=0.
            if abs(s)>.095 and abs(f)<.20 and abs(error)<.72:
                self.mode='shuffle'
                return clip(.86*f,min(.064,limit)),clip(2.65*s,.218),clip(.75*error,.16)
            self.mode='backstep' if f<-.055 else 'position'
            backward=.10 if kind=='hunt' else .15
            vx=min(limit,.23,max(-backward,2.15*f))
            return vx,clip(2.1*s,.15),clip(2.35*error,.42 if abs(s)>.07 else .67)

        speed=min(limit,max(0.,1.8*f))
        if near<.36:speed=min(speed,.19)
        elif near<.48:speed=min(speed,.31)
        self._curve=abs(error)>(.31 if self._curve else .49)
        if self._curve:
            self.mode='curve'
            return min(.17,speed),clip(s,.032),clip(3.15*error,1.72)
        self.mode='run'
        return speed,clip(1.3*s,.027 if speed>.30 else .08),clip(2.15*error,.31 if speed>.30 else .62)

    def _board_blend(self,old,order):
        """Finish braking the supporting leg before a turn or a lateral push."""
        x,y,w=order
        if old[0]>.31:
            self.reverse_after=self.last+560
        if self.last<self.reverse_after and x<0:
            x=0.
        if abs(old[0])>.25 and (abs(w)>.55 or abs(y)>.09):
            self.brake_until=self.last+200
        if self.last<self.brake_until or abs(old[0])>.30:
            w=clip(w,.31)
            y=clip(y,.028)
        if abs(old[1])>.09 and abs(w)>.55:
            w=clip(w,.31)
        if abs(old[2])>.64:
            x=clip(x,.17)
            y=clip(y,.04)
        if old[2]*w<0 and abs(old[2])>.28:
            w=0.
        return [a+clip(b-a,d) for a,b,d in zip(old,(x,y,w),(.057,.043,.36))]

