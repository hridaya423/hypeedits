import sys,json,subprocess,os
# spec: list of dicts
IA={"0586":("0586_How_the_Eye_Functions_E00456_04_22_16_00","How the Eye Functions"),"6137":("6137_Action_of_the_Human_Heart_01_55_11_26","Action of the Human Heart (Bray Studios)"),"200634":("200634_The_Growth_of_Plants","The Growth of Plants (ERPI)"),"larynx":("larynx_and_the_voice","Larynx and the Voice"),"6118":("6118_Seeds_and_Seed_Dispersal_01_01_08_27","Seeds and Seed Dispersal"),"0435":("0435_Microscopic_Life_The_World_of_the_Invisible_01_43_42_00","Microscopic Life: The World of the Invisible (Encyclopaedia Britannica Films, 1958; copyright notice in titles)"),"zoo":("6119_Zoo_in_Manhattan_01_33_34_20","Zoo in Manhattan (Central Film Company)"),"0433":("0433_Human_Brain_The_01_05_28_00","The Human Brain")}
def meta(src):
    n=os.path.basename(src).rsplit('.',1)[0]
    if n.startswith('ia_'):
        i,t=IA[n[3:]]
        lic="Public domain (CC PD mark on item page)" if n=="ia_larynx" else "Public domain (Internet Archive Prelinger Archives collection; item page states no separate licence)"
        return f"https://archive.org/details/{i}",lic,f"{t}, Prelinger Archives"
    for t,v in json.load(open('raw/info.json')).items():
        if v.get('local')==src:
            import re
            return v['page'],v['lic'],(re.sub('<[^>]+>','',v['artist']).strip() or "Wikimedia Commons")+f", '{t}', via Wikimedia Commons"
    raise SystemExit("no meta "+src)
for c in json.load(open(sys.argv[1])):
    f=f"clips/{c['id']}-{c['slug']}.mp4"
    dur=c.get('dur',1.4);sp=c.get('speed',1)
    z=c.get('zoom',1);cx=c.get('cx',.5);cy=c.get('cy',.5)
    # crop a 16:9 window (fraction 1/zoom of the largest fit), centred at cx,cy
    w=f"trunc(min(iw\\,ih*16/9)/{z}/2)*2";h=f"trunc(min(ih\\,iw*9/16)/{z}/2)*2"
    vf=c.get('pre','')+f"setpts=(PTS-STARTPTS)/{sp},fps=30,crop=w='{w}':h='{h}':x='max(0\\,min(iw-ow\\,iw*{cx}-ow/2))':y='max(0\\,min(ih-oh\\,ih*{cy}-oh/2))',scale=1920:1080:flags=lanczos,setsar=1"
    inp=c.get('inp',[])
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','3']+inp+['-ss',str(c.get('ss',0)),'-t',str(dur*sp),'-i',c['src'],'-vf',vf,'-t',str(dur),'-an','-r','30','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',f])
    if r.returncode: print("FAIL",c['id']);continue
    url,lic,cr=meta(c['src'])
    m=json.load(open('manifest.json')) if os.path.exists('manifest.json') else []
    m=[x for x in m if x['id']!=c['id']]
    m.append(dict(id=c['id'],file=f,what=c['what'],tags=c['tags'],source_url=url,licence=lic,credit=cr,best_frame=c.get('best',2),circle=c.get('circle'),dark=c.get('dark',True),motion=c.get('motion','still'),rating=c.get('rating',3)))
    json.dump(sorted(m,key=lambda x:x['id']),open('manifest.json.tmp','w'),indent=1);os.replace('manifest.json.tmp','manifest.json')
    print("ok",f,flush=True)
