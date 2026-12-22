"""Accent pattern per 16th over 8 drop bars: low (kick/808) and 1.5-8 kHz (snare/clap), to check half-time."""
import json,sys,numpy as np
sys.path.insert(0,'tools'); from grid import load,env
G=json.load(open('tools/grid.json'))
for i in sys.argv[1:]:
    g=G[i]; x=load(i); m=x
    for name,(lo,hi) in (('low',(0,120)),('snr',(1500,8000))):
        e=env(m,lo,hi); d=np.maximum(e[15:]-e[:-15],0); s=np.zeros(16)
        for b in range(8):
            for k in range(16):
                t=int((g['drop']+b*g['bar']+k*g['bar']/16)*1000); s[k]+=d[max(0,t-30):t+30].max()
        s/=s.max(); print(i,name,' '.join(f'{int(round(v*9))}' for v in s))
