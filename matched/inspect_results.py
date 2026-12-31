"""Full decodes and signal checks. Run after bench.py, outside measured time."""
import subprocess as sp, numpy as np, json,csv,wave,math
from pathlib import Path
from fractions import Fraction
from statistics import mean,median
from itertools import groupby
out=Path('output')
data=Path('results')
data.mkdir(exist_ok=True)
def capture(*args):return sp.check_output(list(map(str,args)))
def table(name,rows):
 with (data/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def records(p):return list(csv.DictReader(p.open()))
def probe(path):
 return json.loads(capture('ffprobe','-v','error','-show_streams','-show_packets','-show_entries','stream=index,codec_name,width,height,pix_fmt,start_time,avg_frame_rate,time_base,duration,nb_frames,sample_rate:packet=stream_index,pts,dts,duration','-of','json',path))
def decoded(p,filters):
 return capture('ffmpeg','-v','error','-xerror','-threads','3','-i',p,'-vf',filters,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-')
def audio_check(p,tag,s):
 with wave.open(str(out/(tag+'-assets')/'events.wav')) as wav:
  pcm=np.frombuffer(wav.readframes(wav.getnframes()),'<i2').astype(float)
 audio=np.frombuffer(capture('ffmpeg','-v','error','-xerror','-i',p,'-map','0:a:0','-f','s16le','-'),'<i2').astype(float)
 assert len(audio)>=288000
 # 80x80 pixels in the middle of the 120px on/off square.
 luma=decoded(p,'crop=80:80:170:1530')
 brightness=np.frombuffer(luma,np.uint8).reshape(180,-1).mean(axis=1)
 lit=brightness>128
 starts=np.where(lit & ~np.roll(lit,1))[0]
 assert starts.tolist()==s['events'] and lit.sum()==15
 rows=[]
 for n in starts:
  target=int(n)*1600
  ref=pcm[target:target+1500]
  # Scan three frames either side for an unambiguous peak.
  block=audio[target-4800:target+4800+len(ref)]
  corr=np.correlate(block,ref,'valid')
  offset=int(corr.argmax())
  match=block[offset:offset+len(ref)]
  coefficient=float(corr[offset]/np.linalg.norm(ref)/np.linalg.norm(match))
  audible=target+offset-4800
  assert coefficient>.6
  rows.append(dict(trial=tag,visual_frame=n,visual_seconds=n/30,audio_sample=audible,audio_seconds=audible/48000,lag_samples=audible-target,lag_ms=(audible-target)/48,correlation=coefficient,decoded_samples=len(audio)))
 return rows
def stats(file,key):
 return [float(line.split(key+':')[1].split()[0]) for line in file.read_text().splitlines()]
def fidelity(left,right,name):
 log=out/(name+'.ssim')
 ps=out/(name+'.psnr')
 filters=f'[0:v]split[c][e];[1:v]split[d][f];[c][d]ssim=stats_file={log}[q];[e][f]psnr=stats_file={ps}[r]'
 sp.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',left,'-threads','2','-i',right,'-filter_complex',filters,'-map','[q]','-map','[r]','-f','null','-'],check=True)
 scores=stats(log,'All');mse=stats(ps,'mse_avg')
 assert len(scores)==len(mse)==180
 for i,(v,m) in enumerate(zip(scores,mse)):
  per_frame.append(dict(pair=name,frame=i,seconds=i/30,ssim=v,mse=m))
 return dict(pair=name,frames=len(scores),mean_ssim=mean(scores),min_ssim=min(scores),min_frame=scores.index(min(scores)),psnr_db=10*math.log10(255**2/mean(mse)) if mean(mse) else math.inf)
trials=records(out/'times.csv')
assert len(trials)==18 and len(set(row['id'] for row in trials))==18
table('trials.csv',trials)
streams=[];audio=[];pairs=[];per_frame=[];metrics=[]
for case in ['cuts','type','vertical']:
 s=json.loads((out/(case+'-scene.json')).read_text())
 group=[r for r in trials if r['workload']==case]
 assert len(set(r['input_sha256'] for r in group))==1
 for engine in ['Ridge','Remotion']:
  parts=[r for r in group if r['engine']==engine]
  assert len(parts)==3
  measures=dict(workload=case,engine=engine)
  for field in ['prep_s','render_s','total_s','prep_peak_MiB','render_peak_MiB','peak_MiB']:
   nums=[float(r[field]) for r in parts]
   measures[field]=median(nums)
   measures['min_'+field]=min(nums)
   measures['max_'+field]=max(nums)
  metrics.append(measures)
 for row in group:
  tag=row['id'];path=out/(tag+'.mp4')
  info=probe(path)
  for stream in info['streams']:
   v=stream['codec_name']=='h264'
   packets=[q for q in info['packets'] if q['stream_index']==stream['index']]
   ordered=sorted(packets,key=lambda q:q['pts'])
   scale=Fraction(stream['time_base'])
   assert all(a['pts']+a['duration']==b['pts'] for a,b in zip(ordered,ordered[1:]))
   assert all(a['dts']<b['dts'] for a,b in zip(packets,packets[1:]))
   first=ordered[0]['pts']*scale;last=ordered[-1]['pts']*scale
   end=last+ordered[-1]['duration']*scale
   assert first<=0 and end==6 and float(stream['start_time'])==0
   if v:
    assert len(ordered)==180 and stream['pix_fmt']=='yuv420p'
    assert all(q['pts']*scale==Fraction(i,30) for i,q in enumerate(ordered))
    assert (stream['width'],stream['height'])==(s['width'],s['height'])
   else:assert stream['codec_name']=='aac' and stream['sample_rate']=='48000'
   streams.append(dict(trial=tag,codec=stream['codec_name'],packets=len(packets),timescale=str(scale),first_packet_s=float(first),last_packet_s=float(last),end_s=float(end),presentation_start_s=stream['start_time'],duration_s=stream['duration'],gaps=0,duplicate_pts=0))
  if case=='vertical':audio.extend(audio_check(path,tag,s))
 for k in range(1,4):
  name=case+'-'+str(k)
  r=fidelity(out/(name+'-Ridge.mp4'),out/(name+'-Remotion.mp4'),name)
  print(r,flush=True);pairs.append(r)
 table('streams.csv',streams);table('medians.csv',metrics);table('fidelity.csv',pairs);table('frames.csv',per_frame)
 if audio:table('sync.csv',audio)
