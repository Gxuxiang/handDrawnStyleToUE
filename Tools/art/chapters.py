"""Paint the five field missions. Run with desktop Python from the project.

The sprites stay on one 4096² sheet to leave room for the album and Rive
animation samplers on SM5. All coordinates are in the 2560 logical atlas.
"""
from pathlib import Path
from math import atan2, pi, sin, cos, exp
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

import scoreboard as s
from scoreboard import (tape, swash, dot, text, oval, shape, stroke, paper, begin, rag, key,
                        sparkle, flower, sprig, rng, xy, S, ink, green, brown, rust, cream)
from album import star, dashed, sprout
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from chapter_hud import PINS, PAGE, MEDALS

STAGES=[
    ('初遇花径','#1a735f','#afd9af',('在花径上捕获 3 只蝴蝶','在 45 秒内完成','每次出爪或飞扑都命中'),
     '金圈亮起时，近处轻拍，远处松手飞扑。','捕获蝴蝶','空格','轻按拍蝶 · 按住蓄力'),
    ('草丛伏击','#557235','#c6d78d',('在草丛边捕获 2 只蝴蝶','在 50 秒内完成','分别潜行接近两只蝴蝶再捕获'),
     '按住 Ctrl 潜行靠近，松开后也能拍或扑。','捕获蝴蝶','空格','轻按拍蝶 · 蓄力飞扑'),
    ('空中猎手','#246780','#a6d9df',('在花坡上捕获 2 只蝴蝶','完成 1 次完美捕获','在 55 秒内完成'),
     '飞扑时，趁金圈亮起再按空格伸爪。','捕获蝴蝶','空格','蓄力飞扑 · 再按伸爪'),
    ('屋脊接力','#ab4e35','#f3b98a',('从钟楼和邮局屋顶各扑到 1 只','完成 1 次连续跳跃','在 100 秒内完成'),
     '落脚后马上蓄力，顺势跳上屋檐。','屋顶扑蝶','空格','落地再按 · 连续跳跃'),
    ('花园来客','#934961','#efb3b4',('赶入花圃或直接捕获，共 3 只','在 55 秒内完成','至少赶回 1 只，且从未赶错方向'),
     '想赶蝶，绕到蝴蝶背后朝花圃跑。','赶回或捕获','空格','轻拍或飞扑 · 奔跑赶蝶')
]

def unit(value):
    return round(value*1.6)


def place(x,y):
    pic=s.sheet.resize(tuple(unit(v/S) for v in s.sheet.size),Image.Resampling.LANCZOS)
    atlas.alpha_composite(pic,(unit(x),unit(y)))


def rect(x,y,w,h,c,r=0):
    s.d.rounded_rectangle(xy((x,y,x+w,y+h)),radius=round(S*r),fill=c)


def brush(points,c,w):
    stroke(points,c,w)
    for x,y in points:
        dot(x,y,w*.48,c)


def path(points, k=3):
    points=list(points)
    for _ in range(k):
        points=[points[0]]+[(x*(1-f)+a*f,y*(1-f)+b*f)
            for (x,y),(a,b) in zip(points,points[1:]) for f in (.23,.77)]+[points[-1]]
    return points


def paint_shape(x,y,rx,ry,c):
    pts=[]
    for i in range(44):
        a=i*pi/22
        r=rng.uniform(.93,1.06)
        pts.append((x+rx*cos(a)*r,y+ry*sin(a)*r))
    shape(pts,c)


def scene_blit(pic,x,y,angle=0):
    if angle:
        pic=pic.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    s.sheet.alpha_composite(pic,(round(x*S-pic.width/2),round(y*S-pic.height/2)))


