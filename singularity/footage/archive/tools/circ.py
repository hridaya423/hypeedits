import json,subprocess
from PIL import Image,ImageDraw
man=[e for e in json.load(open('manifest.json')) if e['circle']]
cols=6; s=Image.new('RGB',(320*cols,180*((len(man)+cols-1)//cols)))
for i,e in enumerate(man):
    r=subprocess.run(['ffmpeg','-v','error','-i',e['file'],'-vf',f"select=eq(n\\,{e['best_frame']}),scale=320:180",'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im=Image.frombytes('RGB',(320,180),r); d=ImageDraw.Draw(im); x,y,rr=e['circle']
    d.ellipse([320*(x-rr),180*y-320*rr,320*(x+rr),180*y+320*rr],outline=(0,255,0),width=2); d.rectangle([0,0,30,12],fill='black'); d.text((2,1),e['id'],fill='yellow')
    s.paste(im,((i%cols)*320,(i//cols)*180))
s.save('raw/circ.jpg')
print(len(man))
