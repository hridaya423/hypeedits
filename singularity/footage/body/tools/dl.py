import json,subprocess,re,time,os
db=json.load(open('raw/info.json'))
keys=[t for t in db]
for n,t in enumerate(keys):
    v=db[t];ext=t.rsplit('.',1)[1];p=f"raw/w{n:02d}.{ext}"
    if not os.path.exists(p):
        r=subprocess.run(['curl','-sfL','-m','200','-A','footage-research/1.0 (generic)','-o',p,v['url']]);time.sleep(30)
    v['local']=p;print(p,os.path.getsize(p) if os.path.exists(p) else 'FAIL',t[:70],flush=True)
json.dump(db,open('raw/info.json','w'))
