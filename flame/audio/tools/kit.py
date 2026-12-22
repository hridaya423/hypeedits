"""Trim the picked CC0 recordings to 48 kHz 24-bit WAV. shot = one event, bed = steadiest window. Usage: kit.py"""
import json,os,glob,subprocess,sys,numpy as np,soundfile as sf
SR=48000
F={x['id']:x for x in json.load(open('tools/found.json'))}
# role: [(freesound id, mode, max seconds, label, event choice)]
P={
'match-strike':[(462111,'shot',7,'match strike and flare, field recording'),(423811,'shot',1.5,'short match strike'),(385173,'shot',4.6,'match strike with flare','first'),(248237,'shot',5,'matchbox strike and light','whole')],
'flame-flutter':[(204531,'cut',(0.32,1.36),'close candle flicker'),(204531,'cut',(6.03,7.32),'close candle flicker, second take'),(680475,'cut',(12.24,15.80),'double wood wick candle flame'),(680475,'bed',10,'double wood wick candle flame, long bed')],
'flame-buffet':[(33943,'bed',8,'flame in heavy wind'),(826338,'shot',2.5,'candle flickers in breath, goes out'),(440694,'shot',3.1,'breath on mic that sounds like a flamethrower'),(739475,'bed',6,'aerosol flame jets')],
'blow-1-soft':[(406646,'shot',2.0,'blowing out candle, softer'),(406647,'shot',2.8,'blowing out candle, shorter')],
'blow-2-medium':[(406642,'shot',3.1,'blowing out candle, medium'),(406648,'shot',2.9,'blowing out candle, airy')],
'blow-3-hard':[(406645,'shot',3.4,'blowing out candle, bigger breath'),(406643,'shot',2.7,'blowing out candle, harsh')],
'blow-4-long':[(720067,'shot',6,'person blowing out long','whole'),(689632,'shot',3.7,'mouth blow, wind-like','longest'),(406645,'shot',3.4,'blowing out candle, bigger breath')],
'extinguish-hiss':[(499020,'shot',5,'candle extinguished by hand'),(461080,'shot',5,'fire doused with water, hiss'),(155660,'shot',1.1,'ember put out in water'),(385170,'shot',2.3,'match extinguished','longest')],
'embers':[(86342,'bed',10,'bonfire close-up with hiss'),(459391,'bed',10,'fireplace embers'),(734665,'bed',8,'candle and lamp, quiet crackle','quiet')],
'heartbeat':[(550860,'bed',10,'resting heartbeat'),(582200,'bed',10,'heartbeat through stethoscope mic'),(570983,'bed',10,'low-passed real heartbeat')],
'suck-reverse':[(446010,'shot',.8,'backwards whoosh'),(802450,'shot',2.2,'reversed stick whooshes'),(608216,'shot',1.2,'deep close inhale'),(802453,'shot',.7,'reversed whoosh')],
'fireball':[(186932,'shot',4.3,'large fireball ignition, layered fire recordings'),(105016,'shot',2,'fireball burst'),(522705,'shot',6,'fireball whoosh pass'),(431174,'shot',1.1,'fireball explosion')],
'fire-roar':[(196619,'bed',12,'roaring house fire'),(508844,'bed',12,'fireplace burning'),(363091,'bed',12,'log fire with chimney roar')],
'gas-whoomph':[(740092,'cut',(2.62,3.87),'gas stove catching'),(108842,'cut',(1.65,3.90),'gas burner igniting'),(169449,'cut',(1.04,2.97),'kitchen gas burner ignition'),(851594,'cut',(4.91,7.00),'gas stove turning on'),(625755,'shot',2.5,'gas stove starter clicks and woof','whole')],
'rocket':[(854472,'shot',4.7,'HIMARS rocket launch'),(803852,'shot',20,'rocket launch built from fighter jet recordings','whole'),(730041,'shot',8,'model rocket blast-off'),(829068,'shot',8,'jet afterburner, quick onset')],
'sub-impact':[(573245,'shot',4,'dark timpani hit'),(441593,'shot',6,'deep impact'),(886288,'shot',1.3,'layered kick hit'),(500654,'shot',6,'massive hit')],
'impact-tail':[(697752,'shot',4,'metal resonant impact, long tail'),(697753,'shot',4.5,'metal resonant impact'),(235459,'shot',8,'deep gong hit'),(462818,'shot',3,'deep hollow metal impact')],
'paper':[(503663,'bed',8,'unrolling parchment paper'),(112579,'bed',6,'old heavy parchment handled'),(202107,'shot',3.5,'unrolling scroll'),(522185,'shot',4.9,'roll of paper unfurled')],
'arc':[(675760,'bed',8,'Tesla coil sparking and humming'),(415962,'bed',8,'high-voltage discharge'),(245942,'bed',8,'electric arcs and static')],
'sun-rumble':[(184313,'bed',15,'deep trembling rumble'),(641055,'bed',15,'long thunder roll with rain'),(675740,'shot',16,'volcano explosion and rumble','whole')],
'room-tone':[(329569,'bed',15,'quiet bedroom room tone'),(454166,'bed',12,'medium-quiet room tone'),(393678,'bed',15,'quiet large room')],
}
def fetch(i):
    g=glob.glob(f'_tmp/raw/*-{i}.ogg')
    return g[0] if g else None
