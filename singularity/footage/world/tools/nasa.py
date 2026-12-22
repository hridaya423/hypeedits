import sys,urllib.request,urllib.parse,io,time,json
from PIL import Image,ImageDraw
UA={'User-Agent':'footage-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u.replace(' ','%20'),headers=UA),timeout=40).read()
W,H,C=256,144,6
tiles=[];names={}
for q in sys.argv[3:]:
    j=json.loads(get('https://images-api.nasa.gov/search?'+urllib.parse.urlencode({'q':q,'media_type':'video','page_size':int(sys.argv[2])})))
    print('##',q)
    for it in j['collection']['items']:
        d=it['data'][0]; k=len(names)
        th=next((l['href'] for l in it.get('links',[]) if l.get('render')=='image'),None)
        if not th: continue
        names[k]=d['nasa_id']; print(k,d['nasa_id'],'|',d['title'][:70],'|',d.get('center'))
        try: tiles.append((k,Image.open(io.BytesIO(get(th))).convert('RGB')))
        except Exception: pass
img=Image.new('RGB',(W*C,H*max(1,(len(tiles)+C-1)//C)),'white');d=ImageDraw.Draw(img)
for n,(k,t) in enumerate(tiles):
    a,b=(n%C)*W,(n//C)*H
    img.paste(t.resize((W,H)),(a,b)); d.rectangle([a,b,a+30,b+12],fill='black'); d.text((a+2,b+1),str(k),fill='yellow')
img.save(sys.argv[1],quality=80); json.dump(names,open(sys.argv[1]+'.json','w'))
