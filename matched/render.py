import json,subprocess as sp,sys
from pathlib import Path
engine,dest=sys.argv[1:]
assert engine in ['Ridge','Remotion']
s=json.load(open('timeline.json'))
transport=(['-f','rawvideo','-pix_fmt','bgra','-s',f"{s['width']}x{s['height']}"] if engine=='Ridge'
 else ['-f','image2pipe','-vcodec','png'])
args=['ffmpeg','-nostdin','-n','-v','error','-threads','2',*transport,'-framerate','30','-i','pipe:0']
if s['events']:args+=['-i','public/events.wav','-c:a','aac','-b:a','128k','-ar','48000']
else:args+=['-an']
args+=['-filter_threads','2','-vf','format=bgra,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_range','tv','-c:v','libx264','-preset','veryfast','-threads','4','-crf','19','-maxrate','4350k','-bufsize','5200k','-pix_fmt','yuv420p','-movflags','+faststart',dest]
p=sp.Popen([sys.executable,'ridge.py'] if engine=='Ridge' else ['node','run.cjs'],stdout=sp.PIPE)
q=sp.Popen(args,stdin=p.stdout)
p.stdout.close()
rc=p.wait(),q.wait()
if rc!=(0,0):raise RuntimeError(rc)
