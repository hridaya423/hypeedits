import json,sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
ids=sys.argv[2:];out=sys.argv[1]
def get(i):
    p=f"raw/thumbs/{i}.jpg"
    for n in ("360-0","720-0","360-1","720-1","720-2","720-3","720-4","360-3","360-2","360-5","720-5"):
        r=subprocess.run(['curl','-sf','-m','20','-A','footage-research','-o',p,f"https://assets.mixkit.co/videos/{i}/{i}-thumb-{n}.jpg"])
        if r.returncode==0: return p
os.makedirs('raw/thumbs',exist_ok=True)
with ThreadPoolExecutor(4) as ex: ps=list(ex.map(get,ids))
os.makedirs('raw/tile',exist_ok=True)
k=0
for i,p in zip(ids,ps):
    if not p: print("nothumb",i);continue
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-vf',f"scale=320:180:force_original_aspect_ratio=increase,crop=320:180,drawtext=text='{i}':fontsize=22:fontcolor=yellow:box=1:boxcolor=black:x=4:y=4",'-frames:v','1',f'raw/tile/{k:03d}.jpg']);k+=1
subprocess.run(['ffmpeg','-v','error','-y','-i','raw/tile/%03d.jpg','-vf',f'tile=5x{(k+4)//5}','-frames:v','1',out])
import shutil;shutil.rmtree('raw/tile')
