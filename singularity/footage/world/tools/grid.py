import sys,subprocess,io
from PIL import Image,ImageDraw
out,f,a,b,s=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
ts=[a+i*s for i in range(int((b-a)/s)+1)]
W,H,C=256,144,6
img=Image.new('RGB',(W*C,H*((len(ts)+C-1)//C)));d=ImageDraw.Draw(img)
for k,t in enumerate(ts):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
    x,y=(k%C)*W,(k//C)*H
    if r: img.paste(Image.open(io.BytesIO(r)),(x,y))
    d.rectangle([x,y,x+36,y+11],fill='black');d.text((x+2,y+1),f'{t:.0f}',fill='yellow')
img.save(out,quality=82)
