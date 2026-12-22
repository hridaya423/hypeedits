"""usage: cut.py specs.json  — cuts clips, merges manifest.json"""
import sys,json,subprocess,os,concurrent.futures as cf
W,H=64,48
def run(a): return subprocess.run(a,capture_output=True)
def frames(path,ss=None,t=None,fps=10,vf=''):
    a=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(t)] if t else [])+['-i',path,'-vf',f'fps={fps},{vf}scale={W}:{H},format=gray','-f','rawvideo','-']
    r=run(a).stdout; n=W*H
    return [r[i:i+n] for i in range(0,len(r)-n+1,n)]
def diff(a,b):
    ma=sum(a)/len(a); mb=sum(b)/len(b)
    return sum(abs((x-ma)-(y-mb)) for x,y in zip(a[::3],b[::3]))
DOE={'volc':('gov.archives.arc.68933',1427.9),'teapot':('gov.doe.0800017',1891.83),'damage':('gov.doe.0800014',1081.02),'redwing':('gov.doe.0800019',1621.52),'castle':('gov.doe.0800013',1261.2)}
def doe_segment(name,t,span,cid):
    ident,dur=DOE[name]; url=f'https://archive.org/download/{ident}/{ident}.mpeg'; local=f'raw/{name}.mpeg'; ref=f'raw/{ident}.mp4'
    size=int([l for l in run(['curl','-sIL','-A','Mozilla/5.0',url]).stdout.decode().lower().split('\n') if l.startswith('content-length')][-1].split(':')[1])
    want=frames(ref,ss=t,t=0.3)[0]
    for half in (7e6,22e6):
        mid=size*(t+span/2)/dur; a=max(0,int(mid-half)); b=min(size-1,int(mid+half)); seg=f'raw/seg_{cid}.mpg'
        if os.path.exists(local):
            with open(local,'rb') as f, open(seg,'wb') as o: f.seek(a); o.write(f.read(b-a))
        else:
            run(['curl','-sSfL','--retry','3','-A','Mozilla/5.0','-r',f'{a}-{b}','-o',seg,url])
        fs=frames(seg)
        scores=[diff(want,f) for f in fs]
        i=min(range(len(scores)),key=scores.__getitem__)
        if scores[i]/len(want[::3])<9: return seg,i/10
        print(cid,'weak match',scores[i]/len(want[::3]),half)
    return seg,i/10
def cut(s):
    cid=s['id']; out=f"clips/{cid}-{s['slug']}.mp4"
    sp=s.get('speed',1); dur=s.get('dur',1.2)
    if s['src'].startswith('doe:'):
        src,off=doe_segment(s['src'][4:],s['ss'],dur*sp,cid); pre='scale=640:480,'
    else: src,off=s['src'],s['ss']; pre=''
    m=s.get('m',0); cx=s.get('x',.5); cy=s.get('y',.5); z=s.get('zoom',1)
    vf=(f"{pre}setsar=1,crop=iw*{(1-2*m)}:ih*{(1-2*m)},"
        f"crop=w='min(iw,ih*16/9)/{z}':h='min(ih,iw*9/16)/{z}':x='(iw-ow)*{cx}':y='(ih-oh)*{cy}',"
        f"setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p")
    if s.get('pre'): vf=s['pre']+','+vf
    r=run(['ffmpeg','-v','error','-y','-user_agent','Mozilla/5.0']*0+['ffmpeg','-v','error','-y','-ss',str(off),'-t',str(dur*sp+.2),'-i',src,'-an','-vf',vf,'-t',str(dur),'-r','30','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-threads','4',out])
    if s['src'].startswith('doe:'): os.remove(src)
    if r.returncode or not os.path.exists(out): print(cid,'FAIL',r.stderr.decode()[-400:]); return None
    print(cid,'ok')
    e={k:s[k] for k in ('id','what','tags','source_url','licence','credit','best_frame','circle','dark','motion','rating')}
    e['file']=out; return e
specs=json.load(open(sys.argv[1]))
with cf.ThreadPoolExecutor(3) as ex: res=[r for r in ex.map(cut,specs) if r]
man=json.load(open('manifest.json')) if os.path.exists('manifest.json') else []
d={e['id']:e for e in man}; d.update({e['id']:e for e in res})
order=['id','file','what','tags','source_url','licence','credit','best_frame','circle','dark','motion','rating']
json.dump([{k:d[i][k] for k in order} for i in sorted(d)],open('manifest.json','w'),indent=1)
print(len(d),'in manifest')
