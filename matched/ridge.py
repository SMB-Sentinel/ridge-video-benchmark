import json,sys,ctypes as C
from PIL import Image
from native import Renderer,flush,bind,P
dirty=bind('cairo_surface_mark_dirty',None,P)
s=json.load(open('timeline.json'))
w,h=s['width'],s['height']
def load(l):
 if l['src']=='film':return w,h,C.create_string_buffer(w*h*4)
 im=Image.open('public/'+l['src']+'.png').convert('RGBa')
 return (*im.size,im.tobytes('raw','BGRa'))
assets=[load(l) for l in s['layers']]
r=Renderer(s,assets)
for n in range(s['frames']):
 for i,l in enumerate(s['layers']):
  if l['src']=='film' and l['start']<=n<l['end']:
   surf=r.ids[i]
   with Image.open("public/%s/%s.jpg"%(l['start'],n-l['start'])) as im:
    raw=im.convert('RGBA').tobytes('raw','BGRA')
    assert len(raw)==w*h*4
    flush(surf)
    C.memmove(assets[i][2],raw,len(raw))
    dirty(surf)
 sys.stdout.buffer.write(r.frame(n))
r.close()
