import sys,subprocess,io
from PIL import Image,ImageDraw
out=sys.argv[1];items=sys.argv[2:]
W,H,N=320,180,5
im=Image.new('RGB',(W*N,H*((len(items)+N-1)//N)),'white');d=ImageDraw.Draw(im)
for k,it in enumerate(items):
    lab,p=it.split('=',1) if '=' in it else (it.rsplit('/',1)[-1][:-4],it)
    try: t=Image.open(p).convert('RGB')
    except Exception: continue
    t.thumbnail((W,H));x,y=(k%N)*W,(k//N)*H;im.paste(t,(x,y));d.rectangle([x,y,x+80,y+14],fill='black');d.text((x+3,y+1),lab,fill='yellow')
im.save(out,quality=85)
