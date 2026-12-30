"""Watercolor field journal. Run after generating the six shared species drawings."""
from pathlib import Path
from math import cos, sin, pi, atan2, exp
from PIL import Image, ImageFilter
import scoreboard as s
from scoreboard import (text, shape, stroke, dot, oval, paper, tape, swash, key, sparkle,
                        flower, green, rust, ink, brown, cream, S, rng, begin, rag)

ROOT = Path(__file__).resolve().parent
FAUNA = [
    ('薄荷粉蝶', '钟楼花径', 1, '#247e75', '#abe2c3', '#7cb398',
     '它爱绕着小花打转，飞得很低。', '贴地慢绕', '按住 Ctrl 潜行，靠近后轻按空格。'),
    ('蜜橘斑蝶', '西岸草坡', 2, '#ad5229', '#ffd89a', '#e29b4d',
     '顺着草浪起伏，忽高忽低。', '波浪飞行', '等它飞到低点，从草坡蓄力起跳。'),
    ('晴空闪蝶', '苔石花丛', 3, '#236899', '#aedaec', '#70a8cc',
     '在苔石上方，反复画出横着的 8 字。', '交叉绕飞', '跳上苔石，瞄准两条路线的交点。'),
    ('蔷薇凤蝶', '野餐地', 3, '#a64c5e', '#f5bdc7', '#cf7291',
     '在栅栏边来回飞，转身前总要歇一歇。', '悬停折返', '站上木栅栏，等它停顿时扑过去。'),
    ('暮紫眼蝶', '钟楼瓦脊', 4, '#75548b', '#d9c3e5', '#9472a6',
     '绕着钟楼盘旋，翅上的金斑忽明忽暗。', '螺旋升降', '从苔石跳上瓦檐，趁它下旋时起跳。'),
    ('金羽燕蝶', '邮局屋顶', 5, '#955815', '#f6d789', '#d5a441',
     '急掠过屋顶后，它会展开双尾滑翔。', '急掠滑翔', '借邮筒登上屋脊，预判滑翔的方向。')
]
RESIZE = Image.Resampling.LANCZOS


def place(atlas, x, y, width, height):
    atlas.alpha_composite(s.sheet.resize((width, height), RESIZE), (x, y))


def dashed(points, color, width=1.5, n=2):
    for i in range(0, len(points)-1, 2*n):
        stroke(points[i:i+n+1], color, width)


def star(x, y, r, full=True):
    pts = [(x+sin(i*pi/5)*r*(.51 if i%2 else 1),
            y-cos(i*pi/5)*r*(.51 if i%2 else 1)) for i in range(10)]
    shape(pts, '#f5ab34' if full else '#faebc4', '#895931' if full else '#bba67a', 1.3)
    if full:
        stroke([(x-3,y+1),(x,y-5),(x+1,y-2)],'#ffe188',1.6)


def sprout(x, y, length, angle, col, scale=1):
    """Tapered branch with paired ink-veined oval leaves."""
    def pos(t, h):
        return x+length*(sin(angle)*t+cos(angle)*h), y-length*(cos(angle)*t-sin(angle)*h)
    stroke([pos(i/20, .032*sin(pi*i/20)) for i in range(21)], '#547151', 1.65)
    for i in range(7):
        t, d = .15+i*.125, (-1)**i
        p = pos(t, .032*sin(pi*t))
        q = pos(t+.13, .13*d+.032*sin(pi*t))
        a = atan2(q[1]-p[1],q[0]-p[0])*180/pi
        oval(*q, length*.134, 6*scale, col if i%3 else '#82a478', angle=a)
        stroke([p,q], '#627f51', 1.05)


