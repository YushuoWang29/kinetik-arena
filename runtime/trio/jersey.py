"""Original white varsity back numbers. Mesh-only markings with no dynamics."""
import random
import re

def roster(players,seed):
    return dict(zip(players,random.Random(seed).sample(range(1,10),len(players))))

def number(n,color):
    # The native torso back has X=0. Viewed from behind, screen right is -Y.
    stripes={1:"bc",2:"abged",3:"abgcd",4:"fgbc",5:"afgcd",
             6:"afegcd",7:"abc",8:"abcdefg",9:"afbgcd"}
    lines=dict(a=(0,0,6,1.55),g=(0,4.2,6,5.75),d=(0,8.45,6,10),
               f=(0,.45,1.72,4.92),b=(4.28,.45,6,4.92),
               c=(4.28,5,6,9.55),e=(0,5,1.72,9.55))
    rects=[lines[k] for k in stripes[n]]
    if n==1:
        rects=[(1.05,0,3.83,1.6),(2.06,0,3.83,10),(.6,8.42,5.45,10)]
    pts=[]
    idx=[]
    for x1,y1,x2,y2 in rects:
        j=len(pts)
        for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]:
            pts.append(f"-0.002 {(.03-x*.0104):.6f} {(.052-y*.0102):.6f}")
        idx.append(f"{j} {j+3} {j+2} {j+1} -1")
    tint="0.71 0.008 0.006" if color=='r' else "0.01 0.064 0.76"
    return f"""bodySlot [
      Pose {{ translation -0.00095 -0.0012 0.001 children [
        Shape {{ appearance PBRAppearance {{ baseColor {tint} emissiveColor {tint} metalness 0 roughness 1 }}
          geometry Box {{ size 0.001 0.105 0.121 }} }}
      ] }}
      Shape {{
        appearance PBRAppearance {{ baseColor 1 1 1 emissiveColor 1 1 1 metalness 0 roughness 1 }}
        geometry IndexedFaceSet {{
          coord Coordinate {{ point [ {', '.join(pts)} ] }}
          coordIndex [ {', '.join(idx)} ]
        }}
      }}
    ]"""

def configure(protos,speed,torque):
    # Both upstream robots declare bodySlot but do not yet instantiate it.
    for color in ['Red','Blue']:
        path=protos/f'Kinetik{color}.proto'
        s=path.read_text()
        token='selfCollision IS selfCollision'
        assert s.count(token)==1 and 'IS bodySlot' not in s
        j=s.index('[',s.index('children',s.index(token)))+1
        s=s[:j]+'\n      Group { children IS bodySlot }\n'+s[j:]
        for prop,factor in [('velocity',speed),('torque',torque)]:
            s,n=re.subn(r'(const mx64_max_'+prop+r'\s*=\s*)([0-9.]+);',
                        lambda m:m[1]+str(float(m[2])*factor)+';',s)
            assert n==1
        path.write_text(s)
