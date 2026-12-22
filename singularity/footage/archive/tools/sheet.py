import json,subprocess,sys
from PIL import Image,ImageDraw
man=json.load(open('manifest.json')); ids=sys.argv[2:]
if ids: man=[e for e in man if e['id'] in ids]
s=Image.new('RGB',(320*6,182*len(man)),(255,0,0))
for r,e in enumerate(man):
    raw=subprocess.run(['ffmpeg','-v','error','-i',e['file'],'-vf','scale=320:180','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    n=len(raw)//172800
    for i in range(6):
        k=round(i*(n-1)/5); s.paste(Image.frombytes('RGB',(320,180),raw[k*172800:(k+1)*172800]),(i*320,r*182))
    d=ImageDraw.Draw(s); d.rectangle([0,r*182,70,r*182+14],fill='black'); d.text((3,r*182+2),f"{e['id']} {n}f",fill='yellow')
s.save(sys.argv[1],quality=88)
