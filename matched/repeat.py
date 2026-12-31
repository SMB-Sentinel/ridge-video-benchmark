"""Compare each repeated export to trial one within the same engine."""
import subprocess, csv, hashlib, re
from pathlib import Path
from statistics import mean
with open('results/repeat.csv','w') as f:
 w=csv.writer(f)
 w.writerow(['reference','repeat','same_bytes','mean_ssim','min_ssim','min_frame'])
 for case in ['cuts','type','vertical']:
  for engine in ['Ridge','Remotion']:
   a,b,c=[Path(f'output/{case}-{i}-{engine}.mp4') for i in range(1,4)]
   for test in (b,c):
    same=a.read_bytes()==test.read_bytes()
    if same: vals=[1.]*180
    else:
     cmd=['ffmpeg','-v','error','-xerror','-i',str(a),'-i',str(test),'-filter_complex','ssim=stats_file=-','-an','-f','null','-']
     vals=list(map(float,re.findall(r'All:([0-9.]+)', subprocess.check_output(cmd,text=True))))
    assert len(vals)==180
    w.writerow([a.name,test.name,same,mean(vals),min(vals),vals.index(min(vals)) if min(vals)<1 else ''])
