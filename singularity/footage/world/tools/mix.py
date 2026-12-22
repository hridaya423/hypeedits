import re,sys,urllib.request,json,io,time,os
from PIL import Image,ImageDraw
UA={'User-Agent':'Mozilla/5.0 (compatible; footage-fetch)'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
db=json.load(open('tools/mixkit_db.json')) if os.path.exists('tools/mixkit_db.json') else {}
tiles=[];seen=set()
for q in sys.argv[2:]:
    time.sleep(7)
    try: h=get(f'https://mixkit.co/free-stock-video/{q}/').decode()
    except Exception as e:
        print(q,e)
        if '429' in str(e): time.sleep(60)
        continue
    n=0
    for m in re.finditer(r'"@id":"https://mixkit\.co/free-stock-video/([a-z0-9-]+)-(\d+)/#video".{0,900}?"copyrightNotice":"([^"]*)"',h,re.S):
        slug,i,lic=m.groups()
        db[i]={'slug':slug,'lic':lic}
        if lic!='Free' or i in seen or n>=14: continue
        seen.add(i)
        try: tiles.append((i,q,Image.open(io.BytesIO(get(f'https://assets.mixkit.co/videos/{i}/{i}-thumb-360-0.jpg'))).convert('RGB'))); n+=1
        except Exception: pass
        time.sleep(0.5)
    print(q,n,flush=True)
    json.dump(db,open('tools/mixkit_db.json','w'))
W,H,C=256,144,6
img=Image.new('RGB',(W*C,H*max(1,(len(tiles)+C-1)//C)),'white');d=ImageDraw.Draw(img)
for k,(i,q,t) in enumerate(tiles):
    a,b=(k%C)*W,(k//C)*H
    img.paste(t.resize((W,H)),(a,b)); d.rectangle([a,b,a+110,b+12],fill='black'); d.text((a+2,b+1),f'{i} {q[:10]}',fill='yellow')
img.save(sys.argv[1],quality=80)
