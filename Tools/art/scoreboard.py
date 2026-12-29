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
for i,msg in enumerate(['顺着箭头寻找蝴蝶','靠近了，按空格扑蝶','扑到了！下一只在前面','这次没扑到，再试一次','过木桥，到溪流对岸']):
    x,y=333,4+i*70
    panel(x,y,336,56,gold if i in (1,2) else mint)
    mark(x+32,y+28,.81,True)
    label(x+185,y+26,msg,20,light)
panel(333,375,520,58,mint)
key(355,389,82,'WASD')
label(471,403,'移动',17,light)
key(511,389,76,'空格')
label(621,403,'扑蝶',17,light)
key(667,389,38,'R')
label(769,403,'重新开始',17,light)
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
