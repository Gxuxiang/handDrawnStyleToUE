"""Right-handed illustration coordinates: right, away, up. Lengths in cm."""
import math
import struct, os
from functools import lru_cache
from math import sin,cos,pi,sqrt,radians
from pathlib import Path
meshes={}
uv_sets={}
_uvbuf=None
# Optional UV0 for the illustrated buildings, supplied in triangle order.
def atlas_uv(zone,u,v):
    def inset(t):return .009+.482*min(1,max(0,t))
    return (.5*(zone%2)+inset(u),.5*(zone//2)+inset(v))
def _plaster(p,n):
    x,y,z=p
    t=(x-283)/364 if abs(n[1])>.5 else (y-270)/300
    return atlas_uv(1,t,1-(z-12)/348)

_buf=None
def group(name):
    global _buf,_uvbuf
    _buf=meshes.setdefault(name,bytearray())
    _uvbuf=uv_sets.setdefault(name,bytearray()) if name in ('Posthouse','Belfry','PostSign') else None
@lru_cache(None)
def _parse(c):
    h=c.lstrip('!#')
    return tuple(int(h[k:k+2],16) for k in (0,2,4))
def tint(c,factor):
    return ('!' if c.startswith('!') else '')+''.join('%02x'%min(255,max(0,round(i*factor))) for i in _parse(c))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,t):return tuple(x*t for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(v):return mul(v,1/max(1e-12,sqrt(sum(i*i for i in v))))
def rotfn(rot):
    a,b,c=map(radians,rot)
    def rotate(p):
        x,y,z=p
        y,z=y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
        x,z=x*cos(b)+z*sin(b),-x*sin(b)+z*cos(b)
        return x*cos(c)-y*sin(c),x*sin(c)+y*cos(c),z
    return rotate
_write=struct.Struct('<6f4B').pack
def tri(a,b,c,color,w=0,normals=None,uv=None):
    if normals is None:
        n=cross(sub(b,a),sub(c,a))
        if sum(i*i for i in n)<1.e-12:return
        normals=[unit(n)]*3
    colors=[color]*3 if isinstance(color,str) else color
    weights=w if isinstance(w,(list,tuple)) else [w]*3
    for idx,(p,n,col,weight) in enumerate(zip((a,b,c),normals,colors,weights)):
        if _uvbuf is not None:
            coord=uv[idx] if uv else _plaster(p,n) if col=='F3CE93' else (-1.,-1.)
            _uvbuf.extend(struct.pack('<2f',*coord))
        _buf.extend(_write(p[1],p[0],p[2],n[1],n[0],n[2],*_parse(col),255 if col.startswith('!') else max(0,min(240,round(weight*240)))))
def quad(a,b,c,d,color,w=0,normals=None,uv=None):
    def sel(v,idx):return tuple(v[i] for i in idx) if isinstance(v,(list,tuple)) else v
    for idx in ((0,1,2),(0,2,3)):
        tri(*sel((a,b,c,d),idx),sel(color,idx),sel(w,idx),sel(normals,idx),sel(uv,idx))
def _cube(c,x,y,z,col,w):
    vs=[add(add(add(c,mul(x,i)),mul(y,j)),mul(z,k)) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
    for f in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]:
        corners=[vs[i] for i in f]
        tex=None
        if _uvbuf is not None:
            if col in ('553433','764439','9C5840','C98253'):
                # Each beam follows its own local direction, including slanted rafters.
                def dist(i):return math.dist(corners[0],corners[i])
                a,b=dist(1),dist(3)
                strip=int(abs(c[0]*.61+c[2]*.37+c[1]*.52))%5
                start=.23*(1+sin(c[2]*.6+c[0]*.18))
                length=min(.99-start,max(.34,max(a,b)/258))
                tex=[atlas_uv(2,start+length*i,(strip+.15+.68*j)/5) for i,j in
                       ([(0,0),(1,0),(1,1),(0,1)] if a>b else [(0,0),(0,1),(1,1),(1,0)])]
            elif col=='SeaDoor':
                tex=[atlas_uv(3,(p[0]-426.5)/77,(164-p[2])/146) for p in corners]
        quad(*corners,'207170' if col=='SeaDoor' else col,w,uv=tex)
def box(center,size,color,rot=(0,0,0),w=0):
    x,y,z=[i/2 for i in size]
    r=rotfn(rot)
    _cube(center,r((x,0,0)),r((0,y,0)),r((0,0,z)),color,w)
def _basis(d):
    v=unit(d)
    p=unit(cross((0,0,1) if abs(v[2])<.999 else (0,1,0),v))
    return p,cross(v,p)
def beam(a,b,width,depth,color,w=0):
    d=sub(b,a)
    p,q=_basis(d)
    _cube(mul(add(a,b),.5),mul(p,width/2),mul(q,depth/2),mul(d,.5),color,w)
def rod(a,b,r,color,n=8,r2=None,w=0):
    p,q=_basis(sub(b,a))
    if r2 is None:r2=r
    ringpoints=[add(mul(p,cos(i*2*pi/n)),mul(q,sin(i*2*pi/n))) for i in range(n)]
    for i,u in enumerate(ringpoints):
        v=ringpoints[(i+1)%n]
        A,B,C,D=add(a,mul(u,r)),add(a,mul(v,r)),add(b,mul(v,r2)),add(b,mul(u,r2))
        quad(A,B,C,D,color,w)
        tri(a,B,A,color,w)
        tri(b,D,C,color,w)
def ball(center,radii,color,n=10,m=6,w=0):
    if isinstance(radii,(float,int)):radii=(radii,)*3
    grid=[]
    for j in range(m+1):
        phi=pi*(j/m-.5)
        row=[]
        for i in range(n):
            a=i*2*pi/n
            d=(cos(phi)*cos(a),cos(phi)*sin(a),sin(phi))
            row.append((add(center,tuple(v*r for v,r in zip(d,radii))),unit(tuple(v/max(.001,r) for v,r in zip(d,radii)))))
        grid.append(row)
    for j in range(m):
        for i in range(n):
            v=[grid[j][i-1],grid[j][i],grid[j+1][i],grid[j+1][i-1]]
            for idx in ((0,1,2),(0,2,3)):
                if (not j and idx[1]==1) or (j==m-1 and idx[1]==2):continue
                tri(*(v[k][0] for k in idx),color,w,[v[k][1] for k in idx])
def ring(center,r,tube,color,axis='y',n=16,m=6,w=0):
    d={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis]
    p,q=_basis(d)
    def pos(i,j):
        a,b=i*2*pi/n,j*2*pi/m
        radial=add(mul(p,cos(a)),mul(q,sin(a)))
        return add(center,add(mul(radial,r+tube*cos(b)),mul(d,tube*sin(b))))
    for i in range(n):
        for j in range(m):
            quad(pos(i,j),pos(i+1,j),pos(i+1,j+1),pos(i,j+1),color,w)
def export(subdir='Art'):
    folder=Path(__file__).resolve().parents[2]/'Saved'/subdir
    folder.mkdir(parents=True,exist_ok=True)
    for name,buf in meshes.items():
        assert len(buf)%84==0 and len(buf)>0,name
        (folder/(name+'.mesh')).write_bytes(buf)
        if name in uv_sets:
            assert len(uv_sets[name])*28==len(buf)*8
            (folder/(name+'.uv')).write_bytes(uv_sets[name])
        print(name,len(buf)//84)
def river(y):
    return (32*math.sin(y/203)+0.00012*y*abs(y),156+10*math.sin(y/103)+14*math.sin(y/180)**2)
def path(x):
    return 0 if abs(x)<215 else 50*math.sin((abs(x)-215)/175)*(1 if x>0 else -1)
