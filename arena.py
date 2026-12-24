#!/usr/bin/env python3
"""Run a trusted local team or the official baselines. Use Python 3.10 on Ubuntu."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from team_bridge import LEVELS, TeamProcess

ROOT = Path(__file__).resolve().parent


def build(team, out):
    if team in LEVELS:
        return None
    if team in ('python', 'cpp'):
        team = ROOT/'starters'/team
    path = Path(team).resolve()
    if path.is_dir():
        files = [p for p in (path/'team.py', path/'team.cpp') if p.is_file()]
        if len(files)!=1:
            raise ValueError(f'{path}: supply one team.py or team.cpp, or pass its path')
        path = files[0]
    if not path.is_file():
        raise ValueError(f'No such team: {path}. Use an included team or a path to your copy.')
    if path.suffix=='.py':
        compile(path.read_bytes(), str(path), 'exec')
        return path
    if path.suffix!='.cpp':
        raise ValueError('Expected .py or .cpp')
    if not shutil.which('g++'):
        raise ValueError('g++ missing. Run sudo apt install g++')
    subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(path),'-o',str(out)],check=True)
    return out


def team_dir(name):
    path = ROOT/'starters'/name if name in ('python', 'cpp') else Path(name).resolve()
    return path if path.is_dir() else path.parent


def check(name, target, log):
    if target is None:
        print('Built-in baseline:', name)
        return
    worker=TeamProcess('r',target,log,team_dir(name))
    try:
        from math import pi
        poses = {'ra':(-.93,.29,-.31,1), 'rw':(-.19,-.71,.05,1),'rd':(-2.41,0,0,1),
                 'ba':(.93,-.29,pi-.31,1),'bw':(.19,.71, .05-pi,1),'bd':(2.41,0,pi,1)}
        for i, x in enumerate((0.,-.75,-1.,-2.2,0.)):
            result = worker.play(poses,[x,.08,0.],240+i*40,int(i==4),int(i==4),0)
            if i==0:
                print(name, 'first decision:', result)
    finally:
        worker.close()
        if log.stat().st_size:
            print(log.read_text(errors='replace')[-4000:],file=sys.stderr)
    print('PASS',name,'· 5 test frames (no physics)')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='action',required=True)
    test=commands.add_parser('check',help='Build and run a 5-frame strategy test without ROS')
    test.add_argument('teams',nargs='+')
    play=commands.add_parser('play',help='Run a local 3v3 practice match')
    play.add_argument('red',help='python, cpp, low, medium, high, or a path')
    play.add_argument('blue',nargs='?',default='low')
    play.add_argument('--seconds',type=int,default=300,choices=range(1,301),metavar='1..300')
    play.add_argument('--seed',type=int,default=0)
    play.add_argument('--headless',action='store_true')
    play.add_argument('--out',type=Path)
    args=parser.parse_args()
    if sys.platform!='linux':
        parser.error('Use Ubuntu Linux 22.04 x86_64')
    with tempfile.TemporaryDirectory(prefix='kinetik-') as temp:
        tmp=Path(temp)
        if args.action=='check':
            for name in args.teams:
                check(name,build(name,tmp/'team'),tmp/'check.log')
            return 0
        dest=(args.out or ROOT/'runs'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')).resolve()
        if dest.exists():
            parser.error(f'Choose a new --out directory: {dest}')
        env=os.environ.copy()
        cmd=['bash',str(ROOT/'run.sh'),str(dest),'--seconds',str(args.seconds),'--seed',str(args.seed)]
        if args.headless:
            cmd.append('--headless')
        for color in ['red','blue']:
            team=getattr(args,color)
            target=build(team,tmp/color)
            key='KINETIK_'+color.upper()
            env.pop(key,None)
            env.pop(key+'_META',None)
            env.pop(key+'_DIR',None)
            if target:
                check(team,target,tmp/(color+'.log'))
                env[key]=str(target)
                folder=team_dir(team)
                src=target if target.suffix=='.py' else (Path(team).resolve() if Path(team).is_file() else folder/'team.cpp')
                env[key+'_DIR']=str(folder)
                env[key+'_META']=json.dumps({
                    'name':team if team in ('python','cpp') else folder.name,
                    'language':'python' if src.suffix=='.py' else 'cpp',
                    'entry':src.name,'entry_sha256':hashlib.sha256(src.read_bytes()).hexdigest()
                })
            cmd+=['--'+color,'custom' if target else team]
        print(f'Red: {args.red}  Blue: {args.blue}\nMatch folder: {dest}',flush=True)
        result=subprocess.run(cmd,cwd=ROOT,env=env)
        if result.returncode:
            for p in ('failed','red.log','blue.log','webots.log','motion.log'):
                log=dest/p
                if log.is_file() and log.stat().st_size:
                    print(p, log.read_text(errors='replace')[-1400:],file=sys.stderr)
            return result.returncode
        if not (dest/'outcome.json').is_file():
            raise RuntimeError(f'Missing result. See {dest}/webots.log')
        return 0


if __name__=='__main__':
    try:
        sys.exit(main())
    except (ValueError,SyntaxError,RuntimeError,subprocess.CalledProcessError,OSError) as error:
        sys.exit(str(error))
