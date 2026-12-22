import sys,subprocess,io
from PIL import Image,ImageDraw
out=sys.argv[1]; rows=[]
for a in sys.argv[2:]:
    src,t0=a.split(':'); t0=float(t0); step=1.0
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t','12','-i',f'raw/{src}.mp4','-vf',f'fps={1/step},scale=160:120','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    s=Image.new('RGB',(160*12,120))
    for i in range(min(12,len(r)//57600)):
        s.paste(Image.frombytes('RGB',(160,120),r[i*57600:(i+1)*57600]),(i*160,0))
    d=ImageDraw.Draw(s); d.rectangle([0,0,90,12],fill='black'); d.text((2,1),f'{src[-6:]} {t0:g}',fill='yellow'); rows.append(s)
s=Image.new('RGB',(1920,122*len(rows)),'red')
for i,r in enumerate(rows): s.paste(r,(0,122*i))
s.save(f'raw/{out}.jpg')
