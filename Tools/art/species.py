"""Build six original pairs of vertex-painted wings and the matching journal plates.

Run with desktop Python, Pillow and NumPy. Coordinates are right/away in centimetres,
with the existing SM_Butterfly thorax along negative Y. The diary sees the insect
head-up from above. Nothing here depends on the cat bundle.
"""
from math import cos, sin, pi, hypot
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

import artkit as art


def smooth(points, passes=1):
    points = list(points)
    for _ in range(passes):
        points = [((1-t)*a+t*c, (1-t)*b+t*d)
                  for (a,b),(c,d) in zip(points, points[1:]+points[:1])
                  for t in (.19, .81)]
    return points


def ellipse(x,y,w,h,rotation=0,steps=17):
    c,s = cos(rotation),sin(rotation)
    return [(x+c*w*cos(t)-s*h*sin(t), y+s*w*cos(t)+c*h*sin(t))
            for t in (j*2*pi/steps for j in range(steps))]


def signed(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def triangulate(path):
    # Ear clipping preserves the indentations between scallops and the forked tails.
    p = list(path)
    if sum(signed((0,0),a,b) for a,b in zip(p,p[1:]+p[:1])) < 0:
        p.reverse()
    while len(p)>2:
        for i in range(len(p)):
            a,b,c=p[i-2],p[i-1],p[i]
            if signed(a,b,c)<.0001:
                continue
            if any(min(signed(a,b,v),signed(b,c,v),signed(c,a,v))>=0
                   for v in p if v not in (a,b,c)):
                continue
            yield a,b,c
            p.pop(i-1)
            break
        else:
            if abs(sum(signed((0,0),a,b) for a,b in zip(p,p[1:]+p[:1]))) > .001:
                raise ValueError(f'Crossing contour {p}')
            return


class Plate:
    def __init__(self):
        self.wing=[]

    def dab(self, color, points, passes=1):
        self.wing.append((color, smooth(points, passes)))

    def spot(self, color,x,y,a,b=None,angle=0):
        self.dab(color, ellipse(x,y,a,b or a,angle,13),0)

    def line(self,color,a,b,width,end=.12):
        dx,dy=b[0]-a[0],b[1]-a[1]
        n=hypot(dx,dy)
        def side(p,d):
            return (p[0]-dy*d/n,p[1]+dx*d/n)
        self.dab(color,[side(a,width),side(b,end),side(b,-end),side(a,-width)],0)

    def rim(self,points,cx,cy,bands):
        for col,f in bands:
            self.dab(col,[(cx+(x-cx)*f,cy+(y-cy)*f) for x,y in points])

    def mesh(self,index,hand):
        art.group('Wing'+('R' if hand==1 else 'L')+f'{index:02}')
        for i,(ink,points) in enumerate(self.wing):
            def pos(x,y):
                # Separate brush layers just enough to avoid depth fighting.
                return (x*hand,y,.10+i*.047+.028*x)
            for a,b,c in triangulate(points):
                if hand<0:
                    b,c=c,b
                colors=[art.tint(ink,.935+.105*x/36-.046*y/24) for x,y in (a,b,c)]
                art.tri(pos(*a),pos(*b),pos(*c),colors)

    def print_plate(self,index,folder):
        # Supersample the same contours, adding fine dry-brush texture only at book size.
        w,h=768,640
        image=Image.new('RGBA',(w*2,h*2))
        pen=ImageDraw.Draw(image)
        ink='382735'
        wing=self.wing[:]
        for side in (-1,1):
            self.line(ink,(0,-8),(side*5,-16),.56,.34)
            self.line(ink,(side*5,-16),(side*8,-18),.39,.22)
            self.spot(ink,side*8,-18,.95)
            self.spot('ffe6a0',side*8,-18,.6)
        self.spot(ink,0,4,2,10)
        self.spot(ink,0,-3,2.8,6)
        self.spot(ink,0,-9,2.2,2.25)
        self.spot('856061',-.5,-4,1.2,3.8)
        self.spot('ecd2a3',-.85,-9,.7)
        for y in range(3,12,3):
            self.spot('a47459',0,y,1.45-.04*y,.43)
        body=self.wing[len(wing):]
        self.wing=wing
        x,y=zip(*(v for _,path in wing+body for v in path))
        scale=min(w*.91/max(x),h*1.82/(max(y)-min(y)))
        offset=h-(max(y)+min(y))*.5*scale
        for hand,strokes in [(-1,wing),(1,wing),(1,body)]:
            for color,p in strokes:
                pen.polygon([(round(w+x*scale*hand),round(offset+y*scale)) for x,y in p],
                            fill='#'+color.lstrip('!'))
        image=image.resize((w,h),Image.Resampling.LANCZOS)
        pixels=np.array(image)
        rng=np.random.default_rng(510+index)
        texture=np.zeros((h,w),np.float32)
        for nx,ny,strength in [(18,27,.055),(73,147,.035),(w,h,.030)]:
            field=Image.fromarray(rng.normal(0,strength,(ny,nx)).astype('f'))
            texture+=np.asarray(field.resize((w,h),Image.Resampling.BICUBIC))
        color=pixels[:,:,:3].astype('f')
        pixels[:,:,:3]=np.clip(color+(color*.5+49)*texture[:,:,None],0,255)
        pixels[pixels[:,:,3]==0,:3]=0
        Image.fromarray(pixels).save(folder/f'{index:02}.png')


def mint(p):
    dark,cream='135463','fff4c9'
    p.rim([(1,0),(14,-3),(25,1),(28,10),(24,18),(16,22),(8,21),(3,17)],
          14,9,[(dark,1),(cream,.91),('43c6ab',.78),('95efd0',.61)])
    for x,y in [(7,16),(13,18),(19,16),(23,12)]:
        p.line('339e9d',(x,y),(3,1),.5)
    p.spot('1aa098',16,10,3.4,2.8,.6)
    p.spot('!fff4cc',17,10,1.72)
    p.rim([(1,2),(5,-10),(14,-20),(26,-24),(34,-22),(38,-16),(37,-7),
           (32,0),(21,5),(6,5)],18,-9,
          [(dark,1),(cream,.93),('25bda8',.81),('65efd0',.65)])
    p.dab('a6ffdf',[(3,1),(12,-11),(20,-15),(25,-12),(17,-7),(14,0)])
    p.dab('138e91',[(18,-16),(22,-20),(31,-19),(35,-13),(33,-8),(28,-12)])
    for x,y in [(24,-17.5),(29,-15.7),(32,-12)]:
        p.spot('!fff9c6',x,y,1.25)
    for x,y in [(17,-17),(28,-10),(31,-4),(24,2)]:
        p.line('289f9b',(x,y),(2,2),.5)
    p.spot(cream,23,-5,3.8,1.45,-.2)
    p.spot(cream,17,-1,1.2)


def tangerine(p):
    ink='302338'
    p.rim([(1,1),(13,-4),(24,2),(28,8),(26,16),(21,20),(14,23),
           (8,22),(4,18)],13,9,[(ink,1),('ed5c27',.77),('ffab28',.62)])
    for x,y in [(7,18),(13,19),(19,17),(23,13),(25,8)]:
        p.line(ink,(x,y),(2,1),.77,.24)
    for x,y in [(8,19),(13,21),(19,19),(23.5,16),(25.5,11)]:
        p.spot('fff5cd',x,y,.98)
    p.rim([(1,3),(6,-12),(17,-20),(33,-27),(38,-26),(38,-16),(34,-4),
           (26,3),(19,6),(8,5)],17,-9,[(ink,1),('ef6421',.77)])
    p.dab('ffac22',[(3,0),(8,-11),(24,-18),(27,-12),(23,-2),(12,3)])
    p.dab(ink,[(19,-19),(33,-25),(38,-21),(33,-7),(26,-2),(25,-11)])
    for x,y in [(14,-17),(23,-15),(28,-9),(28,-2),(20,4)]:
        p.line(ink,(x,y),(1,3),.91,.27)
    p.line(ink,(16,-8),(22,3),.57,.69)
    for x,y,a,b in [(25,-17,2,1.15),(29,-13,2,1.4),(31,-9,1.4,1.2),
                     (34,-22,1.2,1.15),(36,-18,.9,.85),(35,-14,.8,.75),
                     (27,.3,1.1,.9),(23,2.4,.8,.8)]:
        p.spot('!fff7d9',x,y,a,b,-.48)


def sky(p):
    ink='1a2046'
    p.rim([(1,-2),(15,-6),(26,-1),(31,9),(29,16),(24,21),(17,23),
           (8,21),(4,15)],15,9,[(ink,1),('173bb8',.87),('218eff',.72)])
    p.dab('51eeff',[(2,1),(20,1),(26,6),(23,12),(17,16),(12,14)])
    for x,y in [(9,18),(17,19),(23,16),(28,12)]:
        p.line('2256c1',(x,y),(2,1),.5)
    p.rim([(1,3),(4,-10),(11,-20),(22,-25),(37,-26),(42,-19),(41,-8),
           (35,1),(26,6),(15,7)],21,-10,[(ink,1),('182d90',.83),('145ff4',.74)])
    p.dab('26bbff',[(2,3),(9,-13),(21,-20),(30,-19),(35,-9),(31,-3),(25,1),(15,4)])
    p.dab('75f7ff',[(8,-3),(19,-15),(28,-16),(33,-12),(21,-9),(22,-4)])
    for x,y in [(15,-19),(26,-21),(33,-15),(35,-9),(32,-2),(25,3)]:
        p.line('1962d3',(x,y),(2,3),.48)
    for x,y,r in [(33,-23,1.8),(37,-20,1.4),(39,-16,1),(38,-11,1),
                  (36,-6,.78),(31,1,.9),(27,3,.92)]:
        p.spot('!c1faff',x,y,r)
    p.dab('b5ffff',[(10,-10),(15,-16),(19,-17),(13,-12)])


def rose(p):
    ink='441833'
    p.dab(ink,[(0,1),(18,-2),(30,3),(27,8),(28,12),(24,14),(24,18),(20,19),
               (21,23),(17,30),(17,36),(14,37),(12,33),(15,23),(13,20),
               (9,23),(6,18),(3,19)])
    p.dab('cb194e',[(1,2),(20,-2),(27,4),(22,6),(25,10),(20,11),(21,16),
                    (17,15),(16,22),(14,17),(9,20),(6,14)])
    p.dab('ff5070',[(1,1),(19,0),(24,5),(19,6),(20,10),(14,10),(11,16),(7,11)])
    p.line('ff7489',(16,19),(14.5,34),.78,.4)
    for x,y in [(21,11),(17,15),(10,17)]:
        p.spot('ffc880',x,y,1.9,1.15,-.76)
    p.rim([(1,3),(5,-9),(12,-17),(28,-23),(40,-29),(37,-18),(38,-12),
           (34,-9),(34,-4),(30,-2),(27,3),(19,5)],18,-9,
          [(ink,1),('b51a4d',.81),('ff4f6f',.67)])
    p.dab('ff9595',[(3,2),(10,-9),(22,-15),(28,-15),(20,-9),(18,-4),(10,0)])
    p.dab(ink,[(22,-17),(37,-25),(36,-12),(33,-7),(27,-3),(29,-11)])
    for x,y in [(18,-16),(25,-13),(30,-7),(26,1)]:
        p.line('ad194c',(x,y),(2,3),.7)
    for x,y in [(28,-17),(31,-14),(32,-10)]:
        p.spot('!ffedb5',x,y,1.9,1.1,-.8)
    p.line('ff7182',(37,-24),(31,-18),.66)


def violet(p):
    ink='231642'
    def eye(x,y,r):
        for f,c in [(1,'3a204e'),(.85,'ed7840'),(.72,'ffcc69'),(.54,ink),(.32,'6246ae')]:
            p.spot(c,x,y,r*f)
        p.spot('!fff1ba',x-r*.17,y-r*.17,r*.18)
    p.rim([(0,0),(19,-2),(30,3),(31,11),(28,14),(28,18),(23,19),(20,23),
           (14,22),(10,24),(5,20),(1,15)],15,10,
          [(ink,1),('d081bd',.90),('4b2b8d',.81),('8957d5',.68)])
    for x,y in [(7,17),(12,19),(19,20),(26,14)]:
        p.line('50328a',(x,y),(2,1),.65)
    eye(17,12,7.8)
    p.rim([(1,3),(5,-10),(16,-23),(28,-25),(36,-22),(39,-14),
           (36,-9),(37,-5),(31,-1),(30,2),(24,4),(16,7)],
          19,-9,[(ink,1),('b065c3',.91),('503495',.83),('9264ed',.71)])
    p.dab('d998f7',[(3,1),(9,-12),(20,-17),(28,-14),(28,-5),(20,-2)])
    for x,y in [(13,-17),(21,-17),(28,-4),(24,2)]:
        p.line('7139ab',(x,y),(2,2),.7)
    eye(26,-11,8.6)
    for x,y in [(18,-20),(22,-21),(32,-19),(34,-16),(34,-7)]:
        p.spot('!ffe89e',x,y,.91)


def gold(p):
    ink,cream='34273c','fff6af'
    p.dab(ink,[(1,0),(19,-3),(33,3),(30,7),(31,11),(27,11),(28,16),
               (25,16),(31,28),(30,31),(26,27),(21,18),(19,19),(20,23),
               (16,35),(13,39),(12,36),(14,25),(13,19),(8,22),(5,16)])
    p.dab('ffab25',[(1,1),(18,-2),(30,4),(26,6),(28,9),(23,10),(25,14),
                    (21,13),(19,17),(16,16),(14,22),(13,16),(9,18),(5,13)])
    p.dab(cream,[(1,2),(22,2),(25,6),(19,6),(21,10),(16,9),(13,14),(7,10)])
    p.line('ffcf46',(17,18),(14,35),.83,.36)
    p.line('ffcf46',(24,16),(29,28),.6,.3)
    for x,y in [(10,16),(17,14),(23,10)]:
        p.spot(ink,x,y,2.5)
        p.spot('fd5434',x,y,1.62)
    p.rim([(1,4),(5,-8),(12,-16),(24,-22),(42,-30),(39,-18),
           (36,-14),(36,-8),(30,-3),(29,1),(22,5),(12,6)],
          19,-8,[(ink,1),('ffb525',.86),(cream,.68)])
    for x,y,x2,y2 in [(10,-13,11,-4),(17,-17,18,-7),(23,-21,25,-10),
                       (31,-23,31,-12),(32,-5,25,-7),(27,1,15,-2),(18,4,11,0)]:
        p.line(ink,(x,y),(x2,y2),2.05)
    p.line('ee8b15',(29,-15),(2,2),.9)
    for x,y in [(37,-23),(36,-19),(33,-14),(32,-10),(28,-5)]:
        p.spot('!ffed93',x,y,1.1)


if __name__=='__main__':
    folder=Path(__file__).resolve().with_name('species')
    folder.mkdir(exist_ok=True)
    for i,paint in enumerate((mint,tangerine,sky,rose,violet,gold),1):
        butterfly=Plate()
        paint(butterfly)
        for side in (-1,1):
            butterfly.mesh(i,side)
        butterfly.print_plate(i,folder)
    art.export('Species')
