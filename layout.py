"""Produce individual UI textures and a shared timeline. Each player evaluates its own layers."""
from PIL import Image, ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import json, math
from shots import shots
layers=[]
out=Path("public")
ink='#112825'; soft='#56726C'; teal='#087563'; mint='#A7F4CD'; white='#FFFEFA'; accent='#FFD488'
def init(w,h,bg=None,r=34):
 global im,d,W,H
 W,H=w,h
 im=Image.new('RGBA',((w+60)*2,(h+60)*2))
 d=ImageDraw.Draw(im)
 if bg:
    rect(0,8,w,h,(0,12,12,85),r)
    im=im.filter(ImageFilter.GaussianBlur(19))
    d=ImageDraw.Draw(im)
    rect(0,0,w,h,bg,r)
def pt(x,y): return ((x+30)*2,(y+30)*2)
def rect(x,y,w,h,c,r=0):
 d.rounded_rectangle([pt(x,y),pt(x+w,y+h)],r*2,fill=c)
def line(points,c,w):
 d.line([pt(*p) for p in points],fill=c,width=w*2,joint='curve')
def circ(x,y,r,c,stroke=None,w=2):
 d.ellipse([pt(x-r,y-r),pt(x+r,y+r)],fill=c,outline=stroke,width=2*w)
def label(x,y,s,size,col=ink,weight='Semibold',center=False):
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+weight+'.ttf',size*2)
 assert font.getlength(s)/2 <= (2*min(x,W-x) if center else W-x)+3,(s,x,W)
 d.text(pt(x,y),s,font=font,fill=col,anchor='mm' if center else 'lm')
def check(x,y,c=white):
 line([(x-12,y),(x-3,y+9),(x+14,y-10)],c,5)
def save(name):
 im.resize((W+60,H+60),Image.Resampling.LANCZOS).save(out/(name+'.png'))
def key(t,x,y,z=1,a=1,e='out'):
 return dict(frame=t,x=x,y=y,scale=z,opacity=a,ease=e)
def add(asset,start,end,keys,fi=0,fo=0):
 layers.append(dict(src=asset,start=start,end=end,keys=keys,fadeIn=fi,fadeOut=fo))
def put(name,s,e,x,y,entry=10,exit=0,z=.94,dy=32):
 save(name)
 cx,cy=x+W/2,y+H/2
 keys=[key(0,cx,cy)]
 if entry: keys=[key(0,cx,cy+dy,z),key(entry,cx,cy)]
 add(name,s,e,keys,min(5,entry),exit)
def ripple(x,y,t,c):
 init(132,132);circ(66,66,59,None,c,5);circ(66,66,22,c)
 name='tap'+str(t);save(name)
 add(name,t,t+16,[key(0,x,y,.26),key(15,x,y,1.12,0)])
def phone(x,y,c):
 # Receiver silhouette with squared cushions
 d.arc([pt(x-22,y-27),pt(x+32,y+22)],93,177,fill=c,width=18)
 line([(x-19,y-5),(x-15,y-17),(x-7,y-10),(x-13,y-3)],c,10)
 line([(x+2,y+18),(x+11,y+9),(x+20,y+16),(x+9,y+22)],c,10)
def avatar(x,y):
 circ(x,y,43,accent); label(x,y,'M',40,ink,'Bold',True)
for s,e,*_ in shots:add('film',s,e,[key(0,960,540)])
# Two strong haptic bursts around the caller avatar
init(636,180,ink,56);avatar(84,90)
label(156,61,'Incoming call',30,mint);label(156,114,'Maya',51,white,'Bold')
circ(460,90,44,'#EC6658');line([(440,95),(450,86),(469,86),(480,95)],white,9)
circ(564,90,44,'#179A6F');phone(564,90,white)
save('incoming')
keys=[key(0,391,350,.9),key(9,391,290)]
for t in (13,42,71):
 for j,v in enumerate([-6,6,-5,4,0]):keys.append(key(t+2*j,391+v,290))
add('incoming',56,146,keys,5,3)
for t in (67,96,125):
 init(160,160);circ(80,80,72,None,accent,4);save('pulse')
 add('pulse',t,t+20,[key(0,157,290,.62),key(19,157,290,1,0)])
