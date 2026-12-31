"""Print stock, thumb-sized ice key and cut-glass HUD materials."""
from PIL import Image,ImageDraw,ImageFilter
from random import Random
from math import cos,sin,pi
from pathlib import Path
out=Path(__file__).parent/'assets'
r=Random(217)
paper=Image.new('RGB',(896,640))
pixels=paper.load()
for y in range(640):
    for x in range(896):
        s=round(r.gauss(0,4)-17*((x/448-1)**2+(y/320-1)**2)-9*abs(sin(x*.019+y*.006)))
        pixels[x,y]=tuple(n+s for n in (247,231,196))
d=ImageDraw.Draw(paper,'RGBA')
for j in range(4000):
    x,y=r.randrange(896),r.randrange(640)
    d.line((x,y,x+r.randrange(-8,8),y+1),(97,65,29,r.randrange(3,33)))
for i in range(11000):
    a=r.random()*pi*2
    rad=r.gauss(113,3.4)
    x=794+rad*cos(a)
    y=122+rad*sin(a)
    d.ellipse((x,y,x+3,y+2),(140,65,12,int(13+11*sin(4*a))))
for i in range(37):
    x,y=r.gauss(707,55),r.gauss(223,39)
    a=r.uniform(1,5)
    d.ellipse((x,y,x+a,y+a),(143,76,26,47))
for y in [318,320]:d.line((0,y,896,y-4),(103,80,46,28) if y==318 else (255,255,255,96),2)
d.line((52,75,842,75),(137,84,34,104),2)
d.line((52,550,842,550),(137,84,34,104),2)
paper.save(out/'paper.jpg',quality=94)
for i in range(9):
    x=90
    for j in range(r.randint(3,6)):
        y=130+i*42
        pts=[]
        for k in range(r.randint(10,23)):
            pts.append((x,y+r.randrange(-17,8)))
            x+=6
        d.line(pts,(60,37,26,195),3)
        x+=21
paper.save(out/'manuscript.jpg',quality=93)
ice=Image.new('RGBA',(256,256))
d=ImageDraw.Draw(ice)
v=[(5,87),(56,20),(174,5),(246,60),(251,158),(194,229),(86,249),(22,207)]
for j,p in enumerate(v):
    q=v[(j+1)%len(v)]
    k=r.randint(23,76)
    d.polygon([p,q,(132,141)],fill=(k,102+k,147+k,246))
    d.polygon([p,q,((p[0]+q[0]+65)/2.5,(p[1]+q[1]+73)/2.5)],fill=(133+k,158+k,247,252))
d.line(v+[v[0]],(222,254,255,255),6)
d.polygon([(46,78),(71,44),(142,35)],fill=(236,255,255))
ice.save(out/'floe.png')
panel=Image.new('RGBA',(1024,224))
d=ImageDraw.Draw(panel)
d.polygon([(0,0),(1023,0),(1023,183),(988,223),(0,223)],(6,24,35,212))
d.line([(1,0),(1022,0),(1022,183),(988,222),(1,222)],(136,221,231,123),3)
d.rectangle((0,0,10,223),(123,230,229,247))
for i in range(5):d.line((902+19*i,22,912+19*i,12),(171,234,238,156),4)
panel.save(out/'glacier.png')
