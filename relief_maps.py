"""Bake a matched set of surface colour, roughness and tangent-space normals.

One unit of height is the width of a texel in the master image. Filter
heights before taking derivatives so the joints survive every texture size.
Only needed to regenerate the bundled assets.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / 'assets' / 'surfaces'
N = 1024
TAU = 2*np.pi


def resample(field, size):
    image = Image.fromarray(field.astype('float32'))
    return np.asarray(image.resize((size, size), Image.Resampling.LANCZOS))


def bake(name, colour, value, height, roughness):
    rgb = np.clip(value[...,None]*colour,0,255).astype('uint8')
    for size in (256,512,1024):
        def write(data, suffix):
            Image.fromarray(data).save(OUT/f'{name}{suffix}_{size}.jpg', quality=98 if suffix=="_normal" else 95, subsampling=0)
        write(np.asarray(Image.fromarray(rgb).resize((size,size),Image.Resampling.LANCZOS)), '')
        write(np.uint8(255*np.clip(resample(roughness,size),.12,.98)), '_rough')
        h = resample(height,size)
        # A broad derivative preserves the bevels at seams. Retain the fine
        # gradient for pores but attenuate subpixel weave on the small maps.
        gain={'tile':1.28,'steel':1.72,'oak':1.22,'boards':1.13,
              'ice':1.32,'wall':1.16,'cloth':1.03,'char':1.08}[name]
        def slope(axis):
            fine=(np.roll(h,-1,axis)-np.roll(h,1,axis))*.5
            wide=(np.roll(h,-2,axis)-np.roll(h,2,axis))*.25
            return (fine*.83+wide*.23)*gain*(size/N)**.74
        # Positive texture V points up in Panda, opposite to image rows.
        normal = np.stack((-slope(1),slope(0),np.ones_like(h)),axis=2)
        normal /= np.linalg.norm(normal,axis=2,keepdims=True)
        write(np.uint8(np.rint(127.5+normal*127.5)), '_normal')


def generate():
    OUT.mkdir(exist_ok=True,parents=True)
    rng = np.random.default_rng(217)
    y,x = np.mgrid[:N,:N].astype('float32')/N
    def field(w,h):
        # Periodic smooth noise with continuous slope at the tile boundaries.
        grid = rng.standard_normal((h,w)).astype('float32')
        def sample(a,b):
            return grid[b%h,a%w]
        u,v = x*w,y*h
        a,b = u.astype(int),v.astype(int)
        u,v = u-a,v-b
        u,v = u*u*(3-2*u),v*v*(3-2*v)
        return ((sample(a,b)*(1-u)+sample(a+1,b)*u)*(1-v)+
                (sample(a,b+1)*(1-u)+sample(a+1,b+1)*u)*v).astype('float32')
    def groove(v,width):
        return np.exp(-((v-np.rint(v))/width)**2)
    def linework(count, length, step, spread):
        buf=Image.new('L',(N,N))
        pen=ImageDraw.Draw(buf)
        for i in range(count):
            a,b=rng.integers(0,N,2)
            angle=rng.uniform(0,TAU)
            points=[(a,b)]
            for k in range(rng.integers(3,length)):
                angle+=rng.uniform(-spread,spread)
                a,b=a+np.cos(angle)*step,b+np.sin(angle)*step
                points.append((a,b))
            for dx in (-N,0,N):
                for dy in (-N,0,N):
                    pen.line([(a+dx,b+dy) for a,b in points],int(150+105*(i%3)/2),1+i%3)
        return np.asarray(buf,dtype='float32')/255

    micro = field(402,402)
    patches = field(10,10)
    # Flat-sawn oak, pores, dark rings around knots, bevelled end grain.
    warp = .008*field(4,10)+.0018*field(9,32)
    knots=0
    for a,b in ((.19,.32),(.64,.79),(.88,.16),(.35,.57)):
        d=np.hypot((x-a)*.52,y-b)
        knots+=np.exp(-d*49)*(.41-.21*np.cos(518*d))
        warp+=.019*np.exp(-d*37)*np.sin((y-b)*63)
    fibres=np.sin(TAU*(y+warp)*54)+.46*np.sin(TAU*(y+warp)*118)
    lines=field(10,220)
    pore=field(41,420)
    wood=.93+.065*fibres+.064*lines+.049*pore+.047*patches-knots
    grain=.46*fibres+.45*lines+.17*pore-2*knots
    polish=.44-.055*lines+.04*pore+.035*patches
    bake('oak',(211,156,109),wood,grain,polish)
    row=np.int32(y*8)
    joint=np.maximum(groove(y*8,.026),groove(x-.375*row,.0032))
    nails=groove(x-.375*row+.014,.003)*groove(y*8-.16,.022)
    plank=rng.uniform(.84,1.06,8)[row]
    bake('boards',(209,168,132),wood*plank*(1-.62*joint-.6*nails),
         grain*.82-3.9*joint-2*nails,.39+.08*patches-.033*lines+.3*joint)
    # A repeating pressed-paper diamond with a small rosette at the intersections.
    u,v=x*9,y*6
    motif=(groove(u+v,.054)+groove(u-v,.054))*.5
    bead=np.exp(-((np.sin(np.pi*u)**2+np.sin(np.pi*v)**2)*8))
    seam=groove(x*3,.009)
    cracks=linework(45,9,4,.69)
    plaster=field(136,136)
    stamp=motif+.68*bead-.55*seam
    bake('wall',(218,212,192),.94+.036*patches+.026*plaster+.02*micro-.11*stamp-.21*cracks-.13*seam,
         2.65*stamp+.45*plaster+.18*micro-.77*cracks,.73-.17*stamp+.053*plaster)
    # Glazed ceramic and porous grout use the same grid, including on the walls.
    edge=np.maximum(groove(x*6,.038),groove(y*6,.038))
    grout=np.maximum(groove(x*6,.016),groove(y*6,.016))
    glaze=field(38,38)
    tiles=rng.uniform(.9,1.04,(6,6))[np.int32(6*y),np.int32(6*x)]
    bake('tile',(190,222,222),tiles*(.96-.49*grout-.12*edge+.026*glaze+.016*micro),
         .64*glaze-4.7*edge-1.12*grout+grout*.47*micro,.248+grout*.55+.032*patches)
    scratch=linework(40,7,6,.08)
    brushed=field(12,444)
    bake('steel',(198,212,219),.92+.06*brushed+.036*patches-.21*scratch,
         .235*brushed-.94*scratch+.28*glaze,.31+.06*brushed+.052*patches+.32*scratch)
    yarn=np.cos(TAU*x*96)*np.cos(TAU*y*96)
    thread=np.cos(TAU*(x+y)*33)
    bake('cloth',(202,219,230),.88+.13*yarn+.03*thread+.05*patches+.042*micro,
         .76*yarn+.61*thread+.29*micro,.82-.1*yarn+.033*patches)
    split=linework(34,36,12,.59)
    fault=resample(resample(split,181),N)
    frost=field(74,74)
    bake('ice',(150,201,224),.88+.079*patches+.055*frost+.037*micro+.62*fault-.37*split,
         2.25*field(17,17)+.64*frost-2.55*split-4.8*fault,.224+.061*patches+.34*fault+.13*split)
    coal=np.abs(field(24,40))
    cracks=np.exp(-coal*6)
    bake('char',(99,74,61),.61+.17*plaster+.16*micro-.35*cracks+.12*coal,
         1.93*coal+.82*plaster-2.3*cracks+.36*micro,.85+.082*plaster)


if __name__=='__main__':
    generate()
