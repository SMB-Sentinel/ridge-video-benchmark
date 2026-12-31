import subprocess as sp,time,sys,json
from pathlib import Path
engine=sys.argv[1]
rem=engine=='Remotion'
assert engine in ('Ridge','Remotion')
dst=Path('review')/(engine+'.mp4')
assert not dst.exists()
cmd=['node','run.cjs'] if rem else [sys.executable,'play.py']
encoder=['ffmpeg','-v','error','-nostdin','-n']
encoder+=['-f','image2pipe','-vcodec','mjpeg'] if rem else ['-f','rawvideo','-pix_fmt','bgra','-s','1920x1080']
encoder+=['-r','30','-i','pipe:0','-an']
if rem:encoder+=['-vf','scale=in_range=full:out_range=tv,format=yuv420p,setparams=range=tv','-color_range','tv']
encoder+=['-c:v','libx264','-preset','veryfast','-threads','4','-crf','19','-maxrate','4350k','-bufsize','5200k','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)]
start=time.monotonic()
p=sp.Popen(cmd,stdout=sp.PIPE)
q=sp.Popen(encoder,stdin=p.stdout)
p.stdout.close()
assert p.wait()==0 and q.wait()==0
duration=time.monotonic()-start
print(engine,round(duration,2),'seconds',flush=True)
(Path('review')/(engine+'.time')).write_text(str(duration))
