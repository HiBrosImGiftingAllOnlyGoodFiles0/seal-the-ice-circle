"""Offline foley: hydrophone return and three hollow knocks."""
import math,random,wave
from array import array
from pathlib import Path

def bake():
    rate=44100
    rng=random.Random(217)
    for i in range(5):
        data=array('h')
        low=0.
        for n in range(rate*3):
            t=n/rate;low=.87*low+.13*rng.uniform(-1,1)
            out=0.
            if i==4:
                for hit in (0,.23,.64):
                    u=t-hit
                    if u>=0:out+=math.exp(-16*u)*(.43*math.sin(670*u)+.17*math.sin(1043*u)+low)
            else:
                for delay,gain in ((0,1.),(.34,.24),(.79,.11)):
                    u=t-delay
                    if u<0:continue
                    p=math.tau*((366-i*43)*u+32*(1-math.exp(-5*u)))+1.5*math.sin(19*u)
                    out+=gain*min(1,u*23)*math.exp(-2.2*u)*(.42*math.sin(p)+.15*math.sin(2.01*p)+low*.43)
            data.append(int(28500*math.tanh(out)))
        with wave.open(str(Path(__file__).parent/'assets/audio'/('echo%d.wav'%i)),'wb') as f:
            f.setparams((1,2,rate,0,'NONE','not compressed'));f.writeframes(data.tobytes())
if __name__=='__main__':bake()