init(606,148,ink);avatar(80,74)
label(151,46,'Missed call',31,'#FFA092','Bold')
label(151,98,'Maya',44,white,'Bold')
put('missed',145,204,73,200,8,6)
init(606,94,white);circ(55,47,24,teal);check(55,47)
label(104,47,'Auto-reply sent',35,teal,'Bold')
put('sent',171,204,73,358,9,6)
# Thread on the customer's side
X=1110
def head():
 init(712,112,ink);circ(62,56,34,mint)
 line([(44,60),(62,42),(80,60)],ink,6);rect(52,59,20,12,ink,2)
 label(122,55,'Eli’s Carpentry',39,white,'Bold')
 for x in (618,638,658):circ(x,56,4,white)
head();put('chat',204,414,X,177,10,5)
init(664,230,white)
label(36,46,'AUTO-REPLY',24,teal,'Bold')
label(36,106,'Sorry I missed your call.',41)
label(36,165,'What needs fixing?',41)
put('auto',215,414,X,302,11,5)
for k in range(3):
 init(18,18);circ(9,9,9,mint);save('dot')
 add('dot',276,308,[key(f,1671+32*k,600+9*math.sin(f*.32-k*1.6)) for f in range(0,32,2)],4,4)
init(166,84,teal);save('typing')
layers.insert(len(layers)-3,dict(src='typing',start=274,end=308,keys=[key(0,1712,610,.8),key(7,1712,600)],fadeIn=4,fadeOut=4))
init(628,198,teal);label(35,50,'My pantry door won’t',39,white)
label(35,104,'close. Free tomorrow?',39,white)
label(456,157,'Delivered',23,mint)
put('response',307,414,X+84,551,11,5)
# Schedule sheet
head();put('head',467,653,X,117,9,5)
init(712,612,white,36)
label(44,62,'Pantry door repair',48,ink,'Bold')
label(44,130,'Tomorrow, May 12',34,soft)
rect(42,180,628,2,'#D9E5E1')
label(44,238,'Choose a visit time',34)
for i,t in enumerate(['9:00 AM','11:30 AM','2:00 PM']):
 x=44+212*i;rect(x,292,198,90,'#E6EFEB',22);label(x+99,337,t,32,teal,'Bold',True)
rect(44,446,622,108,'#E6EFEB',26);label(355,500,'Select a time',36,soft,'Bold',True)
put('times',474,606,X,244,12,5)
init(198,90,teal,22);label(99,45,'2:00 PM',32,white,'Bold',True)
put('choice',519,606,X+468,536,6,5,.86,0)
ripple(X+565,581,516,teal)
init(622,108,ink,26);label(311,54,'Book 2:00 PM',39,mint,'Bold',True);save('book')
add('book',524,605,[key(0,X+355,744,.97),key(6,X+355,744),key(63,X+355,744),key(67,X+355,744,.96),key(72,X+355,744)],4,4)
ripple(X+459,742,588,mint)
init(712,436,white);circ(356,92,49,teal)
label(356,192,'You’re booked',51,ink,'Bold',True)
label(356,284,'Tue, May 12  ·  2:00 PM',39,teal,'Bold',True)
label(356,351,'Pantry door repair',34,soft,'Semibold',True)
put('confirmation',604,653,X,244,10,4)
init(80,80);check(40,40);put('tick',611,653,X+316,296,6,4,.2,0)
# Worker sees tomorrow's schedule populate
X=1164
init(696,618,white)
rect(0,0,696,147,ink,34);rect(0,105,696,42,ink)
label(40,44,'WORK CALENDAR',25,mint,'Bold')
label(40,97,'Tuesday, May 12',43,white,'Bold')
for j in range(4):
 y=204+120*j
 label(34,y,['1 PM','2 PM','3 PM','4 PM'][j],29,soft)
 rect(146,y,510,2,'#D4E1DC')
put('schedule',663,856,X,191,12,9)
init(505,115,mint,18);rect(0,0,10,115,teal,5)
label(30,35,'Maya  ·  2:00 PM',33,ink,'Bold')
label(30,80,'Pantry door repair',29,ink)
save('event')
add('event',694,856,[key(0,X+399,455,.72),key(13,X+399,575,1.03),key(19,X+399,575)],5,9)
init(470,87,teal,43);circ(54,43,23,white);check(54,43,teal)
label(104,43,'New booking',36,white,'Bold')
put('new',723,856,X+112,831,9,9)
timeline=dict(width=1920,height=1080,fps=30,frames=900,layers=layers)
Path('timeline.json').write_text(json.dumps(timeline,indent=2))
