import csv,json,hashlib,subprocess as sp,sys,time,psutil,os
from pathlib import Path
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*args):
 start=time.perf_counter()
 p=sp.Popen([sys.executable,*args])
 proc=psutil.Process(p.pid)
 peak=0
 while p.poll() is None:
  try:
   rss=0
   for sub in [proc]+proc.children(recursive=True):
    try:rss+=sub.memory_info().rss
    except psutil.NoSuchProcess:pass
   peak=max(peak,rss)
  except psutil.NoSuchProcess:pass
  try:p.wait(.08)
  except sp.TimeoutExpired:pass
 elapsed=time.perf_counter()-start
 if p.returncode or not peak:raise RuntimeError(args)
 return elapsed,peak/1048576
def check(path,s):
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
 v=streams[0]
 assert len(streams)==1+bool(s['events'])
 assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['nb_frames'],v['avg_frame_rate'],float(v['duration']))==('h264',s['width'],s['height'],'yuv420p','180','30/1',6)
 if s['events']:assert streams[1]['codec_name']=='aac' and streams[1]['sample_rate']=='48000'
for item in json.load(open('rights.json'))['sources']:
 assert sha('src/'+item['file'].split('/')[-2]+'.mp4')==item['sha256']
root=Path('output')
root.mkdir(exist_ok=True)
csvfile=root/'times.csv'
done=set()
if csvfile.exists():done={r['id'] for r in csv.DictReader(csvfile.open())}
with csvfile.open('a') as f:
 writer=csv.writer(f)
 if not done:writer.writerow('id,workload,pair,engine,prep_s,render_s,total_s,prep_peak_MiB,render_peak_MiB,peak_MiB,bytes,input_sha256'.split(','))
 cases=['cuts','type','vertical']
 for k in range(3):
  for i,case in enumerate(cases[k:]+cases[:k]):
   order=['Ridge','Remotion']
   if (cases.index(case)+k)%2:order.reverse()
   for engine in order:
    tag=f'{case}-{k+1}-{engine}'
    if tag in done:continue
    print(time.strftime('%T'),tag,flush=True)
    path=root/(tag+'.mp4')
    assert not path.exists() and not Path('public').exists()
    start=time.perf_counter()
    pt,pm=run('prepare.py',case)
    rt,rm=run('render.py',engine,path)
    total=time.perf_counter()-start
    scene=json.load(open('timeline.json'))
    check(path,scene)
    hashes={str(p):sha(p) for p in [Path('timeline.json'),*sorted(Path('public').rglob('*'))] if p.is_file()}
    h=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()
    ref=root/(case+'.json')
    if not ref.exists():
     ref.write_text(json.dumps(hashes,indent=2))
     (root/(case+'-scene.json')).write_text(json.dumps(scene,indent=2))
    assert hashes==json.loads(ref.read_text())
    Path('public').rename(root/(tag+'-assets'))
    row=[tag,case,k+1,engine,pt,rt,total,pm,rm,max(pm,rm),path.stat().st_size,h]
    writer.writerow(row);f.flush()
    print('verified',*[round(x,2) for x in row[4:10]],flush=True)
