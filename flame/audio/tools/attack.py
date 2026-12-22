"""Envelope around the drop: 50 ms steps over +-1 bar, and attack time at 1 ms."""
import json,sys,numpy as np
sys.path.insert(0,'tools'); from grid import load,env
from scipy.signal import butter,sosfiltfilt
G=json.load(open('tools/grid.json'))
for i in sys.argv[1:]:
    g=G[i]; x=load(i); T=g['drop']; bar=g['bar']
    for n,(lo,hi) in (('low ',(0,150)),('full',(30,16000))):
        e=env(x,lo,hi); seg=e[int((T-bar)*1000):int((T+bar)*1000)]
        a=seg[:len(seg)//(len(seg)//32)*(len(seg)//32)].reshape(32,-1).max(1); print(i,n,' '.join(f'{20*np.log10(v+1e-4):.0f}' for v in a))
    e=env(x,0,150); a=int((T-.25)*1000); w=e[a:a+500]; pre=np.percentile(e[a-300:a],50); pk=w[150:400].max()
    j=max(range(20,480),key=lambda k:(e[a+k+10]-e[a+k-10]))
    k=j
    while k>0 and e[a+k]>pre+.1*(pk-pre): k-=1
    f=env(x,1000,12000); d=f[a+1:a+500]-f[a:a+499]; 
    print(i,'nominal',round(T,3),'low onset',round((a+k)/1000,3),'low max rise',round((a+j)/1000,3),'hi max rise',round((a+int(d[150:350].argmax())+150)/1000,3))