def book():
    rng.seed(5718)
    begin(1600, 900)
    # Rounded leather cover, folio edges, page ribbon and cloth tabs.
    s.d.rounded_rectangle(s.xy((168,136,1432,788)), radius=26*S, fill='#372118bc')
    s.sheet = s.sheet.filter(ImageFilter.GaussianBlur(9*S))
    s.d=s.ImageDraw.Draw(s.sheet)
    for gap, col in [(0,'#713f2c'),(4,'#b7683e'),(11,'#824327')]:
        s.d.rounded_rectangle(s.xy((170+gap,125+gap,1430-gap,775-gap)), radius=21*S, fill=col)
    for y in [133, 767]:
        dashed([(195+i*2.5,y) for i in range(487)], '#ebbf83', 1.2)
    for x in [178, 1422]:
        dashed([(x,150+i*2.5) for i in range(242)], '#ebbf83', 1.2)
    for i, col in enumerate(['#aa8051','#cb995e','#faf0c9','#ddba8c','#f4dba2','#dfc292']):
        shape([(190+i,144+i), (1410-i,144+i), (1410-i,759-i), (190+i,759-i)],col)
    for i in range(6):
        y = 190+85*i
        s.d.rounded_rectangle(s.xy((1360,y,1445,y+65)),radius=10*S,fill=FAUNA[i][3])
        s.d.rounded_rectangle(s.xy((1362,y+2,1443,y+62)),radius=9*S,fill=FAUNA[i][5])
        text(1422,y+31,'0'+str(i+1),17,'#fff8da',True,.7)
    # Folded ivory leaves, foxing, soft blue ruling and fine paper fibres.
    for x in [200,800]:
        shape(rag(x,150,600,600,0), '#fff3d6', '#d7bd91', .75)
    for i in range(13750):
        x,y=rng.uniform(204,1394),rng.uniform(154,745)
        stroke([(x,y),(x+rng.uniform(.7,3.8),y+rng.uniform(-.4,.4))],
               rng.choice(['#f8e6c4','#f2dfbe','#fffadf']),rng.uniform(.35,.9))
    for x in range(228,795,20):
        for y in range(175,740,20):
            dot(x,y,.7,'#dacfb0')
    for y in range(221,739,34):
        stroke([(823,y), (1125,y+.5), (1398,y)],'#d9dac0',.95)
    stroke([(854,151),(855,748)],'#ecb69b',1.05)
    for x in range(-37,38):
        q=exp(-abs(x)*.079)
        col=tuple(round(a*(1-q)+b*q) for a,b in zip((255,243,214),(166,129,90)))
        stroke([(800+x,150),(800+x,750)],col,1.1)
    for y in range(185,744,47):
        for x in (791,809):
            dot(x,y,3.2,'#765a41')
        stroke([(791,y),(799,y+1.5),(809,y)],'#f0d099',2.8)
        stroke([(791,y-1),(809,y-1)],cream,1)
    # Specimen mounting field. Small pencilled ticks, corner flourishes and flowers.
    swash(505,224,163,11,'#f5d47f',-3)
    text(505,209,'扑 蝶 图 鉴',31,green,weight=.63)
    for x, side in [(391,-1),(619,1)]:
        stroke([(x,212),(x+side*51,210)],brown,1)
        for i in range(3):
            oval(x+side*(9+i*12),206,3,7,'#96ac77',angle=-side*45)
        flower(x+side*58,209,1.05)
    for d in [-1,1]:
        for v in [-1,1]:
            x,y=505+d*238,439+v*182
            stroke([(x-d*25,y),(x,y),(x,y-v*24)],'#ae8154',1.4)
            sparkle(x-d*12,y-v*12,4,'#ad7646')
    for dx,dy,sz in [(208,-121,7),(-159,-148,5),(-208,26,6),(181,88,8)]:
        sparkle(505+dx,430+dy,sz,'#dca63e')
    tape(235,157,113,26,19,'#79b3a0da','check')
    tape(1369,157,106,22,-20,'#de9755d4')
    tape(1334,733,92,21,6,'#7fb6acc4','check')
    sprout(248,701,134,-.12,'#82a67e')
    sprout(250,700,105,.54,'#629680')
    sprout(249,710,84,.94,'#9eb16a')
    for x,y,k,c in [(238,585,1.6,'#eaa35c'),(299,607,1.9,'#dc7952'),(315,656,1.5,'#fff8ed'),(276,675,1.3,'#d5734c')]:
        flower(x,y,k,c)
    sprout(718,701,95,.36,'#739573')
    sprout(720,707,79,-.56,'#a0b575')
    flower(678,639,1.6,'#e9926a')
    flower(751,610,1.15,'#f5b647')
    tape(281,697,94,24,-12,'#e7b157c6')
    tape(705,700,88,20,7,'#cf9769c7','check')
    s.paw(876,706,1.3,'#ba8559')
    text(952,706,'风铃溪手记',18,brown)
    # Footer controls are outside the moving page.
    s.sheet.crop(s.xy((80,90,1520,810))).resize((2048,1024),RESIZE).save(ROOT/'T_AlbumBook.png')


def route(index, color):
    # Map the six in-game flight types into a pencilled elevation sketch.
    def point(t):
        a=t*2*pi
        if index==0:
            return 316+134*cos(a),303+24*sin(a)
        if index==1:
            return 161+t*309,295+31*sin(2*a-.7)
        if index==2:
            return 317+138*cos(a),294+31*sin(2*a)
        if index==3:
            return 161+305*sin(t*pi),290+27*(2*t-1)+7*cos(2*a)
        if index==4:
            return 311+132*sin(2.3*a),253+72*t+16*cos(2.3*a)
        return 162+313*t, 260+41*min(1,t/.27)+11*min(1,t/.6)+4*sin(a)
    q=[point(n/160) for n in range(161)]
    dashed(q,color,2.15,2)
    ix=[60,78,40,65,70,88][index]
    x,y=q[ix]
    d=atan2(y-q[ix-1][1],x-q[ix-1][0])
    shape([(x+12*cos(d),y+12*sin(d)),(x+8*cos(d+2.3),y+8*sin(d+2.3)),
           (x+8*cos(d-2.3),y+8*sin(d-2.3))],color)
    s.butterfly(*q[119],.86,index)
    if index==3:
        for i in range(7):
            a=2*pi*i/7
            dot(466+13*cos(a),297+13*sin(a),1.4,color)


