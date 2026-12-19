"""Estimate a ball from raw BGRA, head joints and IMU. No world pose required."""
import math
from statistics import median

RAYS=tuple((math.cos(a*math.pi/20),math.sin(a*math.pi/20)) for a in range(40))

def circle(f,u,v,rad):
    # Reject white lines that cross the ball. Fit the median angular radius
    # of the rays that reach green turf as they exit the silhouette.
    b,w,h=f.image,f.width,f.height
    for step in (1.,.6):
        samples=[]
        for dx,dy in RAYS:
            r=.45*rad
            while r<2.85*rad:
                x,y=round(u+r*dx),round(v+r*dy)
                if not (0<=x<w and 0<=y<h): break
                k=4*(x+w*y)
                if b[k+1] > max(b[k],b[k+2])*1.2:
                    samples.append((dx,dy,r-step/2))
                    break
                r+=step
        if len(samples)<19:return
        rad=median(r for _,_,r in samples)
        valid=[(dx,dy,r) for dx,dy,r in samples if abs(r-rad)<=.3*rad]
        if len(valid)<18:return
        u+=2*sum(dx*(r-rad) for dx,dy,r in valid)/len(valid)
        v+=2*sum(dy*(r-rad) for dx,dy,r in valid)/len(valid)
    x,y,z=u-w/2,v-h/2,f.focal
    a=median(r*math.sqrt(z*z+(dx*y-dy*x)**2) / math.sqrt((x+r*dx)**2+(y+r*dy)**2+z*z)
             for dx,dy,r in valid)
    return u,v,.07*z/a

def project(frame):
    roll, pitch, _ = frame.imu
    yaw, head = frame.joints[:2]
    cr,sr=math.cos(roll),math.sin(roll)
    cp,sp=math.cos(pitch),math.sin(pitch)
    cy,sy=math.cos(yaw),math.sin(yaw)
    ch,sh=math.cos(head),math.sin(head)
    def level(x,y,z):
        y,z=cr*y-sr*z,sr*y+cr*z
        return cp*x+sp*z,y,cp*z-sp*x
    def neck(x,y,z):
        return cy*x-sy*y,cy*y+sy*x,z
    x,y,z=neck(.003+.02*ch-.03984*sh,-.0015,.0172+.02*sh+.03984*ch)
    cx,cy0,cz=level(x+.0878,y-.0012,z+.085854)
    h=.413+cz-.080
    def calc(u,v,depth=None):
        up=(frame.height/2-v)/frame.focal
        left=(frame.width/2-u)/frame.focal
        dx,dy,dz=level(*neck(ch-up*sh,left,sh+up*ch))
        if dz>-.055 or h<.25:
            return 0,0,0
        d=depth or -h/dz
        return cx+d*dx,cy0+d*dy,.07*frame.focal/d
    return calc

def candidate(f,offset):
    w,h=f.width,f.height
    b=f.image
    calc=project(f)
    stride=4*w
    spots=[]
    for y in range(6+offset,h-6,3):
        for x in range(6+offset,w-6,3):
            k=4*(x+w*y)
            g=b[k+1]
            if 23<=g<=55 and 0<=b[k]-g<=12 and 0<=g-b[k+2]<=15:
                # Dark panels have solid interiors. Speckled paint on the grass does not.
                adjacent=0
                for q in (k-4,k+4,k-stride,k+stride):
                    dark=b[q+1]
                    adjacent+=int(22<=dark<=65 and 0<=b[q]-dark<=15 and 0<=dark-b[q+2]<=19)
                if adjacent<3:continue
                for j in (k+20,k-20,k+5*stride,k-5*stride):
                    m=b[j+1]
                    if 110<=m<=193 and 5<=b[j]-m<=22 and 6<=m-b[j+2]<=26:
                        radius=calc(x,y)[2]
                        if 4<radius<65:
                            spots.append((x,y,radius))
                        break
    scores=[]
    while spots:
        x,y,radius=spots.pop()
        local=[(x,y)]
        remain=[]
        for u,v,r in spots:
            if (u-x)**2+(v-y)**2<(2.2*radius)**2:
                local.append((u,v))
            else:
                remain.append((u,v,r))
        spots=remain
        if len(local)<4:continue
        xs,ys=zip(*local)
        u,v=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
        rx,ry,rad=calc(u,v)
        if rad<4 or rad>65:continue
        if min(max(xs)-min(xs),max(ys)-min(ys))<.45*rad:continue
        green=gray=dark=0
        for i in range(32):
            dx=math.cos(i*math.pi/16)*rad
            dy=math.sin(i*math.pi/16)*rad
            for k in (.42,.76,1.43):
                a,c=round(u+dx*k),round(v+dy*k)
                if not(0<=a<w and 0<=c<h):continue
                j=4*(a+c*w)
                bb,g,rr=b[j:j+3]
                if k>1:
                    green+=int(g>max(bb,rr)*1.2)
                else:
                    dark+=int(20<=g<=83 and 0<=bb-g<=17 and 0<=g-rr<=19)
                    gray+=int(107<=g<=203 and 3<=bb-g<=25 and 4<=g-rr<=30)
        if green>=12 and gray>=19 and dark>=4:
            scores.append((green+gray+dark,u,v,rad))
    for score,u,v,rad in sorted(scores,reverse=True):
        match=circle(f,u,v,rad)
        if match and .63<match[2]*rad/(.07*f.focal)<1.55:
            return calc(*match)[:2]
    return None


def detect(f):
    # A second grid handles white markings crossing a dark panel.
    return candidate(f,0) or candidate(f,1)
