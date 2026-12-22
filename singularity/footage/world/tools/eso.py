import re,sys,urllib.request,io,time,json
from PIL import Image,ImageDraw
UA={'User-Agent':'footage-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
rows=[]
for base,cat,n in [('eso.org/public','paranal',14),('eso.org/public','timelapse',0),('eso.org/public','alma',8),('eso.org/public','elt',10),('esahubble.org','galaxies',14),('eso.org/public','galaxies',8),('esahubble.org','solarsystem',6),('esawebb.org','galaxies',8)]:
    if not n: continue
    try: h=get(f'https://www.{base}/videos/archive/category/{cat}/' if base!='esahubble.org' and base!='esawebb.org' else f'https://{base}/videos/archive/category/{cat}/').decode()
    except Exception as e: print(cat,e); continue
    ids=list(dict.fromkeys(re.findall(r"id: '([^']+)'",h) or re.findall(r'videos/([A-Za-z0-9_-]+)/"',h)))
    ids=[i for i in ids if i not in('archive','feed','search')][:n]
    print(cat,base,ids)
    cdn={'eso.org/public':'https://cdn.eso.org','esahubble.org':'https://cdn.esahubble.org','esawebb.org':'https://cdn.esawebb.org'}[base]
    for i in ids:
        try: rows.append((i,Image.open(io.BytesIO(get(f'{cdn}/videos/videoframe/{i}.jpg'))).convert('RGB')))
        except Exception as e: print(' no',i)
W,H,C=256,144,6
img=Image.new('RGB',(W*C,H*max(1,(len(rows)+C-1)//C)),'white');d=ImageDraw.Draw(img)
for k,(i,t) in enumerate(rows):
    a,b=(k%C)*W,(k//C)*H
    img.paste(t.resize((W,H)),(a,b)); d.rectangle([a,b,a+130,b+12],fill='black'); d.text((a+2,b+1),i[:22],fill='yellow')
img.save('raw/es.jpg',quality=80)
