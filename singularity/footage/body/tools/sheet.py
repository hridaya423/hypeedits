import json,subprocess,io,sys
from PIL import Image,ImageDraw
m=json.load(open('manifest.json'));ids=sys.argv[2:]
m=[x for x in m if not ids or x['id'] in ids]
im=Image.new('RGB',(320*6,180*len(m)));d=ImageDraw.Draw(im)
for r,c in enumerate(m):
    n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',c['file']]).decode().strip())
    for k in range(6):
        i=round(k*(n-1)/5)
        b=subprocess.run(['ffmpeg','-v','error','-i',c['file'],'-vf',f"select=eq(n\\,{i}),scale=320:180",'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
        im.paste(Image.open(io.BytesIO(b)),(k*320,r*180))
    d.rectangle([0,r*180,110,r*180+14],fill='black');d.text((3,r*180+1),f"{c['id']} n={n}",fill='yellow')
im.save(sys.argv[1],quality=82)
