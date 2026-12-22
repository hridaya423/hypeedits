"""Refine the drop attack, rebuild the bar table, measure section loudness, copy the picks to src/, listen."""
import json,sys,subprocess,shutil,re,os,numpy as np
sys.path.insert(0,'tools'); from grid import load,env,SR
from scipy.signal import butter,sosfiltfilt
G=json.load(open('tools/grid.json')); C={c['id']:c for c in json.load(open('tools/candidates.json'))}
PICKS={'288546':'1-choir-dark-trap','182190':'2-deep-and-dark','283713':'3-monumental','340113':'4-mystical-trap','321023':'5-inverted-witch-house'}
def lufs(f,a,b):
    r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-ss',str(a),'-t',str(b-a),'-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    t=r[r.rfind('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)',t)[1]),float(re.search(r'Peak:\s+(-?[\d.]+|-inf)',t)[1])
out={}
for i,n in PICKS.items():
    x=load(i); g=G[i]; T=g['drop']; e=env(x,0,150)
    lo,hi=int((T-.1)*1000),int((T+.7)*1000); pk=e[lo:hi+400].max(); j=lo+int(np.argmax(e[lo:hi]>pk*.25)); k=j
    floor=np.percentile(e[j-200:j-20],60)
    while e[k]>max(floor*1.3,pk*.04) and j-k<60: k-=1
    drop=k/1000 if i!='340113' else T
    bar=g['bar']; off=drop%bar; m=x.mean(1); y=sosfiltfilt(butter(4,120,'lowpass',fs=SR,output='sos'),m)
    db=lambda a:10*np.log10((a**2).mean()+1e-9)
    nb=int((len(x)/SR-off)/bar+.02); S=lambda a,k:a[int((off+k*bar)*SR):int((off+(k+1)*bar)*SR)]
    rows=[(round(float(db(S(x,k))),1),round(float(db(S(y,k))),1)) for k in range(nb)]
    d=int(round((drop-off)/bar)); f=f'src/{n}-{i}.mp3'; shutil.copy(f'_tmp/{i}.mp3',f)
    out[i]=dict(file=f,name=C[i]['name'],artist=C[i]['artist'],page=C[i]['page'],cid=C[i]['cid'],bpm=g['bpm'],drop=round(drop,3),off=round(off,3),bar=round(bar,4),dropbar=d,rows=rows,len=len(x)/SR,
      lufs=dict(build=lufs(f,max(0,drop-8*bar),drop),drop8=lufs(f,drop,drop+8*bar),all=lufs(f,0,len(x)/SR)))
    print(i,n,'bpm',g['bpm'],'drop',drop,'off',round(off,3),'bar',round(bar,4),'dropbar',d,'nbars',nb,out[i]['lufs'])
    print(' ','  '.join(f'{k}:{a:.0f}/{b:.0f}' for k,(a,b) in enumerate(rows)))
json.dump(out,open('tools/final.json','w'),indent=0)
