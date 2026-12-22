"""Exact tempo, downbeat phase, per-bar loudness. Usage: grid.py ID..."""
import json,sys,os,subprocess,numpy as np
sys.path.insert(0,'tools'); from screen import fetch
from scipy.signal import butter,sosfiltfilt
SR=48000
C={c['id']:c for c in json.load(open('tools/candidates.json'))}
def load(i):
    fetch(C[i])
    return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','quiet','-i',f'_tmp/{i}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
def env(x,lo,hi):
    sos=butter(4,[lo,hi],'bandpass',fs=SR,output='sos') if lo else butter(4,hi,'lowpass',fs=SR,output='sos')
    y=sosfiltfilt(sos,x.mean(1)); n=48
    return np.sqrt((y[:len(y)//n*n].reshape(-1,n)**2).mean(1))
def grid(m,bpm0):
    lo=env(m,0,150); hi=env(m,1500,9000)
    d=lambda e: np.maximum(np.log(e[10:]+1e-3)-np.log(e[:-10]+1e-3),0)*np.sqrt(e[10:])
    o=d(lo)+2*d(hi); o=np.convolve(o,np.ones(15)/15,'same')
    best=(0,0,0)
    for base in (bpm0,):
        for bpm in np.arange(base-1.2,base+1.2,.005):
            T=60000/bpm; k=np.arange(int(len(o)/T)-1)
            ph=np.arange(0,T,4.0)
            s=o[(ph[:,None]+k*T).astype(int)].sum(1); j=s.argmax()
            if s[j]>best[0]: best=(s[j],bpm,ph[j])
    return best[1],best[2]/1000
if __name__=='__main__':
    S={r['id']:r for r in json.load(open('tools/screen.json'))}
    out=json.load(open('tools/grid.json')) if os.path.exists('tools/grid.json') else {}
    for i in sys.argv[1:]:
        x=load(i); r=S[i]; bpm,ph=grid(x,r['bpm'])
        beat=60/bpm; bar=4*beat
        td=r['drop']; k=round((td-ph)/beat); td=ph+k*beat
        off=td%bar
        nb=int((len(x)/SR-off)/bar)
        m=x.mean(1); lo=butter(4,120,'lowpass',fs=SR,output='sos'); y=sosfiltfilt(lo,m)
        db=lambda a:10*np.log10((a**2).mean()+1e-9)
        rows=[(round(float(db(x[int((off+n*bar)*SR):int((off+(n+1)*bar)*SR)])),1),round(float(db(y[int((off+n*bar)*SR):int((off+(n+1)*bar)*SR)])),1)) for n in range(nb)]
        out[i]=dict(bpm=round(float(bpm),3),phase=ph,off=off,bar=bar,drop=td,dropbar=int(round((td-off)/bar)),rows=rows,len=len(x)/SR)
        print(i,C[i]['name'][:30],'bpm',round(float(bpm),3),'off',round(off,3),'drop',round(td,3),'bar#',out[i]['dropbar'],'len',round(len(x)/SR,1))
        print('  full',' '.join(f'{a:.0f}' for a,b in rows)); print('  low ',' '.join(f'{b:.0f}' for a,b in rows))
    json.dump(out,open('tools/grid.json','w'))
