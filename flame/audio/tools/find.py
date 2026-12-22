"""Search Freesound for CC0 recordings and fetch HQ previews. Key in env FS. Usage: find.py [role...]"""
import time,json,os,sys,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
K=os.environ['FS']; UA='Mozilla/5.0'
Q={'whoomph':[('propane burner ignite',.5,15),('gas heater ignition',.5,20),('grill ignition whoosh',.5,15),('whoomph',.3,10),('gas ignite woof',.3,10)],'flicker':[('fire flapping wind',1,30),('flame flicker close',1,30),('torch flame flutter',1,30),('lighter flame burning close',2,30)],'longblow':[('long blow',1.5,12),('blowing long breath',1.5,12),('blow on microphone long',1.5,15)],'rumble2':[('volcano rumble',8,120),('thunder long rumble low',8,90),('large furnace low rumble',8,120)],'match':[('match strike',.5,8),('match strike flare close',.5,12)],
'flutter':[('candle flame',2,60),('candle flame flutter',1,60)],
'buffet':[('flame wind',1,30),('torch swing fire whoosh',.5,20),('blowing on fire',1,30)],
'blow':[('blowing out candle',.3,8),('blow out candle',.3,8),('blowing air mouth',.3,8),('blow breath exhale',.3,8),('long blow air mouth',1,10)],
'hiss':[('sizzle',.3,10),('extinguish',.3,15),('quench hot metal water',.5,15),('steam hiss short',.3,8),('extinguish flame hiss',.3,10),('extinguish sizzle water',.3,10),('match extinguish',.3,8)],
'ember':[('embers crackling',3,60),('fire embers quiet close',3,90)],
'heart':[('heartbeat stethoscope',3,60),('real heartbeat recording',3,60),('heartbeat slow',1,30),('heartbeat deep',1,30)],
'suck':[('reverse whoosh',.3,10),('suck in whoosh',.3,8),('reverse cymbal air',.5,8),('deep inhale breath',.8,8),('reverse whoosh suck',.5,8),('inhale suck air whoosh',.5,8),('reverse air suction',.5,8)],
'fireball':[('fireball',.5,12),('fire ignition explosion whoosh',.5,12),('flamethrower burst',.5,10)],
'roar':[('fire roar',4,60),('furnace roaring flames',4,90)],
'gas':[('gas burner ignition',.5,12),('gas stove ignite whoomph',.5,12),('gas lighting whoomph',.5,12)],
'rocket':[('model rocket launch',1,30),('rocket motor static test',2,60),('rocket engine',2,120),('rocket liftoff',3,200),('jet afterburner',2,90),('rocket engine ignition',3,60),('rocket launch roar',4,90),('rocket engine test',3,90)],
'sub':[('taiko hit',.5,10),('timpani hit low',.5,12),('thud boom',.5,8),('wood stump heavy impact low',.3,8),('low boom thud recording',.8,10),('bass drum deep single hit',.8,10),('heavy door slam boom reverb',1,12),('thunder single boom low',2,20),('sub impact',1,10),('sub boom deep hit',1,10)],
'impact':[('metal impact',1,20),('anvil hit ring',1,15),('stone slam',.8,12),('gong deep hit',2,30),('metal impact long tail',1,15),('stone impact boom reverb',1,15),('metal hit resonant deep',1,15)],
'paper':[('parchment',.5,20),('unroll paper scroll',.5,20),('old paper crackle',.5,20)],
'arc':[('electric arc',.5,20),('plasma electricity buzz',1,30),('tesla coil',1,30)],
'rumble':[('deep low rumble',5,60),('sub rumble drone',5,60)],
'room':[('quiet room tone',5,90),('very quiet room silence ambience',5,90)]}
def get(u): time.sleep(1.2); return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Token '+K,'User-Agent':UA}),timeout=30))
def one(a):
    k,(q,lo,hi)=a
    f=f'license:"Creative Commons 0" duration:[{lo} TO {hi}]'
    o=[]
    for sort in ('score','downloads_desc'):
        try: r=get('https://freesound.org/apiv2/search/text/?'+urllib.parse.urlencode(dict(query=q,filter=f,sort=sort,page_size=8,fields='id,name,username,license,duration,previews,avg_rating,num_downloads,url,tags,description')))['results']
        except Exception as e: print(k,q,e); continue
        for s in r:
            o.append(dict(role=k,id=s['id'],title=s['name'],author=s['username'],licence=s['license'],page=s['url'],dur=s['duration'],dl=s['num_downloads'],desc=(s.get('description') or '')[:200],preview=s['previews']['preview-hq-ogg']))
    return o
def dl(s):
    p=f"_tmp/raw/{s['role']}-{s['id']}.ogg"
    if not os.path.exists(p):
        try: open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(s['preview'],headers={'User-Agent':UA}),timeout=60).read())
        except Exception as e: print(p,e)
if __name__=='__main__':
    os.makedirs('_tmp/raw',exist_ok=True)
    roles=sys.argv[1:] or list(Q)
    R={}
    for l in ThreadPoolExecutor(1).map(one,[(k,q) for k in roles for q in Q[k]]):
        for x in l: R.setdefault((x['role'],x['id']),x)
    old=json.load(open('tools/found.json')) if os.path.exists('tools/found.json') else []
    for x in old: R.setdefault((x['role'],x['id']),x)
    json.dump(list(R.values()),open('tools/found.json','w'),indent=0)
    list(ThreadPoolExecutor(8).map(dl,R.values()))
    from collections import Counter; print(len(R),Counter(k for k,_ in R))
