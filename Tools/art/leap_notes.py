"""Paint the in-game quick reference using the existing journal's brush kit."""
import scoreboard as s
from scoreboard import begin,paper,tape,dot,stroke,swash,flower,oval,text,paw,key,sparkle,ink,green,rust,cream,brown
from PIL import Image
from pathlib import Path

def place(x,y):
    s.atlas.alpha_composite(s.sheet.resize((s.sheet.width//2,s.sheet.height//2),Image.Resampling.LANCZOS),(x*2,y*2))

s.atlas=Image.new('RGBA',(2048,2048))
for i,(title,detail,c) in enumerate([
    ('风里的第二步','空中再按住空格，松手跳上花台。','#266960'),
    ('蹬墙接力','贴墙按住空格，瞄准对面再松手。','#23677b'),
    ('别吵醒蜜蜂','绕开蜂群，跳上右边的花台。','#ab572f')]):
    begin(492,112)
    paper(15,15,462,82,-2,ruling=34,fold=True)
    tape(56,18,62,16,13,'#86b8a1d9')
    tape(441,16,57,15,-12,'#ef9d6dd9','check')
    dot(64,56,29,c)
    text(64,55,'0'+str(i+1),25,cream,True)
    swash(195,49,168,10,'#f6cf82')
    text(195,38,title,26,green,weight=.67)
    text(376,37,'风铃溪  /  跳跃练习',15,brown)
    text(283,74,detail,21,ink)
    place(0,114*i)
for i,(label,c) in enumerate([
    ('二段跳就绪',green),('再按空格 · 二段跳',green),('落地后恢复',brown),('慢动作 · 调整方向','#227b79'),
    ('蹬墙成功','#227b79'),('贴墙！现在按空格',rust),('蜜蜂惊醒了！',rust),('被蛰了，稍后重试',rust),
    ('已到达 · 回车继续',green),('练习完成 · 回车再来',green),('蓄力中 · 松开起跳',green)]):
    begin(314,72)
    paper(11,12,289,48,1,color='#ffe6c4' if i in (6,7) else '#fff7da')
    tape(269,13,45,13,-9,'#f09b77df')
    swash(172,45,min(212,22*len(label)),10,'#ffd280' if i in (5,6,7) else '#cde4bd')
    text(174,35,label,21,c,weight=.65)
    paw(45,36,1.05,c)
    place(512,75*i)
begin(978,82)
paper(16,12,941,52,1)
tape(23,35,52,14,60,'#82bc9bda')
tape(952,41,50,14,62,'#e59760d4','check')
key(95,38,79,'WASD')
text(167,37,'移动',18)
key(240,38,62,'空格','#ffcc6c')
text(377,37,'按住瞄准 · 松开跳跃',18)
key(532,38,73,'Q / E')
text(639,37,'旋转镜头',18)
key(752,38,76,'1 2 3')
text(827,37,'选段',18)
key(885,38,30,'R')
text(926,37,'重试',18)
place(0,850)
for i,(label,c) in enumerate([('空格  蹬墙',green),('WASD  瞄准',green),('快离开！',rust),('被蛰了',rust),('到达！',green)]):
    begin(178,52)
    paper(8,7,161,35,0,color='#ffdaa4' if i in (2,3) else '#ffefac')
    text(89,24,label,19,c,weight=.66)
    place(0,355+i*57)
s.atlas.save(Path(__file__).with_name('T_Leap.png'))