def vignette(bg, x, y, w, h, color):
    # Torn paper silhouette plus a small drop shadow under the cutout.
    mask=Image.new('L',xy((w,h)))
    outer=[xy(p) for p in rag(2,2,w-4,h-4,0)]
    ImageDraw.Draw(mask).polygon(outer,fill=255)
    bg.putalpha(mask)
    shade=Image.new('RGBA',bg.size,color)
    shade.putalpha(mask.point(lambda a:a//2))
    s.sheet.alpha_composite(shade,xy((x+1,y+3)))
    s.sheet.alpha_composite(bg,xy((x,y)))


def grass(x,y,w,n=8):
    for _ in range(n):
        a=x+rng.uniform(-w,w)
        b=y+rng.uniform(-.3*w,.3*w)
        col=rng.choice(['#acc260','#86a45d','#637c51','#e5cf68','#679368'])
        shape([(a-1,b),(a+rng.uniform(-3,5),b-rng.uniform(2,8)),(a+1.5,b)],col)


def cluster(x,y,k,c):
    for i in range(7):
        a=x+rng.uniform(-20,20)*k
        b=y+rng.uniform(-10,7)*k
        grass(a,b,5,3)
        flower(a,b-rng.uniform(1,4),rng.uniform(.27,.62)*k,c)


def tree(x,y,k,kind):
    palette=[('#467467','#64965c','#acbc55','#dfd466'),('#346557','#588b6a','#85ae60','#c5ca67'),
             ('#777f4f','#a2a555','#dbb759','#f2d764')][kind%3]
    oval(x-3*k,y,21*k,5*k,'#b1bb7d')
    brush([(x,y),(x+k,y-28*k)],'#875238',4.2*k)
    for i,(a,b,z) in enumerate([(-3,-21,16),(2,-24,17),(1,-28,13),(7,-32,7)]):
        paint_shape(x+a*k,y+b*k,z*k,z*k*.86,palette[i])
    for _ in range(14):
        oval(x+rng.uniform(-11,13)*k,y+rng.uniform(-37,-17)*k,k*2.1,k*1.4,rng.choice(palette[1:]),angle=-27)


def pine(x,y,k):
    oval(x-4*k,y,16*k,4*k,'#a2b47b')
    brush([(x,y),(x,y-13*k)],'#774933',3.2*k)
    for i in range(3):
        a,b=(13-i*2)*k,y-(6+10*i)*k
        shape([(x-a,b),(x,b-27*k),(x+a,b-1),(x,b+2)],['#3d7767','#518763','#6b995a'][i])
        shape([(x,b+2),(x,b-27*k),(x+a,b-1)],['#77a658','#98b455','#bdc85a'][i])


def ground(x,y,k):
    oval(x-2*k,y,44*k,7*k,'#aab475')
    oval(x-5*k,y,29*k,4*k,'#808960')


def home(x,y,k=1,bell=False):
    def pts(arr):
        return [(x+a*k,y+b*k) for a,b in arr]
    def poly(arr,c,ed=brown,w=1.2):
        shape(pts(arr),c,ed,w*k)
    def line(arr,c,w):
        stroke(pts(arr),c,w*k)
    ground(x,y,k)
    if bell:
        for a in [-1,1]:
            line([(25*a,-42),(25*a,0)],'#784032',6)
            line([(23*a,-30),(24*a,-6)],'#b56941',2)
            line([(25*a,-25),(14*a,-39)],'#784032',3)
        line([(-28,-40),(28,-40)],brown,5)
        line([(0,-40),(0,-30)],brown,3)
        line([(0,-15),(0,-4)],'#a14934',2)
        dot(x,y-5*k,3*k,'#eb6433')
        poly([(-13,-12),(-9,-18),(-7,-30),(-3,-33),(3,-33),(7,-30),(9,-18),(13,-12),(1,-10)],'#ffba36')
        line([(-10,-15),(-4,-14),(8,-15)],'#ffdd77',2.5)
        poly([(-6,-18),(-4,-27),(-2,-30),(0,-20)],'#ffec99',None)
    else:
        poly([(-38,-37),(-37,0),(21,1),(23,-41)],'#f9d599')
        poly([(21,1),(39,-5),(37,-42),(22,-41)],'#ca8561')
        line([(-35,-4),(20,-4)],'#a85c49',5)
        for a in [-35,20]:
            line([(a,-35),(a,-1)],'#804331',3.5)
        rect(x-14*k,y-20*k,15*k,21*k,'#642f27',2)
        rect(x-12*k,y-18*k,11*k,18*k,'#257671',1)
        dot(x-4*k,y-9*k,k,'#fbca61')
        for a in [-25,10]:
            rect(x+(a-5)*k,y-22*k,10*k,13*k,'#ffef9f',1)
            line([(a-5,-22),(a+5,-22),(a+5,-9),(a-5,-9),(a-5,-22)],'#6d3723',1.4)
            line([(a-5,-16),(a+5,-16)],'#653124',1.2)
            line([(a,-22),(a,-9)],'#653124',1.1)
        poly([(20,-47),(20,-68),(29,-68),(30,-48)],'#c27651')
        line([(18,-66),(31,-66)],'#763e28',5)
        for i in range(3):
            paint_shape(x+(24+6*i)*k,y-(75+6*i)*k,(4+i)*k,(3+i)*k,'#fff7dc')
    w=37 if bell else 46
    v=0 if bell else -7
    poly([(-w,-37),(v,-61),(w,-36),(w-2,-29),(v,-47),(-w,-29)],'#cf4931')
    line([(-w,-37),(v,-61),(w,-36)],'#f39547',4.5)
    line([(-w,-30),(v,-50),(w,-30)],'#77392b',3.5)
    for side in [-1,1]:
        for i in range(1,6):
            a=v+side*(w-side*v)*i/6
            b=-58+22*i/6
            line([(a,b),(a,b+6)],'#a23c29',1.2)
    if not bell:
        poly([(-35,-33),(v,-49),(23,-33)],'#fff0b5')
        dot(x+v*k,y-37*k,5.2*k,'#703829')
        dot(x+v*k,y-37*k,3.2*k,'#ffde71')
        for a in [-34,17]:
            poly([(a+1,-38),(a+5,-27),(a-1,-32),(a-7,-22),(a-5,-36)],'#799338',None)


def windmill(x,y,k):
    ground(x,y,k*.77)
    shape([(x-16*k,y),(x-8*k,y-47*k),(x+10*k,y-47*k),(x+17*k,y)],'#ffe1a1',brown,1.3)
    stroke([(x+8*k,y-41*k),(x+13*k,y-2*k)],'#d69568',5*k)
    shape([(x-19*k,y-44*k),(x,y-68*k),(x+18*k,y-44*k)],'#d95535',brown,1.4)
    rect(x-5*k,y-15*k,10*k,15*k,'#744734',3)
    cy=y-44*k
    for i in range(4):
        a=.54+i*pi/2
        def point(r,d=0):
            return x+k*(r*cos(a)+d*sin(a)),cy+k*(r*sin(a)-d*cos(a))
        shape([point(11),point(37),point(37,10),point(11,7)],'#efac55',brown,1)
        stroke([point(0),point(40)],brown,2.1*k)
        for j in range(4):
            stroke([point(14+6*j),point(14+6*j,7+.5*j)],'#ffe9a9',1.8*k)
    dot(x,cy,5*k,brown)
    dot(x,cy,3*k,'#efa940')


def map_land():
    begin(590,470)
    rect(0,0,590,470,'#efdfac')
    for _ in range(145):
        paint_shape(rng.uniform(-5,595),rng.uniform(-4,472),rng.uniform(34,70),rng.uniform(22,43),
                    rng.choice(['#e6d991','#d0d48b','#e0db95','#f5dc8c','#d6d991','#e6e29f']))
    for _ in range(270):
        grass(rng.uniform(16,570),rng.uniform(13,456),8,4)
    for _ in range(24):
        cluster(rng.randint(13,573),rng.randint(11,443),.68,rng.choice(['#fff8cc','#e99852','#da7152']))
    river_pts=path([(278,-10),(248,80),(270,125),(265,200),(240,270),(265,335),(279,365),(238,486)],4)
    for width,color in [(82,'#b8bf78'), (71,'#d8c083'),(65,'#f9e4b3'),(58,'#519189'),(54,'#689f91'),(48,'#71b8af'),(34,'#82cac1')]:
        brush(river_pts,color,width)
    for x,y in river_pts:
        a=x+rng.uniform(-21,19)
        stroke([(a-1,y+1),(a+3,y+.5),(a+8,y)],rng.choice(['#55a7a7','#b9dfc5','#fff1c4','#a6ded6']),rng.uniform(.7,2))
    road=path([(-12,191),(140,180),(183,205),(252,222),(371,219),(406,195),(585,153)],4)
    foot=path([(29,36),(39,167),(87,225),(152,325),(182,359),(219,462)],3)
    fork=path([(371,218),(458,259),(503,352),(474,462)],3)
    for q in [road,foot,fork]:
        brush(q,'#c5ac69',25)
        brush(q,'#eed09a',22)
        brush(q,'#ffdc9e',17)
        for x,y in q[::2]:
            oval(x+rng.uniform(-8,8),y+rng.uniform(-7,7),rng.uniform(1,3),.83,'#caa16e')
    for i in range(10):
        x=211+8*i
        y=222-7*sin(i*pi/9)
        rect(x,y-14,8.6,32,['#dc9f5c','#bb7240','#d18849'][i%3],1)
        stroke([(x,y-14),(x,y+16)],'#904628',1.3)
    for h0 in (-14,19):
        a=[(207+23*i,221+h0-7*sin(i*pi/4)) for i in range(5)]
        for b,c in a:
            stroke([(b,c+3),(b,c-14)],brown,3.5)
            dot(b,c-14,2.4,'#f9c170')
        stroke([(b,c-9) for b,c in a],brown,4)
        stroke([(b,c-11) for b,c in a],'#f5bd73',2)
    # Woodland clumps leave small clearings for numbered pawprint stops.
    for i in range(3):
        for k in range(22):
            x=k*28 + rng.uniform(-8,8)
            y=13+18*i+rng.uniform(-13,11)
            if not 224<x<308 and not 433<x<515:
                (tree(x,y,rng.uniform(.85,1.4),k) if k%3 else pine(x,y,rng.uniform(.8,1.3)))
    for i in range(44):
        x=rng.uniform(0,588)
        y=rng.uniform(411,487)
        if x<200 or x>291:
            tree(x,y,rng.uniform(.9,1.5),rng.randrange(3))
    for box in [(5,82,169,262),(142,180,245,281),(52,89,263,320),(316,355,250,306),(554,608,260,389)]:
        for x,y,k in sorted([(rng.uniform(*box[:2]),rng.uniform(*box[2:]),rng.uniform(.8,1.34)) for _ in range(9)],key=lambda p:p[1]):
            if rng.random()<.4:pine(x,y,k)
            else:tree(x,y,k,rng.randrange(3))
    # Picnic linen, tiny garland and an apple basket.
    for i in range(8):
        for j in range(5):
            rect(35+i*6.5,123+j*5,6.5,5,['#e87556','#ffdfa3','#ffdfa3','#fff4cd'][i%2+2*(j%2)])
    for a in (23,99):
        stroke([(a,143),(a,96)],brown,1.7)
    stroke(path([(23,96),(49,107),(67,108),(99,96)]),brown,1)
    for i in range(7):
        a,b=26+i*10,96+10*sin(i*pi/7)
        shape([(a,b),(a+9,b),(a+4,b+10)],['#db6355','#469a8a','#ffb437'][i%3])
    oval(62,126,9,6,'#a5632f',brown)
    for i in range(6):
        dot(57+i*2,122+sin(i)*2,2.3,'#d65939')
    for a,b in [(180,127),(340,125),(472,307),(141,358)]:
        for d in range(2):
            stroke([(a-29,b+d*6),(a+25,b-4+d*6)],'#b57941',3)
        for d in range(4):
            stroke([(a-25+d*16,b+8-d),(a-25+d*16,b-8-d)],brown,3)
    home(192,169,1,True)
    home(403,171,1.25,False)
    windmill(510,125,1.23)
    for a,b in [(182,167),(217,164),(363,172),(439,166),(517,130)]:
        cluster(a,b,.9,'#eef5ca')
    for a,b,k in [(53,340,1.4),(105,323,.8),(122,385,1.35),(411,289,1.15),(503,307,1.5),
                  (443,348,1.16),(536,180,1.3),(436,253,.88),(140,263,1.45),(72,75,1.05)]:
        cluster(a,b,k,rng.choice(['#cc7158','#ffebaa','#fff7dd','#cd8065']))
    for n in range(12):
        a,b=rng.randint(335,387),rng.randint(284,328)
        stroke([(a,b),(a+3,b-20)],'#749550',1.3)
        flower(a+3,b-20,.74,'#fcba38')
    for n in range(32):
        a,b=rng.randint(66,160),rng.randint(42,161)
        for i in [-1,1]:
            shape([(a,b),(a+i*5,b-10),(a+i,b+3)],'#7f9843')
    trail=path([(156,326),(81,232),(45,137),(96,104),(117,172),(165,205),(233,221),(312,226),(393,306),(378,367),
                (327,349),(301,285),(310,211),(318,133),(334,101),(372,57),(471,67),(454,179),(503,245)],2)
    dashed(trail,'#9a5a3d',2.15,1)
    s.butterfly(139,145,.79,0)
    s.butterfly(482,377,1,3)
    s.butterfly(448,85,.8,1)
    # Hand-drawn compass rose on the corner of the folded map.
    x,y=50,394
    oval(x,y,24,24,'#ffedbc','#a57743',1.7)
    oval(x,y,20,20,'#f7e3af','#b99964',.8)
    for i in range(4):
        a=i*pi/2
        r=27 if i==0 else 24
        shape([(x+sin(a)*r,y-cos(a)*r),(x-5*cos(a),y-5*sin(a)),(x+5*cos(a),y+5*sin(a))],
              '#bd5539' if i==0 else '#408b73',brown,1)
    dot(x,y,4,'#ffcd65')
    text(x,357,'N',13,brown,True)
    return s.sheet


def journal():
    painting=map_land()
    begin(1360,700)
    rect(39,37,1286,652,'#331717a6',30)
    s.sheet=s.sheet.filter(ImageFilter.GaussianBlur(10*S))
    s.d=ImageDraw.Draw(s.sheet)
    for g,c in [(0,'#542f23'),(3,'#b5733d'),(8,'#955033'),(15,'#773924')]:
        rect(24+g,14+g,1312-2*g,665-2*g,c,23)
    for y in (24,669):
        dashed([(51+i*2.5,y) for i in range(504)],'#ecc795',1.4)
    for x in (34,1325):
        dashed([(x,41+i*2.5) for i in range(245)],'#ecc795',1.4)
    for g,c in enumerate(['#b48653','#eabe83','#ffde93','#b99364','#ffeaba','#cf965b','#efcd97','#c89c64']):
        rect(42+g,28+g,1276-g*2,633-g*1.25,c,11)
    for x in [50,680]:
        shape(rag(x,37,629,613,0),'#fff2cf','#daba92',.8)
    for i in range(11300):
        x,y=rng.uniform(54,1306),rng.uniform(38,648)
        stroke([(x,y),(x+rng.uniform(.6,3.7),y-.17)],rng.choice(['#f3dfb4','#eedcb6','#fff9d8']),rng.uniform(.24,.86))
    for x in np.arange(703,1290,21):
        for y in range(49,640,20):dot(x,y,.58,'#e1c99c')
    for x in range(-33,34):
        q=exp(-abs(x)*.081)
        c=tuple(round(a*(1-q)+b*q) for a,b in zip((255,242,207),(156,111,68)))
        stroke([(680+x,37),(680+x,650)],c,1.22)
    for y in range(72,646,51):
        for x in (671,689):dot(x,y,3.6,'#664b30')
        stroke([(671,y),(680,y+1),(689,y)],'#efcf91',3.1)
        stroke([(671,y-1.4),(689,y-1.4)],'#fff6cf',1.47)
    swash(272,104,218,15,'#f9d578',-3)
    text(273,86,'风铃溪手账',39,green,weight=.84)
    stroke([(392,72),(390,105)],'#b88554',1.3)
    text(494,88,'第一章 · 扑蝶小径',19,brown)
    for n in range(3):
        oval(124+n*9,89+(2-n)*4,3,10,'#80a06c',angle=21*n-44)
    flower(108,88,1.34)
    s.paw(606,89,1.28,'#b97949')
    vignette(painting,70,130,590,470,'#89663e')
    tape(89,132,103,22,23,'#6dad97cf','check')
    tape(633,584,92,25,19,'#e58154d5')
    tape(1259,52,99,26,-21,'#76a98ed5','check')
    text(353,624,'沿着爪印，选一处喜欢的地方出发。',18,brown)
    for a in [162,545]:
        stroke([(a-28,627),(a+26,625)],'#b0895d',1.1)
        sparkle(a,626,6,'#dd9744')
    shape([(1183,19),(1220,17),(1221,91),(1201,79),(1184,93)],'#a44732')
    shape([(1187,19),(1217,18),(1218,85),(1201,75),(1187,87)],'#d46246')
    s.paw(1201,56,.84,'#fce1a4')
    for i,(x,y) in enumerate(PINS):
        a,b=x-120,y-95
        oval(a,b+2,24,24,'#865d36')
        oval(a,b,24,24,'#fff4d3')
        oval(a,b,20.5,20.5,STAGES[i][1])
        text(a,b,'0'+str(i+1),22,'#fff6da',True,.68)
    place(0,0)


def tabby(x,y,leap=False,crouch=False):
    red='#ab542d'
    fur='#ed9341'
    ivory='#fff3d3'
    outline='#66382c'
    # Pose-specific tail, back paws, shoulder and far forepaw.
    if leap:
        tail=[(-65,13),(-109,1),(-139,-21),(-164,-16),(-164,-6)]
        hind=[(-57,26),(-86,41),(-121,53)]
        reach=[(9,25),(46,26),(103,-1)]
        dx,dy,tilt=-44,15,-10
    elif crouch:
        tail=[(-56,15),(-112,5),(-120,-28),(-135,-46),(-149,-35)]
        hind=[(-53,31),(-78,40),(-105,45)]
        reach=[(4,26),(33,43),(85,42)]
        dx,dy,tilt=-48,11,3
    else:
        tail=[(-39,44),(-85,64),(-102,53),(-112,23),(-129,22)]
        hind=[(-29,46),(-30,58),(-4,64)]
        reach=[(14,27),(53,4),(74,-20)]
        dx,dy,tilt=-15,32,-7
    def tr(arr):
        return [(x+a,y+b) for a,b in arr]
    def limb(q,c,w):
        brush(path(tr(q)),outline,w+3)
        brush(path(tr(q)),c,w)
        brush(path(tr(q))[-4:],'#ffebc8',w+.3)
    limb(tail,fur,19)
    limb(hind,red,17)
    limb(reach,red,18)
    oval(x+dx,y+dy,58 if leap or crouch else 38,32 if leap or crouch else 41,fur,outline,1.6,tilt)
    for i in range(3):
        a=dx+14*(i-1)
        shape(tr([(a-10,dy-27),(a+1,dy-29),(a+4,dy-11)]),'#ca612b')
    oval(x+dx+14,y+dy+14,30,18,ivory,angle=tilt)
    if leap or crouch:
        limb([(-54,21),(-76,39),(-99,47 if crouch else 70)],fur,20)
        limb([(1,22),(34,39),(69,46 if crouch else 30)],fur,19)
    else:
        limb([(-12,24),(-7,40),(-7,63)],fur,19)
    # Teal collar and brass bell.
    brush(tr([(-25,14),(-3,19),(23,12)]),'#236859',11)
    dot(x+12,y+23,7,brown)
    dot(x+12,y+22,6,'#ffc949')
    dot(x+13,y+21,2.5,'#fff4af')
    y-=14
    for i in [-1,1]:
        shape(tr([(39*i,-4),(42*i,-49),(11*i,-25)]),fur,outline,2.2)
        shape(tr([(34*i,-9),(37*i,-39),(17*i,-22)]),'#dc7860')
    oval(x,y,45,35,fur,outline,1.7)
    for i in [-1,0,1]:
        shape(tr([(i*13-5,-32),(i*13+5,-32),(i*12,-14-(4 if i else 0))]),'#c65c29')
    oval(x+6,y+18,28,15,ivory)
    shape(tr([(-6,12),(4,-7),(19,14)]),ivory)
    for a in [-1,1]:
        j=x+6+a*20
        oval(j,y,8,10,'#265343',outline,1.4)
        oval(j+2,y-1,5.9,8.7,'#372f29')
        dot(j+4,y-5,2.9,'#fff9dc')
        dot(j-2,y+5,1.6,'#7dc79b')
        oval(x+31*a,y+12,6,4,'#e97c56')
        for k in [0,1]:
            stroke(tr([(a*27,16+k*3),(a*53,12+k*14)]),outline,1.3)
        stroke(path(tr([(6,13),(6+a*4,18),(6+a*10,15)])),outline,1.55)
    shape(tr([(1,10),(11,10),(6,15)]),'#974535',outline,.9)


def picture(i):
    begin(460,195)
    sky=['#a8d8ce','#bddbb8','#93d0da','#f6c489','#f5cb97'][i]
    land=['#b5c364','#8eb463','#f6d155','#86a580','#c9c55d'][i]
    rect(0,0,460,195,sky)
    dot(351,54,36,'#fff1b4')
    for x,y in [(56,33),(103,65),(264,51),(405,30)]:
        for j in range(4):paint_shape(x+j*10,y-8*sin(j),18,8,'#fff5d9')
    for k,c in enumerate(['#9bba85','#7a9f70',land]):
        pts=[(j*9,80+k*26+9*sin(j*.17+k)+9*cos(j*.15-2*k)+rng.uniform(-3,3)) for j in range(54)]
        shape(pts+[(463,195),(0,195)],c)
    for k in range(6):
        pine(k*18,104+8*sin(k),.8+rng.random()*.5)
        tree(394+k*16,114+9*cos(k),.7+rng.random()*.55,(i+k)%3)
    if i==0:home(70,138,1.17,True)
    if i==3:home(386,155,1.4,False)
    if i==4:windmill(92,123,1.1)
    for _ in range(75):
        a,b=rng.uniform(1,459),rng.uniform(128,194)
        grass(a,b,5,4)
        if rng.random()<.45:flower(a,b,.5,rng.choice(['#ffefbf','#e57a49','#febb34']))
    if i==3:
        for x0,x1,y in [(-25,143,117),(350,490,145)]:
            shape([(x0,y+35),((x0+x1)*.5,y),(x1,y+35),(x1,195),(x0,195)],'#f8d99e')
            stroke([(x0,y+35),((x0+x1)*.5,y),(x1,y+35)],'#8e4934',21)
            stroke([(x0,y+30),((x0+x1)*.5,y-5),(x1,y+30)],'#d96736',17)
            for j in range(14):
                x=x0+(x1-x0)*j/14
                stroke([(x,y-12+5*abs(j-7)),(x+1,y-1+5*abs(j-7))],'#f59858',2)
    h=[102,120,78,78,111][i]
    tabby(191 if i==4 else 217,h,i>=2,i==1)
    for j in range(18):
        x=14+25*j
        if i==1 or x<100 or x>310:
            k=rng.uniform(.85,1.75)
            if i==1:
                for _ in range(6):
                    a=x+rng.uniform(-14,14)
                    shape([(a-7,196),(a+rng.uniform(-18,18),193-rng.uniform(28,74)),(a+4,196)],
                          rng.choice(['#779650','#8cb261','#aed268','#54774c']))
            else:sprig(x,202,k,rng.choice([-1,1]),['#fff3ce','#f6c35e','#f6aa34','#fff3ce','#e86555'][i])
    img=Image.open(ROOT/'species'/('%02d.png'%[1,4,3,5,2][i])).convert('RGBA')
    img=img.resize(xy((83,69)),Image.Resampling.LANCZOS)
    scene_blit(img,[327,343,340,343,354][i],[54,100,45,47,79][i],-14)
    for x,y in [(276,20),(385,88),(301,38),(43,96)]:
        sparkle(x,y,5,'#fff6cd')
    return s.sheet


def details(i):
    pic=picture(i)
    title,accent,shade,goals,tip,*_=STAGES[i]
    begin(560,560)
    swash(111,41,121,36,shade,2)
    text(110,41,'第 %02d 关'%(i+1),22,green)
    text(286,37,title,42,accent,weight=1)
    stroke([(203,65),(304,61),(367,62)],accent,1.7)
    sprig(421,65,.83,1)
    flower(417,47,.65,'#fdc249')
    shape(rag(39,92,477,208,1),'#d4ae75','#ac835c',.8)
    shape(rag(39,89,477,208,1),'#fffbeb','#dcbd88',.75)
    vignette(pic,48,96,460,195,'#775632')
    tape(73,103,89,21,16,'#f1b45dcd','check')
    tape(481,281,98,21,14,'#71a58fcc')
    swash(121,327,121,20,shade,-2)
    text(119,325,'本关心愿',21,green)
    for j,goal in enumerate(goals):
        y=363+j*43
        star(53,y,12,False)
        text(82+len(goal)*11,y,goal,22,ink,weight=.49)
        stroke([(77,y+18),(302,y+20),(486,y+17)],'#c4c5a3',.88)
    swash(283,520,458,45,'#f5dfad',-2)
    s.paw(87,519,1.04,accent)
    text(309,519,tip,20,brown)
    place(*PAGE[i])


def report():
    begin(1080,540)
    paper(33,24,1015,478,4,'#588d75')
    paper(24,34,1027,470,-7,'#fff4d9',fold=True)
    tape(122,33,110,24,12,'#e6aa55cb','check')
    tape(957,32,101,25,-14,'#93b591db')
    for y in range(70,461,8):dot(547,y,1,'#c29c68')
    swash(315,77,220,13,'#f8d270',-5)
    text(315,62,'旅行纪念 · 过关啦',30,green,weight=.72)
    s.paw(153,65,1.15,'#bc693f')
    text(318,345,'Windbell Creek',21,rust,True,.48)
    for a in MEDALS:star(a-260,415,39,False)
    for x in (130,498):sparkle(x,409,12,'#d99042')
    text(715,413,'用时',22,brown)
    text(881,413,'秒',22,brown)
    sprout(977,463,88,.19,'#80ae77')
    flower(991,380,1.7)
    flower(961,423,1.4,'#eca743')
    tape(977,454,82,20,-8,'#e5aa76dd','check')
    place(0,700)


def extras():
    for i in range(4):
        begin(90,32)
        oval(45,16,38,13,'#fff1cc','#ac7c4c',.92)
        for j in range(3):star(24+21*j,16,9.6,j<i)
        place(0,1240+i*35)
    begin(34,34)
    star(17,17,12,True)
    place(1040,1240)
    for i in range(3):
        begin(928,89)
        paper(22,15,884,54,2)
        tape(37,39,45,14,68,'#dd9074cc')
        tape(882,50,42,13,49,'#6baa95d9','check')
        commands=[('A D','选关'),('1-5','跳转'),('B','图鉴'),('Enter','出发')] if not i else [
            ('M','选关'),('R','重玩'),('B','图鉴'),('Enter','下一关' if i==1 else '回到地图')]
        for j,(cmd,msg) in enumerate(commands):
            x=112+194*j
            if j==3:swash(759,42,223,37,'#fcdb89',-2)
            key(x,42,74 if j==3 else 58,cmd,'#f7ab4a' if j==3 else '#a9d5ba')
            text(x+94,41,msg,21,green)
        place(100,1240+95*i)
    for i,(name,accent,shade,goals,tip,verb,k,cmd) in enumerate(STAGES):
        begin(365,120)
        paper(16,16,326,85,4,shade)
        paper(12,18,335,90,-4,'#fff5d5',ruling=25,fold=True)
        tape(43,18,54,15,15,'#eba850da','check')
        oval(55,60,25,25,accent)
        text(55,60,'0'+str(i+1),23,'#fff0c5',True,.72)
        swash(149,52,103,10,shade)
        text(150,43,name,24,green,weight=.69)
        text(99+9*len(verb),82,verb,18,brown)
        text(290,61,'/ '+str([3,2,2,2,3][i]),26,brown,True,.65)
        place(365*i,1690)
        begin(1380,76)
        paper(13,11,1354,47,3)
        tape(23,27,43,13,56,'#75b594da')
        tape(1356,33,51,15,62,'#efa35bda','check')
        for j,(x,w,c,label) in enumerate([(90,68,'WASD','移动'),(249,56,'Shift','奔跑'),(384,46,'Ctrl','潜行'),
                                  (533,59,k,cmd),(830,36,'Q','专注'),(964,34,'M','选关'),(1095,34,'B','图鉴'),(1224,34,'R','重玩')]):
            key(x,34,w,c,'#f7c970' if j==3 else '#b1d9c4')
            text(x+w/2+9+len(label)*9,35,label,18,ink)
        flower(1324,35,1.12)
        place(0,1980+80*i)
    # Instinct.z codes 1..12, with the golden catch windows on the last row.
    for i,msg in enumerate(['藏在草丛里','连跳！按住空格','空中再按空格可伸爪','惊飞了，稍等片刻',
                            '正在采蜜，轻步靠近','绕到背后，再朝花圃跑','蝴蝶飞进花圃了！','它发现你了！',
                            '轻按空格拍蝶','松开空格飞扑','已潜行接近','现在按空格伸爪！']):
        begin(335,55)
        danger=i in (3,5,7)
        gold=i in (8,9,11)
        tint='#ffdc83' if gold else '#d2edbf' if i==10 else '#ffe3c6' if danger else '#fff3cc'
        paper(14,6,292,37,1,tint)
        text(162,24,msg,21 if gold else 20,'#693612' if gold else rust if danger else green)
        if gold:
            oval(36,25,11,11,'#ffefb5','#c48a20',2)
            s.paw(36,25,.59,'#9c5321')
            sparkle(275,29,4,'#b76524')
        elif i==10:
            stroke([(25,24),(32,31),(46,17)],green,3)
        else:
            s.paw(35,26,.76,'#ca673c')
        sparkle(285,24,6,'#d07944')
        place(i%4*335,1810+55*(i//4))
    begin(380,106)
    paper(40,25,297,54,-4)
    swash(188,62,175,13,'#ffcd50',-4)
    text(190,47,'完美捕获！',30,rust,weight=.8)
    for x,y in [(83,46),(299,52),(310,37),(69,60)]:sparkle(x,y,10,'#ef961f')
    tape(53,34,52,15,29,'#7fb397dc')
    place(1380,1810)
    begin(230,60)
    paper(12,7,208,36,-2)
    key(38,25,27,'Q')
    text(77,25,'专注',17,green)
    swash(157,21,103,13,'#c7c7a5')
    place(1780,1920)
    for i in range(2):
        begin(105,20)
        swash(52,10,102,13,'#e6a03f' if i else '#438a7c')
        stroke([(3,7),(63,7),(101,6)],'#ffe3a4' if i else '#87d5ad',1.7)
        place(2015,1920+i*20)


def main():
    rng.seed(471518)
    journal()
    for i in range(5):
        details(i)
    report()
    extras()
    # Restrained flecks turn the flat washes into the same paper as the album.
    pixels=np.asarray(atlas).copy()
    grain=np.random.default_rng(606)
    for y in range(0,4096,128):
        chunk=pixels[y:y+128,:,:3]
        chunk[:]=np.clip(chunk.astype('int16')+grain.normal(0,2.45,(128,4096,1)),0,255)
    Image.fromarray(pixels).save(ROOT/'T_ChapterUI.png')


if __name__=='__main__':
    atlas=Image.new('RGBA',(4096,4096))
    main()
