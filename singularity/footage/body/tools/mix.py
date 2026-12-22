import re,sys,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
UA={"User-Agent":"footage-research"}
def get(u,b=False):
    d=subprocess.run(['curl','-sfL','-m','40','-A','footage-research',u],capture_output=True).stdout
    return d if b else d.decode('utf8','ignore')
def one(t):
    s=get(f"https://mixkit.co/free-stock-video/{t}/")
    out=[]
    for m in re.finditer(r'href="/free-stock-video/([a-z0-9-]+-(\d+))/"',s):
        if m.group(2) not in [o[0] for o in out]: out.append((m.group(2),m.group(1)))
    return t,out
def lic(slug):
    s=get(f"https://mixkit.co/free-stock-video/{slug}/")
    m=re.findall(r'data-license="(video\w+)"',s)
    return m[0] if m else None
ids={}
with ThreadPoolExecutor(6) as p:
    for t,o in p.map(one,sys.argv[1:]):
        for i,n in o: ids.setdefault(i,n)
db=json.load(open('raw/mix.json')) if os.path.exists('raw/mix.json') else {}
new=[i for i in ids if i not in db]
def info(i):
    n=ids[i]; l=lic(n)
    if l=='videoFree':
        d=get(f"https://assets.mixkit.co/videos/{i}/{i}-thumb-360-0.jpg",True) or get(f"https://assets.mixkit.co/videos/{i}/{i}-thumb-720-0.jpg",True)
        if d: open(f"raw/thumbs/{i}.jpg",'wb').write(d)
    return i,n,l
os.makedirs('raw/thumbs',exist_ok=True)
with ThreadPoolExecutor(8) as p:
    for i,n,l in p.map(info,new): db[i]=[n,l]
json.dump(db,open('raw/mix.json','w'))
free=[i for i in new if db[i][1]=='videoFree']
print(len(ids),len(new),len(free))
for i in free: print(i,db[i][0].rsplit('-',1)[0])
