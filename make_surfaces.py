"""Offline material baker. The distributed game reads finished maps directly."""
from pathlib import Path
import random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(217)
r=random.Random(217)
root=Path(__file__).parent/'assets'/'surfaces'
root.mkdir(exist_ok=True)
n=1024
y,x=np.mgrid[0:n,0:n]/n
def field(a,b):
    v=rng.standard_normal((b,a)).astype('f')
    return np.asarray(Image.fromarray(v).resize((n,n), Image.Resampling.BICUBIC))
def save(name,base,val,marks=None):
    raw=np.clip(np.array(base)*val[:,:,None],0,255).astype('uint8')
    im=Image.fromarray(raw)
    if marks: marks(ImageDraw.Draw(im,'RGBA'))
    for size in [256,512,1024]:
        im.resize((size,size),Image.Resampling.LANCZOS).save(root/f'{name}_{size}.jpg',quality=94,subsampling=0)
grain=field(1024,1024)
bend=field(4,10)*.006+field(9,32)*.0015
wave=y+bend+.011*np.sin(9*x)
wood=.9+.083*field(9,190)+.06*field(14,500)+.064*np.sin(wave*305)+.029*np.sin(wave*1300)+grain*.045
for i in range(11):
    z=np.hypot((x-r.random())*.4,y-r.random())
    wood+=np.exp(-z*65)*(.24*np.sin(z*540)-.35)
save('oak',(211,152,101),wood)
planks=wood.copy()
for row in range(8):
    j=row*128
    planks[j:j+128]*=r.uniform(.78,1.11)
    planks[j:j+3]*=.26;planks[j+3:j+5]*=1.32
    k=r.randrange(70,951)
    planks[j:j+128,k:k+3]*=.28
save('boards',(208,166,126),planks)
def chipped(d):
    for i in range(72):
        a,b=r.randrange(n),r.randrange(n)
        for j in range(r.randrange(2,8)):
            c,e=a+r.randrange(-4,7),b+r.randrange(1,8)
            d.line((a,b,c,e),(66,42,22,68),r.choice([1,2]))
            a,b=c,e
save('wall',(210,208,188),.96+.026*field(6,6)+.026*field(50,50)+.042*grain-.11*(x*24%1<.06)-.085*abs(field(66,4))*(y>.9),chipped)
save('cloth',(181,206,214),.86+.14*np.sin(x*1330)*np.sin(y*1330)+.09*np.sin(x*590)+.08*grain+.055*field(8,9))
save('steel',(188,204,207),.87+.15*np.cos(x*8)+.14*x+.048*field(7,980)+.022*grain-.05*abs(field(16,8)))
save('tile',(160,205,207),.92+.06*field(8,8)+.025*grain-.5*((x*6%1<.025)|(y*6%1<.025))+.18*((x*6%1<.05)|(y*6%1<.05)))
def veins(d):
    def split(a,b,t,l,k):
        for i in range(l):
            t+=r.uniform(-.55,.55)
            c,e=a+math.cos(t)*12,b+math.sin(t)*12
            d.line((a,b,c,e),(14,47,68,92),k+2)
            d.line((a+2,b,c+2,e),(227,254,255,163),k)
            a,b=c,e
            if k>1 and r.random()<.065:split(a,b,t+1,r.randrange(3,12),k-1)
    for _ in range(21):split(r.randrange(n),r.randrange(n),r.random()*6,26,r.choice([1,2,3]))
save('ice',(148,198,222),.88+.075*field(7,9)+.07*field(14,24)+.07*grain+.034*field(50,190),veins)
save('char',(90,67,54),.67+.2*field(22,22)+.14*field(60,45)+.18*grain-.26*abs(np.sin(wave*183)),chipped)
save('noise',(145,145,145),.94+.32*field(7,7)+.19*field(22,22)+.12*field(50,50)+.05*grain)
# Baked soft occlusion footprints in apartment coordinates, including the table legs.
shadow=Image.new('L',(1024,768),255)
d=ImageDraw.Draw(shadow)
def shade(a,b,c,h):
    u=(a+11)*1024/22;v=(8-b)*48
    d.rounded_rectangle((u-c*25,v-h*26,u+c*25,v+h*26),8,37)
for p in [(-9.62,4,2.42,1.65),(-10,6,.84,.77),(-7.5,6,.8,.82),(-10.45,2.1,1,1.8),(-.87,7.23,1.88,.99),(-.9,.66,1.88,.99),(1.4,6.9,2.4,1.21),(8,.86,1.35,1.23),(8.35,4,1,5),(9.97,-4.05,1.4,2.7),(-.23,-2.76,1.13,.94),(-.37,-5.12,.83,.74),(7.55,-5.45,.74,.78),(6.53,-6.62,.72,2),(4.1,7.49,2.6,.89),(-7,1.43,2.7,.83),(1,.62,2.2,.96),(8.25,-2.63,1.1,.85)]:shade(*p)
for a,b in [(3.4,4.6),(6.3,4.5),(3.4,5.45),(6.3,5.35)]:
    for sign in [-1,1]:
        for side in [-1,1]:shade(a+sign*(.53 if b<5 else .17),b+side*.27,.25,.25)
Image.blend(shadow.filter(ImageFilter.GaussianBlur(12)),shadow.filter(ImageFilter.GaussianBlur(3)),.44).save(root/'shadow.png')
# CRT phosphor scan and the city seen between the curtains.
im=Image.new('RGB',(512,320),'#142532');d=ImageDraw.Draw(im)
for i in range(512):
    a=10+int((1+math.sin(i*.041))**4*r.random()*4.2)
    d.line((i,160-a,i,160+a),(149,244,219))
for j in range(0,320,4):d.line((0,j,512,j),(36,60,66))
d.text((30,26),'02 : 17',fill='#bdf7e7',font_size=36)
im.save(root/'signal.png')
im=Image.new('RGB',(768,512),'#263b59');d=ImageDraw.Draw(im)
for j in range(2):
    for i in range(8):
        a=i*105-j*40;b=r.randrange(58,192)+135*j
        d.rectangle((a,b,a+97,512),fill=('#324b61','#142339')[j])
        for m in range(4):
            for k in range(13):
                c=a+10+m*22;e=b+12+k*32
                d.rectangle((c,e,c+11,e+15),fill=r.choice(['#152031','#273a51','#e7ae70','#263a4c','#82a2bc']))
for i in range(2100):
    a=r.randrange(768);b=r.randrange(512)
    ImageDraw.Draw(im,'RGBA').line((a,b,a-1,b+r.randrange(3,26)),(160,202,255,50))
im.save(root/'rain.jpg',quality=94)
# Rebuild the matched relief layers last so no legacy colours remain.
from relief_maps import generate
generate()

