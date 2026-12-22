import json,re,subprocess,sys,numpy as np,soundfile as sf
sys.path.insert(0,'tools'); from rank_q import Q
from earshot import api
K=json.load(open('tools/kit.json')); only=sys.argv[1:]
for k in K:
    if only and k['file'] not in only: continue
    f=k['file']; m=api.match(f,Q[k['role'].split('-1-')[0] if False else k['role']]); r=api.realness(f); d=api.describe(f)
    x,sr=sf.read(f)
    er=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',f,'-af','apad=whole_dur=0.45,ebur128','-f','null','-'],capture_output=True,text=True).stderr
    t=er[er.rfind('Summary'):]; I=float(re.search(r'I:\s+(-?[\d.]+)',t)[1])
    k.update(z=m['z'],verdict=m['verdict'],p_real=r.get('p_real'),real=r.get('verdict'),lufs=I,rms=round(float(10*np.log10((x**2).mean()+1e-12)),1),
      heard=m.get('closest_vocab'),audioset=d.get('audioset'))
    json.dump(K,open('tools/kit.json','w'),default=str)
    a=d.get('audioset') or d.get('audioset_labels') or []
    pr=k['p_real']
    print(f.split('/')[1][:-4],f"z{k['z']:.1f} real={pr if pr is None else round(pr,2)} {str(k['real'])[:12]} I={I} att={k['attack_ms']} len={k['length']}",str(k['heard'])[:120],'|',str(a)[:150])
