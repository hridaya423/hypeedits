import sys,subprocess,glob,os,shutil
from PIL import Image,ImageDraw
def scan(src,out,step,cols=8,w=200,h=150):
    d=out+'_f';os.makedirs(d,exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',src,'-vf',f'fps=1/{step},scale={w}:{h}',d+'/%04d.jpg'])
    fs=sorted(glob.glob(d+'/*.jpg'))
    im=Image.new('RGB',(w*cols,h*((len(fs)+cols-1)//cols)));dr=ImageDraw.Draw(im)
    for k,f in enumerate(fs):
        x,y=k%cols*w,k//cols*h;im.paste(Image.open(f),(x,y));dr.rectangle([x,y,x+36,y+12],fill='black');dr.text((x+2,y),f'{k*step:.0f}',fill='yellow')
    im.save(out,quality=80);shutil.rmtree(d)
scan(sys.argv[1],sys.argv[2],float(sys.argv[3]))
