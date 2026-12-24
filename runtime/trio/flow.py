"""Off-ball approach and finishing without a designated set-piece taker."""
from math import copysign
from tactics import angle,bearing,gap,relative,local,clip,path_margin


def outlet(team,i,j,goal):
    p,q=team.friends[i],team.friends[j]
    b=team.b
    # Lead a running winger, but leave a stationary receiver's feet alone.
    # Wind-up and flight give a runner time for a few steps. A player
    # already facing us will meet the ball slightly in front of their feet.
    receiver=local(q,.17,0.)
    close=gap(p,b)<.78
    if not q[3] or not close or b[0]>1.62 or q[0]<b[0]-.19 or not .40<gap(q,b)<2.20:
        return receiver,False
    if b[0]>.42 and (abs(b[1])<.78 or path_margin(b,goal,team.rivals.values())>.055):
        return receiver,False
    if q[0]-b[0]<.28 and abs(q[1])>abs(b[1])-.28:
        return receiver,False
    clear=path_margin(b,receiver,team.rivals.values())
    return receiver,(clear>-.115 and abs(angle(bearing(b,receiver)-p[2]))<1.52)


def collect(team,i,j):
    """Continue the run during the kicker's wind-up, setting up the next touch."""
    a,w=team.friends[i],team.friends[j]
    aim=bearing(team.b,local(w,.16,0.))
    reach=min(1.48,max(.66,gap(team.b,w)))
    dest=local((*team.b,aim),reach,0.)
    if gap(w,dest)<.12:
        return team.hold(j)
    team.label(j,'receive',dest)
    return team.drive(j,dest,bearing(w,dest),.42)


def intercept(team,j):
    """Run to the actual flight line, allowing the feet to cushion the ball."""
    p=team.friends[j]
    vx,vy=team.vx,team.vy
    speed=team.speed
    dt=sum((p[k]-team.b[k])*v for k,v in enumerate((vx,vy)))/max(.01,speed**2)
    if dt<-.18:
        return None
    contact=team.predict(min(1.6,max(0.,dt)))
    look=bearing(p,team.b)
    heading=bearing(contact,(2.7,0.))
    finish=abs(angle(heading-p[2]))<.90 and vx>.04
    if finish:
        # Give a through ball space to pass in front of the torso. Turn to
        # the net rather than toward the incoming ball while it crosses.
        contact=team.predict(min(2.10,max(0.,dt)+.34))
        dest=local((*contact,heading),-.198,.069*copysign(1.,vy))
    else:
        dest=(clip(contact[0]+vx*.13/speed,2.5),clip(contact[1]+vy*.13/speed,1.55))
    team.label(j,'receive',contact)
    if gap(p,dest)<.065:
        return team.hold(j)
    if finish:
        return team.drive(j,dest,heading,.23)
    if gap(p,dest)>.40 and dt>1.:
        return team.drive(j,dest,bearing(p,dest),.43)
    return team.drive(j,dest,p[2] if dt<.8 else look,.28)


def attack(team,i,j):
    p=team.friends[i]
    ball=team.b
    bx,by=ball
    goal,receiver,link=team.attack_target(i,j)
    distance=gap(p,ball)
    fx,fy=relative(p,ball)
    target=receiver if link else goal
    aim=bearing(ball,target)
    foot_error=copysign(.19 if link else .105,fy) if abs(fy)>.021 else 0.
    error=angle(aim-p[2]-foot_error)
    team.label(i,'carry',target)
    if not p[3] or team.t-team.kicks.get(i,-3000)<1320:
        team.braking.pop(i,None)
        return team.hold(i)
    if (not link and fx>.18 and distance<.92 and abs(error)<.32 and abs(fy)<.128
            and team.speed<.38 and (bx>1.18 or team.speed>.10)):
        # When the next step can keep a rolling ball going straight towards
        # goal, sprint through it. Save the long wind-up for a stationary ball.
        team.braking.pop(i,None)
        team.plans[team.team+i]['push']=True
        return team.drive(i,local((*ball,aim),.26,-.041*copysign(1.,fy)),aim,.40)
    # If beaten to a slow ball, close the shooting lane. Shoulder-to-shoulder
    # challenges are still possible; avoid running through a dribbler's back.
    field=[q for q in team.rivals.values() if q[3] and q[0]>bx-.06]
    rival=min((gap(q,ball) for q in field),default=9.)
    if (rival<.34 and rival+.14<distance and team.speed<.17 and bx>-1.98
            and not (p[0]>bx and distance<.65)):
        team.braking.pop(i,None)
        dest=(bx-.72,clip(.82*by,1.35))
        team.label(i,'screen',dest)
        if gap(p,dest)>.43:
            team.label(i,'hunt',dest)
            return team.drive(i,dest,bearing(p,dest))
        return team.drive(i,dest,bearing(p,ball),.22)
    if distance>.55 and team.speed>.23 and gap(p,team.predict(.82))<distance:
        team.braking.pop(i,None)
        return team.chase(i,goal)
    # Brake only when the next swing can reach the ball. Permit a little
    # residual roll while settling so we do not repeatedly restart the timer.
    if .154<fx<.251 and .023<abs(fy)<.124 and team.speed<.31 and abs(error)<(.246 if link else .31):
        team.label(i,'pass' if link else 'shot',target,j if link else '')
        since=team.braking.setdefault(i,team.t)
        if team.t-since>=(280 if link else 360):
            return team.launch(i,target,'pass' if link else 'shot',copysign(1.,fy),j if link else '')
        if team.t-since<680:
            return team.hold(i)
    team.braking.pop(i,None)
    # Close on the strike pocket on the goal side, not the centre of the ball.
    f,s=relative((p[0],p[1],aim),ball)
    foot=copysign(1.,s if abs(s)>.028 else team.lane)
    if distance>.49:
        est=team.predict(min(1.9,distance*2.35))
        dest=local((*est,aim),-.205,-.085*foot)
        if f<.15 and abs(s)<.36:
            dest=local((*est,aim),-.13,-.34*foot)
        dest=clip(dest[0],2.53),clip(dest[1],1.57)
        team.label(i,'hunt',dest)
        return team.drive(i,dest,bearing(p,dest))
    if f<.095 and abs(s)<.255:
        # Circle the outside of a loose ball. Choose the infield path at a touchline.
        turn=foot if abs(by)<1.27 else copysign(1.,by)
        dest=local((*ball,aim),-.12,-.315*turn)
        team.label(i,'hunt',dest)
        return team.drive(i,dest,bearing(p,dest),.31)
    heading=aim-(.19 if link else .105)*foot
    pocket=local((*ball,heading),-.208,-.078*foot)
    if gap(p,pocket)>.27 and f<.16:
        team.label(i,'hunt',pocket)
        return team.drive(i,pocket,bearing(p,pocket),.39)
    if .01<fx<.19 and abs(fy)<.135 and abs(error)<.49:
        # A close body challenge is often better finished with the next step.
        if link:
            team.label(i,'pass',target,j)
        team.plans[team.team+i]['push']=True
        return team.drive(i,local((*ball,aim),.19,-.035*foot),aim,.34)
    team.label(i,'set',target)
    return team.drive(i,pocket,heading)

