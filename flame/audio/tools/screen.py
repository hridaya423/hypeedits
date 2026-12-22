"""Download a slice of candidates, measure tempo / drop shape, keep only promising files. Usage: screen.py FROM TO"""
import json,os,subprocess,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
SR=22050; HOP=256; FPS=SR/HOP
def fetch(t):
    f=f"_tmp/{t['id']}.mp3"
    if not os.path.exists(f):
        subprocess.run(['curl','-sSf','--max-time','30','-o',f,f"https://cdn.pixabay.com/audio/{t['path']}.mp3"],stderr=subprocess.DEVNULL)
def analyse(t):
    f=f"_tmp/{t['id']}.mp3"
    if not os.path.exists(f): return None
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','quiet','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
    if len(x)<SR*40: return None
    n=1024; fr=np.lib.stride_tricks.sliding_window_view(x,n)[::HOP]*np.hanning(n).astype(np.float32)
    S=np.abs(np.fft.rfft(fr,axis=1)).astype(np.float32); fq=np.fft.rfftfreq(n,1/SR)
    flux=np.maximum(np.diff(np.log1p(20*S),axis=0),0).sum(1); flux-=np.convolve(flux,np.ones(43)/43,'same'); flux=np.maximum(flux,0)
    F=np.fft.rfft(flux,2**18); ac=np.fft.irfft(np.abs(F)**2)[:4000]
    bpms=np.arange(100,180,.05)
    def comb(b):
        L=60*FPS/b; return sum(w*np.interp(L*k,np.arange(4000),ac) for k,w in ((1,.5),(2,1),(4,1),(8,1),(16,1)))
    sc=np.array([comb(b) for b in bpms]); bpm=float(bpms[sc.argmax()]); conf=float(sc.max()/(np.median(sc)+1e-9))
    bar=240/bpm; e=(x**2); low=(S[:,fq<120]**2).sum(1); tot=(S**2).sum(1)
    # beat grid phase from low-band onsets
    lf=np.maximum(np.diff(low**.5),0); beat=60*FPS/bpm
    ph=max(np.arange(0,beat,1.0),key=lambda p: lf[np.clip((np.arange(p,len(lf)-1,beat)).astype(int),0,len(lf)-1)].sum())
    cand=[]
    for k in range(4):
        start=(ph+k*beat)/FPS; nb=int((len(x)/SR-start)/bar)
        if nb<12: continue
        rms=np.array([10*np.log10(e[int((start+i*bar)*SR):int((start+(i+1)*bar)*SR)].mean()+1e-10) for i in range(nb)])
        lo=np.array([10*np.log10(low[int((start+i*bar)*FPS):int((start+(i+1)*bar)*FPS)].mean()+1e-10) for i in range(nb)])
        for i in range(4,nb-7):
            pre=rms[max(0,i-8):i]; post=rms[i:i+8]
            preL=lo[max(0,i-8):i]; postL=lo[i:i+8]
            sustain=np.percentile(post,20)-(rms.max()-6)
            s=(post.mean()-pre.mean())+0.5*(postL.mean()-preL.mean())+(rms[i]-rms[i-1])*0.5+min(0,sustain)*2+(post.mean()-np.percentile(rms,90))+min(len(pre),8)*.4
            cand.append((float(s),float(start+i*bar),float(post.mean()-pre.mean()),float(postL.mean()-preL.mean()),float(pre.mean()),float(post.mean())))
    if not cand: return None
    s,td,jump,ljump,pre,post=max(cand)
    a=int(td*FPS); seg=S[a:a+int(8*bar*FPS)]**2
    lowr=float(seg[:,fq<120].sum()/seg.sum()); hi=float(seg[:,fq>5000].sum()/seg.sum())
    on=flux[a:a+int(8*bar*FPS)]; th=np.percentile(flux,90)
    dens=float(((on[1:-1]>th)&(on[1:-1]>on[:-2])&(on[1:-1]>=on[2:])).sum()/(8*bar))
    crest=float(np.percentile(tot[a:a+int(8*bar*FPS)],95)/np.median(tot[a:a+int(8*bar*FPS)]))
    return dict(t,bpm=round(bpm,2),conf=round(conf,2),drop=round(td,3),jump=round(jump,1),ljump=round(ljump,1),pre=round(pre,1),post=round(post,1),lowr=round(lowr,2),hi=round(hi,3),dens=round(dens,1),crest=round(crest,1),score=round(s,1))
if __name__=='__main__':
    C=json.load(open('tools/candidates.json'))[int(sys.argv[1]):int(sys.argv[2])]
    list(ThreadPoolExecutor(10).map(fetch,C))
    R=[r for r in ProcessPoolExecutor(8).map(analyse,C) if r]
    old=json.load(open('tools/screen.json')) if os.path.exists('tools/screen.json') else []
    ids={r['id'] for r in R}; A=[r for r in old if r['id'] not in ids]+R
    for r in A:
        tempo=(118<=r['bpm']<=152) 
        r['ok']=bool(tempo and r['jump']>=4 and r['post']>-16)
        r['rank']=round(r['score']+(4 if r['ok'] else 0)+8*r['lowr']-0.8*r['dens']+(0 if r['cid'] else 2),1)
    A.sort(key=lambda r:-r['rank']); json.dump(A,open('tools/screen.json','w'),indent=0)
    keep={r['id'] for r in A[:45]}
    for f in os.listdir('_tmp'):
        if f.endswith('.mp3') and f[:-4] not in keep: os.remove('_tmp/'+f)
    print(len(C),'got',len(R),'total measured',len(A),'ok',sum(r['ok'] for r in A))
