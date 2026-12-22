import re,sys,urllib.request,urllib.parse,json,io,time
from PIL import Image,ImageDraw
UA={'User-Agent':'footage-fetch/1.0 (generic media research script)'}
def get(u):
    for a in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
        except Exception as e:
            err=e; time.sleep(20*(a+1))
    raise err
def search(q,n):
    p={'action':'query','format':'json','generator':'search','gsrsearch':f'filetype:video {q}','gsrnamespace':6,'gsrlimit':30,'prop':'imageinfo','iiprop':'url|size|extmetadata|mime','iiurlwidth':320}
    for a in range(6):
        j=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)))
        if 'error' not in j: break
        time.sleep(15)
    else: raise RuntimeError(j['error']['code'])
    out=[]
    for pg in sorted(j.get('query',{}).get('pages',{}).values(),key=lambda x:x['index']):
        ii=pg['imageinfo'][0]; m=ii['extmetadata']
        lic=m.get('LicenseShortName',{}).get('value','')
        if not re.match(r'(CC0|Public domain|CC BY [0-9.]+$|CC BY$)',lic): continue
        if ii.get('width',0)<1280: continue
        out.append(dict(title=pg['title'],url=ii['url'],page=ii['descriptionurl'],lic=lic,w=ii['width'],h=ii['height'],dur=ii.get('duration'),thumb=ii.get('thumburl'),artist=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','')).strip()[:80],size=ii.get('size')))
    return out[:n]
W,H,C=256,144,6
tiles=[];db={}
for q in sys.argv[3:]:
    time.sleep(4)
    try: r=search(q,int(sys.argv[2]))
    except Exception as e: print(q,e); continue
    print('##',q,flush=True)
    for x in r:
        k=len(db)+1
        key=f'{sys.argv[1].split("/")[-1].split(".")[0]}-{k}'; db[key]=x
        print(key,x['title'][5:75],x['lic'],x['w'],x['dur'])
        try: tiles.append((key,Image.open(io.BytesIO(get(x['thumb']))).convert('RGB')))
        except Exception as e: print(' nothumb')
        time.sleep(1.5)
json.dump(db,open(sys.argv[1]+'.json','w'),indent=1)
img=Image.new('RGB',(W*C,H*max(1,(len(tiles)+C-1)//C)),'white');d=ImageDraw.Draw(img)
for k,(key,t) in enumerate(tiles):
    x,y=(k%C)*W,(k//C)*H
    img.paste(t.resize((W,H)),(x,y)); d.rectangle([x,y,x+60,y+12],fill='black'); d.text((x+2,y+1),key,fill='yellow')
img.save(sys.argv[1]+'.jpg',quality=80)
