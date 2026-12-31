from pathlib import Path
import numpy as np
from PIL import Image
N=512
y,x=np.mgrid[:N,:N]
rng=np.random.default_rng(217)
def field(s):
 f=np.fft.fftfreq(N)*N
 k=np.hypot(f[:,None],f[None,:])
 n=np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*(k+3)**(-s)).real
 return n/n.std()
a,b=field(1.52),field(1.33)
h=field(1.54)+.24*field(1.13)
def slope(axis):return np.roll(h,1,axis)-np.roll(h,-1,axis)
rgb=np.uint8(np.clip(128+np.stack([slope(0)*125,slope(1)*125,(a*.82+b*.25)*51],axis=2),0,255))
Image.fromarray(rgb).save('assets/polar.png')