def decode(f):
    return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','quiet','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
def envf(x,ms=5):
    n=SR*ms//1000; m=np.abs(x).max(1); return np.sqrt((m[:len(m)//n*n].reshape(-1,n)**2).mean(1))+1e-9
def shot(x,maxs,which):
    e=envf(x); db=20*np.log10(e/e.max()); floor=np.percentile(db,10)
    on=db>max(-32,floor+10); ev=[]; k=0
    while k<len(on):
        if on[k]:
            a=k; last=k
            while k<len(on) and k-last<60: 
                if on[k]: last=k
                k+=1
            ev.append((a,last+1))
        k+=1
    ev=[v for v in ev if db[v[0]:v[1]].max()>-18]
    if which=='first': a,b=ev[0]
    elif which=='longest': a,b=max(ev,key=lambda v:v[1]-v[0])
    elif which=='whole': a,b=ev[0][0],len(e)
    else: a,b=max(ev,key=lambda v:(e[v[0]:v[1]]**2).sum())
    pk=db[a:b].max(); th=max(pk-40,floor+4)
    while a>0 and db[a-1]>th: a-=1
    while b<len(db) and (db[b:b+20]>max(pk-48,floor+3)).any() and (b-a)*.005<maxs: b+=1
    s=max(0,a*240-240); return x[s:min(b*240,s+int(maxs*SR))]
def bed(x,L,which):
    e=envf(x,50); db=20*np.log10(e); n=min(int(L*20),len(db)-1)
    med=np.percentile(db,50)
    def cost(i):
        w=db[i:i+n]; c=w.std()+.5*max(0,w.max()-np.median(w)-8)+2*(w<med-20).mean()*10
        return c+(np.median(w)-med)*(.6 if which=='quiet' else -.15)
    i=min(range(0,max(1,len(db)-n),2),key=cost); return x[i*2400:(i+n)*2400]
if __name__=='__main__':
    os.makedirs('sfx',exist_ok=True); K=[]
    for role,L in P.items():
        for k,row in enumerate(L):
            i,mode,mx,label=row[:4]; which=row[4] if len(row)>4 else None
            f=fetch(i)
            if not f: print('MISSING',role,i); continue
            x=decode(f); y=(x[int(mx[0]*SR):int(mx[1]*SR)] if mode=='cut' else (shot if mode=='shot' else bed)(x,mx,which)).copy()
            fi=int((.002 if mode=='shot' else .25)*SR); fo=int(min(len(y)/SR*.2,.15 if mode=='shot' else .5)*SR)
            y[:fi]*=np.linspace(0,1,fi)[:,None]; y[-fo:]*=np.linspace(1,0,fo)[:,None]
            y*=10**(-3/20)/max(np.abs(y).max(),1e-9)
            src_peak=20*np.log10(np.abs(x).max()+1e-9)
            n=f'sfx/{role}-{chr(97+k)}.wav'; sf.write(n,y,SR,subtype='PCM_24')
            e=envf(y,1); db=20*np.log10(e/e.max()); on=int(np.argmax(db>-20)); 
            j=on+int(np.argmax(db[on:on+600]>-6)) if (db[on:on+600]>-6).any() else int(db.argmax())
            s=F[i]; K.append(dict(file=n,role=role,label=label,id=i,title=s['title'],author=s['author'],page=s['page'],licence='CC0 1.0',mode=mode,attack_ms=j,onset_ms=on,peak_ms=int(db.argmax()),length=round(len(y)/SR,2)))
    json.dump(K,open('tools/kit.json','w'),indent=0); print(len(K))
