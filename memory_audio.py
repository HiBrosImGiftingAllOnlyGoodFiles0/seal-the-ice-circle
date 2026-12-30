"""Bake mechanical sounds. No audio dependency at runtime."""
from array import array
from pathlib import Path
import math,random,wave
def bake():
    sr=32000;rand=random.Random(19);tau=math.tau
    for name,duration in [('shaft',6),('lift_door',1.8),('lift_run',7),('drop_key',1.1),('tape',1.86)]:
        data=array('h');bass=mid=0
        for i in range(round(sr*duration)):
            t=i/sr;s=lambda f:math.sin(t*tau*f)
            n=rand.uniform(-1,1);bass+=.021*(n-bass);mid+=.24*(n-mid)
            def hit(moment,freq,decay):
                u=t-moment
                return 0 if u<0 else math.exp(-decay*u)*(.37*math.sin(tau*freq*u)+.27*math.sin(tau*freq*1.73*u)+mid*.65)
            if name=='shaft':
                y=.06*s(50)+.037*s(100)+bass*(.5+.33*s(.5))+.015*mid+.13*hit(3.81,207,8)
            elif name=='lift_door':
                y=hit(.095,141,22)+hit(1.42,87,17)+hit(1.51,213,34)*.37
                y+=max(0,math.sin((t-.12)*2.41))*(.26*mid+.77*bass+.074*math.sin(tau*211*t+3*s(8)))
            elif name=='lift_run':
                u=max(0,min(1,(t-1.1)*1.4,(5.6-t)*1.25))
                y=u*(.72*bass+.144*math.sin(411*t+4*s(1))+.076*s(99))+.57*hit(5.33,71,8)
                for d in (2.16,3.45,4.55):y+=.38*hit(d,119,16)
                y+=.57*hit(5.57,1124,4)
            elif name=='tape':y=hit(.05,238,18)+.15*(n-mid)*(.5+.45*s(14))+.11*math.sin(750*t-172*t*t)
            else:y=.65*hit(.015,1773,13)+.57*hit(.049,2467,16)+.44*hit(.16,1841,19)+.22*hit(.27,1122,21)
            data.append(int(31000*math.tanh(y)*min(1,t*200,(duration-t)*24)))
        with wave.open(str(Path(__file__).parent/'assets/audio'/(name+'.wav')),'wb') as f:
            f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes(data.tobytes())
if __name__=='__main__':bake()

