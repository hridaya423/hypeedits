import re,sys,urllib.request,urllib.parse,io,time,json
from PIL import Image,ImageDraw
UA={'User-Agent':'footage-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
W,H,C=256,144,6
rows=[];seen=set()
for q in sys.argv[3:]:
    try: h=get('https://coverr.co/s?q='+urllib.parse.quote(q)).decode()
    except Exception as e: print(q,e);continue
    s=[x for x in dict.fromkeys(re.findall(r'cdn\.coverr\.co/videos/(coverr-[A-Za-z0-9-]+)/',h)) if x not in seen and 'premium' not in x][:int(sys.argv[2])]
    seen.update(s); print(q,s)
    for x in s:
        try: rows.append((x,Image.open(io.BytesIO(get(f'https://cdn.coverr.co/videos/{x}/thumbnail?width=320'))).convert('RGB')))
        except Exception as e: print(' nothumb',x)
    time.sleep(1)
img=Image.new('RGB',(W*C,H*max(1,(len(rows)+C-1)//C)),'white');d=ImageDraw.Draw(img)
names={}
for k,(x,t) in enumerate(rows):
    a,b=(k%C)*W,(k//C)*H; names[k]=x
    img.paste(t.resize((W,H)),(a,b)); d.rectangle([a,b,a+30,b+12],fill='black'); d.text((a+2,b+1),str(k),fill='yellow')
img.save(sys.argv[1],quality=80); json.dump(names,open(sys.argv[1]+'.json','w'))
