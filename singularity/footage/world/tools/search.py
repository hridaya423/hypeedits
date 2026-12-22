import re,sys,urllib.request,urllib.parse,json,io,concurrent.futures as cf
from PIL import Image,ImageDraw
UA={'User-Agent':'Mozilla/5.0 (compatible; footage-fetch)'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
def mixkit(q):
    out=[]
    for u in (f'https://mixkit.co/free-stock-video/{q}/',):
        try: h=get(u).decode()
        except Exception: continue
        for slug,i in re.findall(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"',h):
            if i not in [x[0] for x in out]: out.append((i,slug))
    return out[:int(sys.argv[2])]
def thumb(i):
    for n in ('360-0','360-1','360'):
        try: return Image.open(io.BytesIO(get(f'https://assets.mixkit.co/videos/{i}/{i}-thumb-{n}.jpg'))).convert('RGB')
        except Exception: pass
rows=[]
for q in sys.argv[3:]:
    r=mixkit(q)
    with cf.ThreadPoolExecutor(8) as ex: th=list(ex.map(lambda x:thumb(x[0]),r))
    rows.append((q,r,th))
    print(q,[f'{i}:{s[:40]}' for i,s in r])
W,H,C=256,144,6
tiles=[(q,i,t) for q,r,th in rows for (i,s),t in zip(r,th) if t]
img=Image.new('RGB',(W*C,H*((len(tiles)+C-1)//C)),'white')
d=ImageDraw.Draw(img)
for k,(q,i,t) in enumerate(tiles):
    x,y=(k%C)*W,(k//C)*H
    img.paste(t.resize((W,H)),(x,y)); d.rectangle([x,y,x+110,y+12],fill='black'); d.text((x+2,y+1),f'{i} {q[:10]}',fill='yellow')
img.save(sys.argv[1],quality=80)
