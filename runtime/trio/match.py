"""Webots supervisor for a single-ball 3v3 practice match."""
import json
import math
import os
from pathlib import Path
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from controller import Supervisor
from PIL import Image
from team_bridge import TeamProcess
from board_rules import Round, panels, corners, wall_id
from live_rules import center_lineup, crossing
from levels import coach_for
from ros_referee import RosReferee

controllers = {}
run=Path(os.environ['ARENA_RUN_DIR'])
opts=json.loads((run/'settings.json').read_text())
dt=opts['dt']
sim=Supervisor()
names='ra rw rd ba bw bd'.split()
players={p:sim.getFromDef(p.upper()) for p in names}
ball=sim.getFromDef('BALL')
board = opts.get('board',False)
walls={item[0]:sim.getFromDef(wall_id(item[0])) for item in [*panels(),*corners()]} if board else {}
cam=sim.getDevice('broadcast')
ros=RosReferee(names)

def pose(node):
    m=node.getPose()
    return [m[3],-m[11],math.atan2(-m[8],m[0]),m[6]>.5 and m[7]>.20]

def facing(yaw):
    c,s=math.cos(yaw/2),math.sin(yaw/2)
    n=math.sqrt(1+s*s)
    return [-c/n,s/n,s/n,2*math.acos(c/math.sqrt(2))]

def place_ball(spot):
    ball.getField('translation').setSFVec3f([spot[0],.080,-spot[1]])
    ball.getField('rotation').setSFRotation([0.,0.,1.,math.pi/2])
    ball.resetPhysics()


def full_reset(epoch,reason='opening'):
    """Rebuild both teams at a neutral centre ball."""
    if epoch:
        ros.reset(names)
    seq=epoch+opts['seed']
    layout=center_lineup(seq,board)
    for name,node in players.items():
        if epoch:
            node.loadState("lineup")
        x,y,yaw,_=layout[name]
        node.getField('translation').setSFVec3f([x,.413218,-y])
        node.getField('rotation').setSFRotation(facing(yaw))
        node.resetPhysics()
    place_ball((0.,0.))
    coaches=[]
    for c,key in [('r','red'),('b','blue')]:
        if opts[key]=='custom':
            variable='KINETIK_'+key.upper()
            if c not in controllers:
                controllers[c] = TeamProcess(c, os.environ[variable], run/(key+'.log'),
                                             os.environ[variable+'_DIR'])
            coaches.append(controllers[c])
            continue
        team = coach_for(c,opts[key],opts['pace'],seq,False,opts['drag'],opts.get('balanced',False))
        team.continuous=True
        team.board=board
        team.relay=(c=='r')==(opts['seed']%4<2)
        coaches.append(team)
    return coaches,dict(scope='all',spot=[0.,0.],lineup=layout,reason=reason)


def tick():
    if sim.step(dt)==-1:
        raise RuntimeError('Webots stopped')
    ros.tick(sim.getTime(),players)

def save(t,size,buf):
    image=Image.frombytes('RGB',size,buf,'raw','BGRX')
    image.save(run/'snapshots'/f'{t}.jpg',quality=91,subsampling=0)

