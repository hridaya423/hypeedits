import json,subprocess
from earshot import api
F=json.load(open('tools/final.json'))
QB=['a quiet sparse tense dark intro with lots of space','a choir singing without words','a busy loud beat with constant drums','a calm ambient pad with no drums']
QD=['dark heavy half-time beat with deep 808 bass and space between hits','a wordless choir over a heavy beat','awe-inspiring huge cinematic drop','cluttered fast frantic music','a person rapping or singing words','low quality distorted muddy recording']
for i,f in F.items():
    d,b=f['drop'],f['bar']
    for k,(a,t,Q) in dict(build=(d-6*b,5.8*b,QB),drop=(d,8*b,QD)).items():
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-t',str(min(t,12)),'-i',f['file'],'_tmp/x.wav'])
        m=api.match('_tmp/x.wav',Q); s=api.describe('_tmp/x.wav')
        print(i,k,'|',' '.join(f"{x['z']:+.1f}" for q in Q for x in m['results'] if x['query']==q),'|',', '.join(f"{h['term']} {h['z']:.1f}" for h in s['music_hints'][:5]),'| onsets/s',s['measurements']['onsets_per_s'],'lufs',s['measurements']['lufs'])
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-sseof','-8','-i',f['file'],'-af','asetnsamples=24000,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-','-ar','48000','-f','null','-'],capture_output=True,text=True).stdout
    print(i,'last 8 s (0.5 s rms):',[x.split('=')[1][:5] for x in r.split() if 'RMS' in x])
