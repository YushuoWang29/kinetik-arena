"""Pinned external Webots resources, used only by Webots."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
cache = root.parent/'.deps'
cache.mkdir(exist_ok=True)


def fetch(target,sha,*urls):
    def valid(p):
        return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==sha
    if valid(target):
        return
    target.parent.mkdir(exist_ok=True,parents=True)
    temp = target.with_suffix('.partial')
    for url in urls:
        print('Fetching',url,flush=True)
        accept = 'application/vnd.github.raw+json' if '/contents/' in url else 'application/octet-stream'
        if not subprocess.call(['curl','-fsSL','--proto','=https','--proto-redir','=https','--retry','3',
                '--connect-timeout','20','--max-time','1200','-H','Accept: '+accept,
                '-o',str(temp),url]) and valid(temp):
            temp.replace(target)
            return
    sys.exit(f'Could not fetch or verify {target}. Expected SHA-256 {sha}')


webots = Path(os.getenv('WEBOTS_HOME',cache/'webots'))
if not (webots/'webots').is_file():
    if 'WEBOTS_HOME' in os.environ:
        sys.exit('Unset WEBOTS_HOME or set it to an existing Webots R2025a folder.')
    archive = cache/'webots-R2025a-x86-64.tar.bz2'
    fetch(archive,'c5127fb4206c57a5ae5523f1b7f3da8b670bc8926d9ae08595e139f226f38c38',
          'https://github.com/cyberbotics/webots/releases/download/R2025a/webots-R2025a-x86-64.tar.bz2',
          'https://api.github.com/repos/cyberbotics/webots/releases/assets/226163989')
    subprocess.run(['tar','--no-same-owner','-xjf',str(archive),'-C',str(cache)],check=True)
if 'R2025a' not in (webots/'resources/version.txt').read_text():
    sys.exit('This runtime requires Webots R2025a.')
for rel,entry in json.loads((root/'assets.json').read_text()).items():
    fetch(root/'model/vendor'/rel,entry['sha256'],entry['source'],
          'https://api.github.com/repos/cyberbotics/webots/contents/'+rel+'?ref=R2025a')
