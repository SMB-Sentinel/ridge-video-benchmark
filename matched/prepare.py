import json,sys,subprocess as sp,math,wave,random,struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
case=sys.argv[1]
assert case in ('cuts','type','vertical')
W,H=(1080,1920) if case=='vertical' else (1920,1080)
N=180
out=Path('public')
out.mkdir()
layers=[]
def key(f,x,y,z=1,a=1,e='smooth'):
 return dict(frame=f,x=x,y=y,scale=z,opacity=a,ease=e)
def layer(name,s,e,k,fi=0,fo=0):
 assert 0<=s<e<=N and k[0]['frame']==0 and k[-1]['frame']<e-s
 layers.append(dict(src=name,start=s,end=e,keys=k,fadeIn=fi,fadeOut=fo))
def clip(id,t,s,e,fi=0,x=0,push=False):
 folder=out/str(s)
 folder.mkdir()
 vf='fps=30,scale=1920:1080'
 if case=='vertical':vf+=f',crop=608:1080:{x}:0,scale=1080:1920:flags=lanczos'
 sp.run(['ffmpeg','-nostdin','-v','error','-threads','3','-ss',str(t),'-i',f'src/{id}.mp4','-an','-vf',vf+',setsar=1','-frames:v',str(e-s),'-q:v','2','-threads','3','-start_number','0',str(folder/'%d.jpg')],check=True)
 assert len(list(folder.glob('*.jpg')))==e-s
 keys=[key(0,W/2,H/2)]
 if push:keys=[key(0,W*1.5,H/2),key(18,W/2,H/2)]
 layer('film',s,e,keys,fi)
def box(name,w,h,color,r=0):
 im=Image.new('RGBA',(w,h))
 ImageDraw.Draw(im).rounded_rectangle((0,0,w-1,h-1),r,fill=color)
 im.save(out/(name+'.png'))
def text(name,words,size,fill,style='Bold'):
 font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+style+'.ttf',size)
 x,y,r,b=font.getbbox(words)
 im=Image.new('RGBA',(r-x+12,b-y+12))
 ImageDraw.Draw(im).text((6-x,6-y),words,fill,font=font)
 im.save(out/(name+'.png'))
if case=='cuts':
 clip(6790012,8.2,0,36)
 clip(6790010,.5,36,90)
 clip(946147,3,72,139,fi=17)
 clip(6789904,11.8,120,180,push=True)
elif case=='type':
 box('page',W,H,'#081C29')
 layer('page',0,N,[key(0,W/2,H/2)])
 for i,color in enumerate([(14,177,161,105),(246,115,72,115),(83,99,255,120)]):
  name=f'halo{i}'
  box(name,900,900,color,450)
  layer(name,0,N,[key(0,200+670*i,340,1,.42),key(89,700+380*i,740,1.3,.83),key(179,320+680*i,190,.84,.6)])
 text('title','SHIFT   /   04',46,'#E8FAFF')
 layer('title',0,N,[key(0,242,75),key(179,242,75)])
 text('small','WORKSHOP     •     TODAY',28,'#9CECDD')
 layer('small',0,N,[key(0,1640,75),key(179,1640,75)])
 jobs=['Measure','Cut','Plane','Join','Drill','Sand','Fit','Prime','Paint','Inspect','Pack','Dispatch']
 for i,job in enumerate(jobs):
  row,col=divmod(i,4)
  x=282+452*col;y=301+296*row
  s=i*2; end=N-(11-i)
  def fly(tag,dx,dy,lag,span,alpha=1):
   start=s+lag
   direction=(-1)**row
   last=end-start-1
   layer(f'{tag}{i}',start,end,[key(0,x+dx-direction*span,y+dy+68,.81,0,'out'),key(21,x+dx,y+dy,1,alpha),key(67,x+dx+direction*(12+lag),y+dy-13,1.04,alpha*.7),key(last-21,x+dx,y+dy,1,alpha),key(last,x+dx+direction*span,y+dy-58,.93,0)])
  box('tile'+str(i),428,272,(24,65,82,183),22);fly('tile',0,0,0,225)
  text('num'+str(i),f'{i+1:02}',151,'#B9F7FB','ExtraBold');fly('num',94,-6,2,190,.22)
  text('verb'+str(i),job,49,'#FFFFFF');fly('verb',-34,-10,4,134)
  text('time'+str(i),f'{8+i:02}:00   /   BENCH {col+1}',23,'#A7FADD');fly('time',-73,-86,7,177)
  text('state'+str(i),['READY','IN PROGRESS','QUEUED'][row],21,['#9EF4C3','#FFD395','#DFD7FF'][row]);fly('state',-88,78,9,170)
  box('bar'+str(i),75,9,'#FFBB76',4);fly('bar',100,78,12,120)
else:
 clip(6790010,4,0,68,x=970)
 clip(946147,4,56,126,fi=11,x=420)
 clip(6789904,13,114,180,fi=11,x=770)
 box('strip',920,245,(7,26,35,222),32)
 layer('strip',0,N,[key(0,540,1570)])
 box('off',120,120,'#000000')
 box('on',120,120,'#FFFFFF')
 layer('off',0,N,[key(0,210,1570)])
 ticks=[12,48,87,127,166]
 rng=random.Random(8)
 pcm=[0]*(N*1600)
 for i,n in enumerate(ticks):
  layer('on',n,n+3,[key(0,210,1570)])
  name='count'+str(i)
  text(name,f'MARK   {i+1:02}   /   05',56,'#BBFBE3')
  layer(name,n,ticks[i+1] if i<4 else N,[key(0,654,1595,.85),key(7,654,1570)],2)
  for k in range(1800):
   pcm[n*1600+k]=int(rng.uniform(-24000,24000)*math.exp(-k/290))
 with wave.open(str(out/'events.wav'),'wb') as wav:
  wav.setparams((1,2,48000,0,'NONE',''))
  wav.writeframes(struct.pack('<%dh'%len(pcm),*pcm))
Path('timeline.json').write_text(json.dumps(dict(width=W,height=H,fps=30,frames=N,layers=layers,events=ticks if case=='vertical' else []),indent=2))
