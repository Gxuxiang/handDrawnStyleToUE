"""Flower banks at nectar stops, long cover grass, and the focus sight."""
from artkit import *
from random import Random
rng=Random(681)
r=rng.uniform
pick=rng.choice

def clump(x,y,size):
    for j in range(10):
        a,b=x+r(-7,7),y+r(-6,6)
        h=r(.53,1.1)*size
        lean=r(-.48,.48)*h
        k=r(2.0,4.5)
        col=pick(['91ac4c','d0cc65','baca65','89ae66','bad362'])
        tip=(a+lean,b+r(-8,8),h)
        q=(a+.28*lean,b,h*.65)
        quad((a-k,b,0),(a+k,b,0),add(q,(k*.8,0,0)),sub(q,(k*.75,0,0)),['526c42','627e3f',col,col],[0,0,.42,.42])
        tri(sub(q,(k*.75,0,0)),add(q,(k*.8,0,0)),tip,[col,col,tint(col,1.16)],[.42,.42,.86])

def blossom(x,y,h,radius):
    base=(x,y,0)
    q=(x+r(-6,6),y+r(-5,5),h)
    rod(base,q,1,'779348',4)
    col=pick(['fff8cc','fff3b2','ff9b54','ffb284','ff7463','ffe284'])
    for i in range(6):
        a=i*pi/3
        v=(cos(a)*radius,sin(a)*radius*.73,sin(a)*radius*.63)
        k=(-sin(a)*radius*.36,cos(a)*radius*.29,cos(a)*radius*.27)
        p=add(q,mul(v,.65))
        quad(q,sub(p,k),add(q,v),add(p,k),[tint(col,.76),col,tint(col,1.11),col],.8)
    ball(add(q,(0,-1.4,1)),radius*.28,'!ffce34',6,3,.8)

group('GlenCover')
for j in range(105):
    a=r(0,2*pi)
    d=r(0,1)**.5
    x,y=cos(a)*d*129,sin(a)*d*93
    clump(x,y,r(28,63)*(1.1-.42*d*d))
    if j%4==0:blossom(x,y,r(28,46),r(3,6))
group('NectarBank')
for j in range(53):
    a=r(0,2*pi)
    d=r(0,1)**.5
    x,y=cos(a)*d*72,sin(a)*d*55
    clump(x,y,r(18,31))
    blossom(x,y,r(31,53)*(1.15-.42*d*d),r(6,12))
group('InstinctDust')
for x,y,z,s in [(0,0,0,6),(-6,0,7,2)]:
    quad((x-s,y,z),(x,y,z+1.5*s),(x+s,y,z),(x,y,z-1.5*s),'!fff9a5')
export('Species')
