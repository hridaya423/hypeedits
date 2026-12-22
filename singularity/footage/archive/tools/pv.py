import sys,subprocess,os,glob,shutil
from PIL import Image,ImageDraw
name,src,step=sys.argv[1],sys.argv[2],float(sys.argv[3])
ss=float(sys.argv[4]) if len(sys.argv)>4 else 0
dur=float(sys.argv[5]) if len(sys.argv)>5 else 100000
d=f'raw/pv_{name}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
subprocess.run(['ffmpeg','-v','error','-user_agent','Mozilla/5.0']*0+['ffmpeg','-v','error','-ss',str(ss),'-t',str(dur),'-i',src,'-vf',f'fps=1/{step},scale=240:-2','-q:v','4',f'{d}/%04d.jpg'])
f=sorted(glob.glob(d+'/*.jpg'))
w,h=Image.open(f[0]).size
for p in range(0,len(f),64):
    g=f[p:p+64]; s=Image.new('RGB',(w*8,h*((len(g)+7)//8)))
    for i,x in enumerate(g):
        im=Image.open(x); dr=ImageDraw.Draw(im); t=ss+(p+i+0.5)*step
        dr.rectangle([0,0,46,12],fill='black'); dr.text((2,1),f'{t:.1f}',fill='yellow')
        s.paste(im,((i%8)*w,(i//8)*h))
    out=f'raw/{name}_{p//64}.jpg'; s.save(out); print(out,len(g))
shutil.rmtree(d)