def notes_page(index):
    name, habitat, stars, color, shade, accent, habit, movement, clue = FAUNA[index]
    begin(544,572)
    swash(150,69,187,15,shade,-3)
    text(150,48,name,40,color,weight=.78)
    text(331,51,'难度',19,brown)
    for n in range(5):
        star(373+n*28,51,12,n<stars)
    for y, label in [(115,'栖息地'),(181,'习性'),(429,'捕获提示')]:
        swash(96,y,101,30,shade,1)
        text(96,y,label,21,green,weight=.5)
    text(169+len(habitat)*11,115,habitat,22,ink)
    # Two ruled lines keep longer CJK words away from the edge of the page.
    text(56+len(habit)*11,220,habit,22,ink)
    paper(40,249,461,121,-5,'#fffbe5')
    for x in range(56,495,16):
        stroke([(x,252),(x,363)],'#d7e1d3',.75)
    for y in range(260,361,16):
        stroke([(44,y),(498,y-2)],'#d7e1d3',.75)
    tape(74,250,76,18,9,'#80b2a6cb','check')
    tape(479,358,49,16,24,'#db9674cd')
    text(100,294,'飞行轨迹',18,brown)
    text(100,321,movement,18,color)
    route(index,color)
    text(56+len(clue)*11,473,clue,22,ink,weight=.48)
    stroke([(55,497),(233,493),(355,494)],accent,1.45)
    text(274,545,'%02d / 06'%(index+1),21,brown,True,.56)


def chip(index, found):
    name, habitat, stars, color, shade, accent, habit, movement, clue = FAUNA[index]
    begin(224,52)
    paper(8,6,204,35,1)
    swash(148,31,98,8,shade,-2)
    dot(26,24,8,accent)
    text(64,24,'新收录' if found else '目标',17,rust if found else brown)
    text(149,23,name,21,color,weight=.54)


def caption(index):
    name, habitat, stars, color, shade, accent, habit, movement, clue = FAUNA[index]
    begin(224,100)
    for j, found in enumerate([True,False]):
        y=25+j*50
        swash(112,y,208,34,shade if found else '#ecdcbd',-1)
        text(64,y,'No. %02d'%(index+1),20,brown,True,.6)
        stroke([(110,y-9),(107,y+10)],brown,1.1)
        text(158,y,'已收录' if found else '待发现',21,green if found else rust,weight=.5)


def footer(locked):
    begin(780,66)
    paper(9,7,758,44,1)
    tape(25,24,36,14,58,'#81b49ec4')
    tape(749,34,39,14,59,'#eaaa55d4','check')
    for x,cmd,label in [(72,'A','上一页'),(233,'D','下一页'),(411,'空格','重播贴纸'),(610,'B','收起图鉴')]:
        if cmd=='空格' and locked:
            swash(466,29,169,17,'#f9dca4')
            text(466,29,'捕获后解锁贴纸',19,brown)
        else:
            key(x,29,51 if cmd=='空格' else 33,cmd,'#f9d287' if cmd=='B' else '#b8dcca')
            text(x+80 if cmd=='空格' else x+65,29,label,19,green)


def notes():
    atlas=Image.new('RGBA',(2048,2048))
    for i in range(6):
        rng.seed(128+i)
        notes_page(i)
        place(atlas,i%3*680,i//3*715,680,715)
        for j in range(2):
            chip(i,j==1)
            place(atlas,i*336,1430+78*j,336,78)
        caption(i)
        place(atlas,i*336,1592,336,150)
    for j in range(2):
        footer(j==1)
        place(atlas,0,1750+j*99,1170,99)
    begin(144,74)
    paper(11,10,120,48,2,'#ffdf9b')
    key(44,34,34,'B')
    text(92,34,'图鉴',21,green)
    tape(118,14,37,12,-23,'#83b4a4d4')
    place(atlas,1180,1750,216,111)
    begin(96,96)
    oval(48,48,37,37,'#f4e6be',brown,2,-8)
    text(47,47,'?',58,brown,True,.9)
    place(atlas,1410,1750,144,144)
    begin(70,70)
    shape([(52,35),(13,61),(13,9)],'#fff5d7',brown,2.4)
    place(atlas,1580,1750,105,105)
    atlas.save(ROOT/'T_AlbumNotes.png')


def specimens():
    atlas=Image.new('RGBA',(2048,2048))
    for index in range(6):
        pic=Image.open(ROOT/'species'/('%02d.png'%(index+1))).convert('RGBA')
        assert pic.size==(768,640)
        # Printed paper border around the actual in-game artwork.
        mask=pic.getchannel('A').filter(ImageFilter.MaxFilter(17))
        sticker=Image.new('RGBA',pic.size,'#fff8d9')
        sticker.putalpha(mask)
        sticker.alpha_composite(pic)
        atlas.alpha_composite(sticker.resize((672,560),RESIZE),(index%3*672,index//3*560))
    atlas.save(ROOT/'T_AlbumSpecies.png')


if __name__=='__main__':
    book()
    notes()
    specimens()

