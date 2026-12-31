import json,sys,ctypes as C
from PIL import Image
from native import Renderer,flush,bind,P
dirty=bind('cairo_surface_mark_dirty',None,P)
scene=json.load(open('timeline.json'))
buf=C.create_string_buffer(1920*1080*4)
def asset(l):
 if l['src']=='film':return (1920,1080,buf)
 im=Image.open('public/'+l['src']+'.png').convert('RGBa')
 return (*im.size,im.tobytes('raw','BGRa'))
r=Renderer(scene,[asset(l) for l in scene['layers']])
def frame(n):
 for i,l in enumerate(scene['layers']):
  if l['src']=='film' and l['start']<=n<l['end']:
   surf=r.ids[i]
   with Image.open("public/%s/%s.jpg"%(l['start'],n-l['start'])) as im:
    raw=im.convert('RGBA').tobytes('raw','BGRA')
    assert len(raw)==len(buf)
    flush(surf)
    C.memmove(buf,raw,len(buf))
    dirty(surf)
   break
 return r.frame(n)
if len(sys.argv)>1:
 sheet=Image.new('RGB',(1440,1620))
 for j,n in enumerate([34,76,130,189,239,294,353,445,509,551,591,630,684,715,787,807,842,890]):
    im=Image.frombytes('RGB',(1920,1080),frame(n).raw,'raw','BGRX')
    sheet.paste(im.resize((480,270)),(j%3*480,j//3*270))
 sheet.save('review/test.jpg',quality=92)
else:
 for n in range(900):sys.stdout.buffer.write(frame(n))
r.close()
