# Track, timeline interval, source clip, source in (seconds), fixed crop window on the master.
shots=[
 (0,54,6790012,8.40,0,0,1920),
 (54,144,6790010,0,0,0,1920),
 (144,204,6790010,5.15,384,0,1536),
 (204,300,946147,1.2,240,54,1680),
 (300,414,946147,4.4,432,36,1440),
 (414,467,6790010,11.3,240,180,1600),
 (467,567,946147,12.7,240,54,1680),
 (567,653,946147,17.6,432,36,1440),
 (653,725,6789901,0.25,0,0,1920),
 (725,852,6789904,12.7,512,76,1408),
 (852,900,6789901,19.0,0,0,1920)]
if __name__=='__main__':
 import subprocess as sp
 from pathlib import Path
 for start,end,clip,t,x,y,w in shots:
    d=Path('public')/str(start)
    d.mkdir(exist_ok=True)
    if len(list(d.glob("*.jpg")))==end-start:continue
    filters=f'fps=30,scale=1920:1080,crop={w}:{w*9//16}:{x}:{y},scale=1920:1080:flags=lanczos,setsar=1'
    if clip==946147:filters+=',gblur=sigma=3.5'
    sp.run(['ffmpeg','-v','error','-threads','3','-ss',str(t),'-i',f'src/{clip}.mp4','-an','-vf',filters,'-frames:v',str(end-start),'-q:v','2','-threads','3','-start_number','0',str(d/'%d.jpg')],check=True)
    assert len(list(d.glob('*.jpg')))==end-start
    print(start,clip,flush=True)
