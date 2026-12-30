"""Build the palm surface, analytic micro-normal textures and code glyph atlas."""
from pathlib import Path
import struct
import numpy as np
from PIL import Image, ImageFont, ImageDraw

root=Path(__file__).parent/'assets'
def palm():
    # Smooth union of the carpal pad, thenar pad, wrist and tapered phalanges.
    step=.014
    origin=np.array([-.77,-1.75,-.56],np.float32)
    x,y,z=np.ogrid[-.77:1.05:step,-1.75:1.60:step,-.56:.42:step]
    x,y,z=(v.astype(np.float32) for v in (x,y,z))
    field=np.full((x.size,y.size,z.size),4.,np.float32)
    def blend(f,k):
        h=np.maximum(k-np.abs(f-field),0)
        field[:]=np.minimum(field,f)-h*h/(4*k)
    def pad(p,r,k=.065):
        q=[(v-a)/b for v,a,b in zip((x,y,z),p,r)]
        blend((np.sqrt(sum(c*c for c in q))-1)*min(r),k)
    def bone(a,b,r,s,k=.035):
        d=np.subtract(b,a).astype(np.float32)
        u,v,w=x-a[0],y-a[1],z-a[2]
        t=np.clip((u*d[0]+v*d[1]+w*d[2])/d.dot(d),0,1)
        blend(np.sqrt((u-t*d[0])**2+(v-t*d[1])**2+(w-t*d[2])**2)-r-(s-r)*t,k)
    # Wrist flares into the forearm. Index is on the thumb side.
    t=np.clip(-y-.42,0,1.3)
    blend(np.maximum(y+.32,(np.sqrt(((x-.038*t)/(.254+.104*t))**2+
        ((z-.065*t)/(.139+.075*t))**2)-1)*.17),.08)
    pad((0,-.05,.015),(.405,.553,.133))
    pad((-.225,-.144,-.037),(.165,.389,.113))
    pad((.192,-.162,-.073),(.189,.312,.133))
    pad((0,.279,.004),(.405,.191,.13))
    # thumb
    bone((.189,-.22,-.044),(.463,.015,-.142),.164,.114,.072)
    bone((.463,.015,-.142),(.656,.217,-.215),.111,.086)
    bone((.656,.217,-.215),(.74,.418,-.26),.084,.075)
    for bx,by,length,spread,r,bend in [
        (-.303,.306,.688,-.19,.083,.158),(-.106,.388,.831,-.089,.09,.108),
        (.096,.406,.937,.018,.097,.081),(.302,.38,.84,.137,.093,.116)]:
        p=(bx,by-.09,0.)
        for j,(f,a,b) in enumerate(((.09,1.19,1.07),(.46,1.,.95),(.76,.96,.78),(.96,.8,.75))):
            q=(bx+spread*f,by+length*f,-bend*f**2-.012)
            bone(p,q,r*a,r*b,.046 if j==0 else .019)
            p=q
        pad((p[0],p[1]-.05,p[2]-.019),(.736*r,.114,.66*r),.015)
    # Surface nets. One vertex per cell crossed by the zero isosurface.
    grad=np.stack(np.gradient(field),axis=-1)
    acc=np.zeros(field.shape+(3,),np.float32)
    count=np.zeros_like(field)
    cuts=[]
    for axis in range(3):
        v=np.eye(3,dtype=int)[axis]
        a,b=np.eye(3,dtype=int)[[(axis+1)%3,(axis+2)%3]]
        hit=np.argwhere((field<0)!=(np.roll(field,-1,axis)<0))
        hit=hit[((hit>0)&(hit<np.array(field.shape)-1)).all(axis=1)]
        d0=field[tuple(hit.T)]
        d1=field[tuple((hit+v).T)]
        mid=hit+(d0/(d0-d1))[:,None]*v
        corners=[hit,hit-a,hit-a-b,hit-b]
        for h in corners:
            acc[tuple(h.T)]+=mid
            count[tuple(h.T)]+=1
        cuts.append((corners,d0))
    idx=np.full(field.shape,-1,np.int32)
    cells=np.nonzero(count)
    idx[cells]=np.arange(len(cells[0]))
    pts=acc[cells]/count[cells][:,None]
    nor=grad[tuple(np.rint(pts).astype(int).T)]
    nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1.e-8)
    tris=[]
    for corners,d0 in cuts:
        faces=np.array([idx[tuple(c.T)] for c in corners]).T
        faces[d0>0]=faces[d0>0,::-1]
        tris.append(faces[:,(0,1,2,2,3,0)].reshape((-1,3)))
    tris=np.concatenate(tris)
    with open(root/'palm.bin','wb') as f:
        f.write(struct.pack('<II',len(pts),len(tris)))
        f.write((pts*step+origin).astype('<f4').tobytes())
        f.write(nor.astype('<f4').tobytes())
        f.write(tris.astype('<i4').tobytes())
    print(len(pts),'hand vertices',len(tris),'triangles')

def normals():
    from relief_maps import generate
    generate()

if __name__=='__main__':
    palm()
    normals()

