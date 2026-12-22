import sys,subprocess,io,json,os
from PIL import Image,ImageDraw
# probe.py out.jpg N file...
def info(f):
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',f]))
    return j['streams'][0]['width'],j['streams'][0]['height'],float(j['format']['duration'])
out,N,files=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
W,H=200,112
img=Image.new('RGB',(W*N,H*len(files)),'black');d=ImageDraw.Draw(img)
for r,f in enumerate(files):
    w,h,dur=info(f); name=os.path.basename(f)[:-4]; print(name,w,h,round(dur,1))
    for k in range(N):
        t=dur*(k+0.5)/N
        b=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
        if b: img.paste(Image.open(io.BytesIO(b)),(k*W,r*H))
        d.rectangle([k*W,r*H,k*W+(110 if k==0 else 36),r*H+11],fill='black'); d.text((k*W+2,r*H+1),(name[:12]+' ' if k==0 else '')+f'{t:.1f}',fill='yellow')
img.save(out,quality=82)
