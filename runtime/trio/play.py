"""KINETIK 3v3 local Webots launcher. Each match gets its own project."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pitch import pitch
from jersey import number, roster, configure
from levels import LEVELS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NAMES = "ra rw rd ba bw bd".split()


def world(path, width, shadows, numbers, board=False):
    data = path.read_text()
    title, ref = data.split('DEF PITCH')[0], data[data.index('DEF REFEREE'):]
    ref = ref.replace('0 10 11', '0 4.35 4.785').replace('0.835', '1.12')
    title = title.replace("intensity 1 ambientIntensity 0.6","intensity 1.3 ambientIntensity 0.72 castShadows TRUE")
    title = title.replace("0.5 -1 0.4 intensity 0.6", "0.5 -1 0.4 intensity 0.74")
    if not shadows:
        title=title.replace("castShadows TRUE","castShadows FALSE")
    ref = ref.replace('width 1280', f'width {width}').replace('height 720', f'height {width*9//16}')
    walls = ''
    if board:
        from board_rules import CONTACT, solids
        assert title.count('WorldInfo {')==1 and 'contactProperties' not in title
        title = title.replace('WorldInfo {','WorldInfo {\n  '+CONTACT)
        walls = solids()
    objs = [title, pitch(), walls, '''DEF BALL RobocupSoccerBall {
      name "match ball" translation 0 0.08 0 rotation 0 0 1 1.57079632679
    }''']
    portraits=[]
    for p in NAMES:
        color = 'Red' if p[0]=='r' else 'Blue'
        rot = '-1 0 0 1.570796326795' if p[0]=='r' else '0 .707106781187 .707106781187 3.14159265359'
        x = (-1 if p[0]=='r' else 1)*dict(a=.49, w=1.12, d=2.38)[p[1]]
        z = 0 if p[1]=='d' else (1 if x<0 else -1)*(.24 if p[1]=='a' else -.85)
        portraits.append(f'''Camera {{
          name "back_{p}" translation {x+math.copysign(.49,x)} .41 {z}
          rotation {rot} width 480 height 360 fieldOfView .74
          near .02 far 10 antiAliasing TRUE
        }}''')
        objs.append(f'''DEF {p.upper()} Kinetik{color} {{
          name "{p}" translation {x} 0.413218 {z} rotation {rot}
          {number(numbers[p],p[0])}
          controller "arena_player" controllerArgs [ "{p}" ]
        }}''')
    ref=ref.replace('children [','children [\n'+'\n'.join(portraits),1)
    path.write_text('\n'.join([*objs,ref]))


def stage(project, args):
    for folder in ('protos', 'vendor'):
        shutil.copytree(ROOT/'model'/folder, project/folder)
    for folder in ('controllers', 'worlds'):
        shutil.copytree(ROOT/'sim'/folder, project/folder)
    ref = project/'controllers/arena_referee'
    ref.mkdir()
    shutil.copyfile(HERE/'match.py',ref/'arena_referee.py')
    configure(project/'protos',args.motor,args.torque)
    path = project/'worlds/arena.wbt'
    (project/'worlds/base.wbt.in').rename(path)
    world(path,args.width,False,args.numbers,True)
    sphere = project/'vendor/projects/objects/balls/protos/RobocupSoccerBall.proto'
    data = sphere.read_text()
    assert 'linear 0.77' in data and 'angular 0.77' in data
    data = data.replace('baseColor 0.8 0.8 0.8','baseColor 1 0.64 0.006 emissiveColor 0.25 0.11 0')
    sphere.write_text(data.replace('linear 0.77',f'linear {args.drag}').replace('angular 0.77',f'angular {args.drag}'))
    return path


def start(cmd, env, cwd, log):
    with log.open("wb") as handle:
        return subprocess.Popen(cmd, cwd=cwd, env=env, stdout=handle,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)


def cleanup(proc):
    for sig in (signal.SIGTERM,signal.SIGKILL):
        try:
            os.killpg(proc.pid,sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(timeout=5)
            return
        except subprocess.TimeoutExpired:
            pass


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('run',type=Path,help='New directory for this match')
    a.add_argument('--red',choices=(*LEVELS, 'custom'),default='high')
    a.add_argument('--blue',choices=(*LEVELS, 'custom'),default='medium')
    a.add_argument('--seconds',type=int,default=300)
    a.add_argument('--headless',action='store_true')
    a.add_argument('--capture',type=int,choices=(0,40),default=0,help='40 for 25 fps JPEGs')
    a.add_argument('--seed',type=int,default=0)
    args = a.parse_args()
    if not 1<=args.seconds<=300:
        a.error('Expected 1 to 300 simulated seconds')
    args.teams = {}
    for side in ('red', 'blue'):
        name = getattr(args,side)
        if name=='custom':
            var='KINETIK_'+side.upper()
            if not all(os.getenv(var+suffix) for suffix in ('', '_DIR','_META')):
                a.error('Start a custom team with python3 arena.py play')
            args.teams[side]=dict(json.loads(os.environ[var+'_META']),kind='custom')
        else:
            args.teams[side]=dict(kind='baseline',name=name)
            setattr(args,side,LEVELS[name])
    args.width, args.motor, args.torque = 1280, 2., 1.6
    args.dt, args.pace, args.drag = 8, .54, .18
    args.balanced = args.board = args.continuous = args.recovery = args.power = True
    args.vision, args.sprint = False, 'sprint4'
    args.numbers = roster(NAMES, args.seed)
    args.gait = json.loads((ROOT/'model/config/shortstep.json').read_text())
    dest=args.run.resolve()
    if dest.exists():
        a.error(f'Output directory already exists: {dest}. Use a new name.')
    if not args.headless and not os.getenv("DISPLAY"):
        a.error('No display. Add --headless or use an X11 desktop.')
    domain = int(os.environ['ROS_DOMAIN_ID'])
    if not 0<=domain<=232:
        a.error('ROS_DOMAIN_ID must be in 0..232')
    dest.mkdir(parents=True)
    (dest/'snapshots').mkdir()
    (dest/'settings.json').write_text(json.dumps(vars(args),default=str,indent=2))
    env = dict(os.environ,ARENA_RUN_DIR=str(dest),ARENA_CAMERA_MS='40',
               WEBOTS_DISABLE_SAVE_SCREEN_PERSPECTIVE='1')
    print(f'Output: {dest}',flush=True)
    with tempfile.TemporaryDirectory(dir=dest,ignore_cleanup_errors=True) as project:
        tmp = Path(project)
        path = stage(tmp,args)
        cmd = [str(Path(env['WEBOTS_HOME'])/'webots'),'--stdout','--stderr','--batch',f'--port={12000+domain}']
        if args.headless:
            cmd += ['--mode=fast','--minimize','--no-rendering']
        else:
            cmd += ['--mode=realtime']
        procs=[]
        try:
            procs.append(start([sys.executable, str(ROOT/'sim/motion.py')],env,tmp,dest/'motion.log'))
            procs.append(start(cmd+[str(path)],env,tmp,dest/'webots.log'))
            deadline = time.monotonic()+180
            beat=dest/'heartbeat'
            last=None
            while procs[1].poll() is None:
                if (dest/'failed').exists():
                    raise RuntimeError((dest/'failed').read_text())
                stamp=beat.stat().st_mtime_ns if beat.exists() else None
                if stamp!=last:
                    last,deadline=stamp,time.monotonic()+180
                if procs[0].poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError(f'Motion stopped or no progress for 180 seconds. See {dest}/motion.log and webots.log')
                time.sleep(.4)
            if procs[1].returncode or not (dest/'outcome.json').is_file():
                raise RuntimeError(f'Webots stopped early. See {dest}/webots.log and motion.log')
            print((dest/'outcome.json').read_text())
        finally:
            for p in reversed(procs):
                cleanup(p)


if __name__ == '__main__':
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(143))
    main()
