"""earshot on 12 s drop excerpts and the 10 s before. Usage: listen.py FROM TO"""
import json,subprocess,sys,os
from earshot import api
Q=['a massive dark cinematic trap drop with huge sub bass','epic awe-inspiring trailer music with heavy slow drums','a fast busy drum and bass or hardstyle beat','a happy cheerful electronic dance song','a man rapping or a singer singing words','cheap cheesy stock music']
A=json.load(open('tools/screen.json'))[int(sys.argv[1]):int(sys.argv[2])]
out=json.load(open('tools/listen.json')) if os.path.exists('tools/listen.json') else {}
for r in A:
    f=f"_tmp/{r['id']}.mp3"
    for k,s in (('drop',r['drop']),('pre',max(0,r['drop']-10))):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s),'-t','12' if k=='drop' else '9.5','-i',f,f'_tmp/{k}.wav'])
        if k=='drop':
            m=api.match('_tmp/drop.wav',Q); d=api.describe('_tmp/drop.wav')
        else: p=api.describe('_tmp/pre.wav')
    out[r['id']]=dict(m=m,d=d,p=p)
    json.dump(out,open('tools/listen.json','w'),default=str)
    if len(out)==1: print(json.dumps(m,default=str)[:1500]); print(json.dumps(d,default=str)[:2500])
