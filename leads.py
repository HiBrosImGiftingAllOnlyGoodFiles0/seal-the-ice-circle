"""Cross sections of the pack ice, shared by rendering and footing."""
from math import sin,cos,floor,radians
from ursina import Vec3,held_keys

# South edge, north edge, left/right limits. None means open water.
sections=((-12,0,-9,9),(1,7,-9,9),(7,10,1.04,9),(10,18,-9,9),
          (19,21,-1.48,1.48),(22,24,-9,9),(24,27,-9,-.84),(27,30,-9,9))
# A chipped outline in local space, counter-clockwise in x,z.
rim=[(-.95,-.64),(-.51,-.89),(-.36,-.78),(-.21,-.98),(.36,-1),(.64,-.81),(.93,-.84),(1,-.41),(.84,-.29),(.99,.17),(.74,.78),(.38,.69),(.25,.93),(-.26,1),(-.61,.79),(-.78,.87),(-.99,.3),(-.79,.13),(-1,-.09)]
raft=[(x*1.48,20+z) for x,z in rim]
def raft_edge(x,z):
    inside=False
    best=1e6
    for i,(X,Z) in enumerate(raft):
        u,v=raft[i-1]
        dx,dz=X-u,Z-v
        if (Z>z)!=(v>z) and x<u+dx*(z-v)/dz:inside=not inside
        t=max(0,min(1,((x-u)*dx+(z-v)*dz)/(dx*dx+dz*dz)))
        d=((x-u-t*dx)**2+(z-v-t*dz)**2)**.5
        if d<best:
            best=d
            size=(dx*dx+dz*dz)**.5
            nx,nz=dz/size,-dx/size
    return (best if inside else -best,nx,nz)

def half(z,side):
    return 3.55+.59*sin(z*.81+side)+.38*cos(z*1.91+side)+2.4*max(0,min(1,(z-23)/5))
def bounds(z,left,right):
    return max(left,-half(z,-1)),min(right,half(z,1))
def fracture(x):
    i=floor(x*4)
    f=x*4-i
    def shift(k):return .155*sin(k*.92)+.084*sin(k*2.15)
    return (1-f)*shift(i)+f*shift(i+1)
def footing(x,z):
    raw=z
    z-=fracture(x)
    i=floor(z);f=z-i
    best=(-100,0,1)
    for a,b,l,r in sections:
        if a==19:
            if 17<z<23:best=max(best,raft_edge(x,raw))
            continue
        lo,hi=bounds(i,l,r)
        ll,hh=bounds(i+1,l,r)
        part=min((x-lo-(ll-lo)*f,-1,0),(hi+(hh-hi)*f-x,1,0),(z-a,0,-1),(b-z,0,1))
        if part[0]>best[0]:best=part
    # Shared edges inside adjacent slices are not cracks.
    for left,right in zip(sections,sections[1:]):
        if left[1]==right[0] and abs(z-left[1])<1.2:
            lo=max(left[2],right[2]);hi=min(left[3],right[3])
            if lo<x<hi:
                best=max(best,min((x-lo,-1,0),(hi-x,1,0),(half(z,1)-x,1,0),(x+half(z,-1),-1,0),(z-left[0],0,-1),(right[1]-z,0,1)))
    return best