def play():
    capture=opts['capture']
    ros.wait_ready()
    portraits={p:sim.getDevice('back_'+p) for p in names}
    for i in range(2600//dt):
        if i==2600//dt-10:
            for device in portraits.values():
                device.enable(5*dt)
        tick()
    for p,device in portraits.items():
        device.saveImage(str(run/(p+'.jpg')),95)
        device.disable()
        players[p].saveState("lineup")
    epoch=red=blue=0
    coaches,initial=full_reset(0)
    if capture:
        cam.enable(capture)
    start=time.monotonic()
    duration=opts['seconds']*1000

    clock=Round()
    bounces=[]
    active=set()
    restart=None
    last_touch=None
    touches=[]
    live_touch=False
    lastseen=0
    prepare=0
    plans={}
    future=None
    with (run/'game.jsonl').open('w',buffering=1) as log, ThreadPoolExecutor(max_workers=1) as pool:
        for t in range(dt,duration+1,dt):
            tick()
            event=''
            change=None
            reason=''
            b=list(ball.getPosition())
            frame=None
            if capture and not t%capture:
                frame=bytes(cam.getImage())
            if restart is None:
                # Count a touch only for a contact point shared by the ball and an articulated body.
                def key(cp):
                    return tuple(round(c,6) for c in cp.getPoint())
                contacts=[c for c in ball.getContactPoints() if c.getPoint()[1]>.003]
                points={key(c) for c in contacts}
                if board:
                    # ContactPoint IDs can identify the queried Solid itself.
                    # Intersect both surfaces just as for players.
                    hit=set()
                    if points and (abs(b[0])>2.27 or abs(b[2])>1.32):
                        hit={name for name,node in walls.items()
                             if any(key(c) in points for c in node.getContactPoints())}
                    bounces.extend(dict(t=t,wall=w,ball=b) for w in sorted(hit-active))
                    active=hit
                if points:
                    for name,node in players.items():
                        if any(key(c) in points for c in node.getContactPoints(True)):
                            if t-prepare<240:
                                raise RuntimeError('Unexpected contact at centre before release')
                            last_touch=name
                            live_touch=True
                            if not touches or name!=touches[-1]:
                                touches.append(name)
                event=crossing(b,live_touch)
                if board:
                    if event=='out':
                        raise RuntimeError(f'Ball escaped a physical board at {t}: {b}')
                    if not event and t<duration:
                        reason=clock.check(t,b)
                if event.startswith('goal_'):
                    red+=int(event=='goal_red')
                    blue+=int(event=='goal_blue')
                    restart=t+800
            elif t>=restart and t%40==0 and t<duration:
                reason='after_goal'
            if reason:
                epoch+=1
                coaches,change=full_reset(epoch,reason)
                clock=Round(t)
                active.clear()
                restart=None

                prepare=t
                last_touch=None
                live_touch=False
                event='kickoff'
            if t==40:
                event='kickoff'
                change=initial
            if t==duration and not event:
                event='end'
            extension=clock.extension if not event and restart is None else 0
            if not t%40 or event or extension:
                poses={n:pose(node) for n,node in players.items()}
                cmd={}
                plans={}
                measured=b
                observe_only = t%40!=0 and not event
                if observe_only:
                    pass
                elif measured and t-prepare>=240 and restart is None and t<duration and event!='kickoff' and not ros.pending:
                    for coach in coaches:
                        if isinstance(coach, TeamProcess):
                            cmd.update(coach.play(poses,measured,t,epoch,red,blue))
                        else:
                            cmd.update(coach.play(poses,measured,t))
                        plans.update(getattr(coach,'plans',{}))
                else:
                    cmd={n:{'walk':[0.,0.,0.]} for n in names}
                if not observe_only:
                    ros.publish({'epoch':epoch,'cmd':cmd})
                row=dict(t=t,ball=b,red=red,blue=blue,event=event,players=poses,epoch=epoch,restart=change,
                         tilt={n:[round(q[6],3),round(q[4],3),round(q[7],3)]
                               for n,node in players.items() for q in [node.getPose()]},
                         touches=touches,last_touch=last_touch,seen=lastseen,estimate=measured,plans=plans,
                         walk={k:c.get('walk') for k,c in cmd.items()},
                         primary=[c.primary for c in coaches],shots=[p for p in cmd if 'kick' in cmd[p]],
                         foot_speed={p:c.get('kick_speed',1.) for p,c in cmd.items() if 'kick' in c},
                         bounces=bounces,extension=extension,
                         wall=round(time.monotonic()-start,3))
                log.write(json.dumps(row,separators=(',',':'))+'\n')
                touches=[]
                bounces=[]
                if event or not t%5000:
                    print(t,red,blue,event,[round(v,2) for v in b],round(t/1000/max(.01,row['wall']),2),flush=True)
                    (run/'heartbeat').touch()
            if capture and not t%capture:
                if future:
                    future.result()
                future=pool.submit(save,t,(cam.getWidth(),cam.getHeight()),frame)
        if future:
            future.result()
    wall=time.monotonic()-start
    (run/'outcome.json').write_text(json.dumps(dict(red=red,blue=blue,seconds=duration/1000,wall=wall,rtf=duration/1000/wall)))

try:
    play()
except Exception:
    traceback.print_exc()
    (run/'failed').write_text(traceback.format_exc())
    sim.simulationQuit(1)
else:
    sim.simulationQuit(0)
finally:
    for worker in controllers.values():
        worker.close()
