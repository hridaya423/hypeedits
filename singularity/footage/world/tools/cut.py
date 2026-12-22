import json,os,sys,subprocess,concurrent.futures as cf
# cut.py spec.json : list of {id,slug,src,start,dur,speed,pre(optional filter), meta...}
specs=json.load(open(sys.argv[1]))
def cut(s):
    out=f"clips/{s['id']}-{s['slug']}.mp4"
    sp=s.get('speed',1)
    vf=[]
    if s.get('pre'): vf.append(s['pre'])
    vf+=[f"setpts=(PTS-STARTPTS)/{sp}",'fps=30','scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos','crop=1920:1080','setsar=1','format=yuv420p']
    r=subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s['start']),'-t',str(s['dur']*sp+0.5),'-i',s['src'],'-vf',','.join(vf),'-t',str(s['dur']),'-an','-c:v','libx264','-crf','14','-preset','medium','-threads','4','-movflags','+faststart',out],capture_output=True,text=True)
    if r.returncode or not os.path.exists(out): print('FAIL',s['id'],r.stderr[-300:]); return None
    m={k:s[k] for k in ('id',)}; m['file']=out
    for k in ('what','tags','source_url','licence','credit','best_frame','circle','dark','motion','rating'): m[k]=s[k]
    return m
with cf.ThreadPoolExecutor(3) as ex: new=[m for m in ex.map(cut,specs) if m]
man=json.load(open('manifest.json')) if os.path.exists('manifest.json') else []
ids={m['id'] for m in new}
man=[m for m in man if m['id'] not in ids]+new
man.sort(key=lambda m:m['id'])
json.dump(man,open('manifest.json','w'),indent=1)
print(len(man),'clips')