def mesh(quad,flush):
    floe=None
    def surface(x,z):
        y=.038*sin(x*4.8+z*2.9)+.046*sin(x*2.52-z*.94)+.015*cos(14*x-9*z)
        return (x,y,z+fracture(x))
    def cuts(a,b):
        return [a]+[i*.25 for i in range(floor(4*a)+1,floor(4*b)+1) if i*.25<b]+[b]
    for k,(south,north,left,right) in enumerate(sections):
        if south==19:
            # Ridge lines meet a gently crowned landing area.
            def point(i,layer):
                x,z=raft[i]
                k=[1.07,.91+.105*sin(i*4),1,.69,.34][layer]
                y=[-1.05,-.24+.08*cos(i*5),.035+.108*sin(i*2.5),.085+.054*cos(i*3),.071][layer]
                return (x*k,y,20+(z-20)*k)
            for i in range(len(raft)):
                for j in range(4):
                    quad(point(i-1,j),point(i,j),point(i,j+1),point(i-1,j+1))
                quad(point(i-1,4),point(i,4),(0,.11,20),(0,.11,20))
            floe=flush()
            continue
        for z in range(south,north):
            lo,hi=bounds(z,left,right);L,H=bounds(z+1,left,right)
            a,b,c,d=(lo,0,z),(hi,0,z),(H,0,z+1),(L,0,z+1)
            xs=cuts(min(lo,L),max(hi,H))
            for x,X in zip(xs,xs[1:]):
                front=lambda v:surface(max(lo,min(hi,v)),z)
                back=lambda v:surface(max(L,min(H,v)),z+1)
                quad(front(x),front(X),back(X),back(x))
            walls=[(a,d),(b,c)]
            for row,other in ((z,k-1),(z+1,k+1)):
                if row not in (south,north):continue
                u,v=bounds(row,left,right)
                if 0<=other<len(sections) and row in sections[other][:2]:
                    p,q=bounds(row,*sections[other][2:])
                    pieces=[(u,p),(q,v)]
                else:pieces=[(u,v)]
                for m,n in pieces:
                    if n>m:
                        xs=cuts(m,n)
                        for x,X in zip(xs,xs[1:]):walls.append(((x,0,row),(X,0,row)))
            for m,n in walls:
                # Broken blue shelves below the snow lip.
                count=2
                m=surface(m[0],m[2]);n=surface(n[0],n[2])
                prev=None
                for j in range(count+1):
                    t=j/count
                    x=m[0]+(n[0]-m[0])*t;w=m[2]+(n[2]-m[2])*t
                    q=x*17+w*34.24
                    off=.11*sin(q) if j and j<count else 0
                    cur=[(x,m[1]+(n[1]-m[1])*t,w),(x+off,-.17-.05*cos(q),w-off),(x-off,-.35+.103*sin(q),w+off),(x,-1,w)]
                    if prev:
                        for a in range(3):quad(prev[a],cur[a],cur[a+1],prev[a+1])
                    prev=cur
        if k==3:flush()

    flush()
    return floe

def tide(x,z,t):
    return -.52+.084*sin(x*.91+z*.48+t*1.91)+.047*sin(z*1.22-t*1.6)

def swim(s,x,z,t,angle=None):
    # The belly sits below the surface, the head rides the swell.
    s.x=x;s.z=z
    s.y=tide(x,z,t)-(.21 if s.variant=='original' else .14)+.017*sin(3*t+x)
    s.rotation_x=4*sin(t*2.5+x)
    if angle is not None:s.rotation_y=angle+(180 if s.variant=='generated' else -115)
    for fin,side in getattr(s,'fins',[]):fin.rotation_y=side*(70+24*sin(t*5+x))

class Leap:
    def __init__(self,g):
        self.g=g
        self.age=None
        self.height=0
    def begin(self):
        p=self.g['player']
        if self.age is not None or footing(p.x,p.z)[0]<=0:return
        self.age=0
        a=radians(p.rotation_y)
        forward=held_keys['w']-held_keys['s']
        side=held_keys['d']-held_keys['a']
        if not (forward or side):forward=1
        self.direction=Vec3(forward*sin(a)+side*cos(a),0,forward*cos(a)-side*sin(a)).normalized()
        self.origin=Vec3(p.position)
        self.g['sound']('rustle')
    def update(self,dt,o):
        p=self.g['player']
        if self.age is not None:
            self.age+=dt
            u=min(1,self.age/.74)
            pos=self.origin+self.direction*(u*2.16)
            p.x=pos.x;p.z=pos.z
            self.height=2.16*u*(1-u)
            if u>=1:
                self.age=None
                if footing(p.x,p.z)[0]>0:self.g['sound']('latch')
        else:self.height=o.raft.y+.08 if 19<=p.z<=21 and abs(p.x)<1.48 else 0
        p.camera_pivot.y=1.78+self.height
        return self.age is not None

def guide(x,z,ru):
    def tr(a,b):return a if ru else b
    if -3.4<z<0:return tr('У кромки нажми ПРОБЕЛ для прыжка','Press SPACE at the edge to jump')
    if 4<z<10:return tr('Обойди разлом справа','Pass the split on the right')
    if 15<z<18:return tr('ПРОБЕЛ у края — прыгни на льдину по центру','SPACE at the edge — jump onto the middle floe')
    if 19<=z<=21:return tr('Ещё прыжок с дальнего края • ПРОБЕЛ','Jump again at the far edge • SPACE')
    if 22<=z<27:return tr('Дальше держись слева','Keep left at the next break')
    return ''
