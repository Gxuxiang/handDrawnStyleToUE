"""One-shot paw, wind, wing buzz and impact sounds for the practice map."""
from pathlib import Path
from random import Random
import math, wave, struct
def render():
    target=Path(__file__).resolve().parents[1]/'Saved'/'Leap'
    target.mkdir(parents=True,exist_ok=True)
    rng=Random(254)
    for effect,length in [('Paw',.17),('Wind',.32),('Kick',.23),('Sting',.44),('Alert',.35),('Flag',.66)]:
        rate=44100
        frames=bytearray()
        phase=air=bass=0
        for i in range(int(rate*length)):
            t=i/rate
            p=t/length
            air+=.29*(rng.uniform(-1,1)-air)
            bass+=.05*(air-bass)
            envelope=min(1,t*160)*(1-p)**2
            if effect in ('Alert','Sting'):
                f=(204 if effect=='Alert' else 332-220*p)+29*math.sin(34*t)
                phase+=math.tau*f/rate
                val=(math.sin(phase)+.45*math.sin(2*phase)+.22*math.sin(3*phase)+air)*.36
            elif effect=='Flag':
                val=sum(math.sin(t*math.tau*f)*math.exp(-q*t) for f,q in ((1140,2),(2371,6),(3784,15)))*.22
            else:
                k=effect=='Kick'
                phase+=math.tau*(260-186*p if k else 150+246*p)/rate
                val=(1.3*bass+.6*air+.26*math.sin(phase)) if effect!='Wind' else (1.2*air+2*bass)*math.sin(p*math.pi)*1.4
            frames.extend(struct.pack('<h',round(max(-1,min(1,val*envelope))*30000)))
        with wave.open(str(target/('Hop'+effect+'.wav')),'wb') as w:
            w.setparams((1,2,rate,0,'NONE','not compressed'))
            w.writeframes(frames)
if __name__=='__main__':render()
