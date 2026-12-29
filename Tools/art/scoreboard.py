"""Draw the game's own UI glyphs at 2x and pack the states for the UE HUD."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
canvas=Image.new('RGBA',(2048,2048))
d=ImageDraw.Draw(canvas)
ink='#163e41'
light='#fff4cf'
gold='#ffc65b'
mint='#84ead2'
def rect(x,y,w,h,r,col):
    d.rounded_rectangle([2*x,2*y,2*(x+w),2*(y+h)],2*r,fill=col)
def label(x,y,text,size,fill,align='mm'):
    f=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size*2)
    d.text((2*x,2*y),text,fill=fill,font=f,anchor=align)
def panel(x,y,w,h,accent):
    rect(x+2,y+5,w,h,22,'#27212476')
    rect(x,y,w,h,22,'#183638')
    rect(x+2,y+2,w-4,h-4,20,accent)
    rect(x+4,y+4,w-8,h-8,19,ink)
def mark(x,y,s,on):
    for a in [-1,1]:
        def point(i,j):return 2*(x+i*s*a),2*(y+j*s)
        d.polygon([point(*p) for p in [(0,-2),(6,-10),(15,-13),(16,-6),(11,1),(4,3),(0,2)]],fill=gold if on else '#5e8380')
        d.polygon([point(*p) for p in [(1,3),(9,1),(12,6),(8,12),(4,12)]],fill='#ff9060' if on else '#496e6e')
        d.line([point(0,-2),point(4,-11)],fill=light if on else '#8ba9a2',width=2)
    rect(x-1.5*s,y-5*s,3*s,13*s,2,light if on else '#91a9a3')
def key(x,y,w,text):
    rect(x,y,w,30,7,light)
    label(x+w/2,y+14,text,16,ink)
for i in range(7):
    y=i*87+3
    panel(3,y,307,73,gold)
    label(24,y+21,'扑 蝶 小 径',17,light,'lm')
    label(284,y+21,str(i)+' / 6',20,gold,'rm')
    for k in range(6):mark(41+k*46,y+49,.87,k<i)
for i,msg in enumerate(['顺着箭头寻找蝴蝶','轻按空格，伸爪拍蝶','扑到了！继续追下一只','扑空了，等蝴蝶飞低','从木桥过河','方向键瞄准，松开飞扑','撞晕了，稍等一下','惊飞了！放慢脚步','轻步靠近，或蓄力飞扑','飞扑中','伸爪！','先跳上爪印树桩','瞄准下一级爪印','从这里蓄力，空中扑蝶','太高了，先跳低一级','松开空格，跳上树桩','按住空格，瞄准高处']):
    x,y=(333,4+i*70) if i<5 else (681,84+(i-5)*70)
    panel(x,y,336,56,'#ff9363' if i in (6,7,14) else gold if i in (1,2,5,13,15) else mint)
    mark(x+32,y+28,.81,True)
    label(x+185,y+26,msg,20,light)
panel(6,954,984,57,mint)
for x,w,k,l in [(27,79,'WASD','走动'),(167,73,'Shift','跑步'),(300,68,'Ctrl','潜行'),(430,87,'空格','轻按拍蝶 · 按住蓄力，松开飞扑'),(796,45,'R','重开'),(893,38,'C','近景')]:
    key(x,967,w,k)
    label(x+w+9,981,l,16,light,'lm')
panel(4,634,510,244,gold)
for i in range(6):mark(129+i*51,680,1.04,True)
label(259,744,'六只蝴蝶都找到了！',34,light)
label(259,792,'风 铃 溪  ·  扑 蝶 达 人',20,mint)
key(164,824,44,'R')
label(281,838,'再玩一回',21,light)
for j in range(10):
    label(18+33*j,931,str(j),30,light)
panel(713,10,224,57,mint)
label(772,37,'用时',18,light)
label(907,37,'秒',17,light)
canvas.save(Path(__file__).with_name('T_TrailUI.png'))
