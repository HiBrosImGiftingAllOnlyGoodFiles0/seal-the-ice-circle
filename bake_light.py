"""Offline scalar material maps and area shadows for the apartment."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from math import sin, cos, pi
root=Path(__file__).parent/'assets'/'surfaces'
# Roughness is now baked together with colour and normals in relief_maps.py.
def xy(x,z):return ((x+11)*48,(8-z)*48)
def hull(points):
    def half(ps):
        l=[]
        for p in ps:
            while len(l)>1:
                a,b=l[-2:]
                if (b[0]-a[0])*(p[1]-a[1])>(b[1]-a[1])*(p[0]-a[0]):break
                l.pop()
            l.append(p)
        return l[:-1]
    p=sorted(points)
    return half(p)+half(p[::-1])
def shade(d,box,light):
    x,z,w,h,y0,y1=box
    a,b,y=light
    pts=[]
    for u in (x-w/2,x+w/2):
        for v in (z-h/2,z+h/2):
            for height in (y0,y1):
                k=height/max(.2,y-height)
                pts.append(xy(u+(u-a)*k,v+(v-b)*k))
    d.polygon(hull(pts),255)
rooms=[((-11,1,-5,7),(-7.5,6,1.72),[(-9.62,4,2.32,1.52,0,.71),(-10,6,.66,.65,0,.67),(-10.4,2.1,.84,1.62,0,1.22),(-7.12,1.46,2.67,.66,0,.78)]),
       ((-2,0,9,8),(3.1,4.6,2.32),[(-.9,.66,1.81,.88,0,1.46),(-.87,7.23,1.73,.98,0,.87),(1.4,6.9,2.12,.92,0,.87),(.91,.55,2.54,.66,0,.81),(4.21,7.5,2.57,.66,0,.91),(8.14,.93,1.02,1.13,0,1.63),(8.35,3,.85,2.48,0,.97)]),
       ((7,-6,11,-2),(9.9,-2.49,2.3),[(9.97,-4.05,1.28,2.54,0,.61),(7.55,-5.45,.68,.66,0,.87),(8.25,-2.65,.64,.61,.76,1.05)]),
       ((3,-8,7,0),(5,-6.1,2.25),[(6.53,-6.62,.58,1.8,0,.74)]),
       ((-1,-6,3,-2),(1,-4,2.32),[(-.23,-2.76,.72,.62,0,.81),(-.37,-5.12,.76,.71,0,1.02)])]
for x,z,w,d,h in [(3.4,4.6,1.5,.85,.75),(3.4,5.45,.48,.48,.43),(6.3,4.5,1.25,.75,.75),(6.3,5.35,.48,.48,.43)]:
    rooms[1][2].append((x,z,w,d,h-.06,h))
    for i in (-1,1):
        for j in (-1,1):rooms[1][2].append((x+w*i*.4,z+d*j*.4,.072,.072,0,h))
acc=np.zeros((768,1056),np.float32)
for i in range(32):
    for (x0,z0,x1,z1),(lx,lz,ly),objects in rooms:
        img=Image.new('L',(1056,768))
        d=ImageDraw.Draw(img)
        rad=.45*((i+.5)/32)**.5
        for box in objects:shade(d,box,(lx+rad*sin(2.4*i),lz+rad*cos(2.4*i),ly))
        sl=np.s_[(8-z1)*48:(8-z0)*48,(x0+11)*48:(x1+11)*48]
        acc[sl]+=np.asarray(img)[sl]/32
Image.fromarray(np.clip(255-acc,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(2.4)).save(root/'penumbra.png')

