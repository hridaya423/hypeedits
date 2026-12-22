import json,subprocess,io,sys
from PIL import Image,ImageDraw
man=json.load(open('manifest.json'))
ids=sys.argv[2:]
if ids: man=[m for m in man if m['id'] in ids]
W,H=256,144
img=Image.new('RGB',(W*6,H*len(man)+4*len(man)),'white');d=ImageDraw.Draw(img)
for r,m in enumerate(man):
    n=int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',m['file']]).decode().strip().strip(','))
    idx=[round(k*(n-1)/5) for k in range(6)]
    sel='+'.join(f'eq(n\\,{i})' for i in idx)
    raw=subprocess.run(['ffmpeg','-v','error','-i',m['file'],'-vf',f"select='{sel}',scale={W}:{H}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    y=r*(H+4)
    for k in range(len(raw)//(W*H*3)):
        img.paste(Image.frombytes('RGB',(W,H),raw[k*W*H*3:(k+1)*W*H*3]),(k*W,y))
    d.rectangle([0,y,190,y+13],fill='black'); d.text((3,y+2),m['id']+' '+m['file'][6:-4][len(m['id'])+1:][:24],fill='yellow')
img.save(sys.argv[1],quality=82)
