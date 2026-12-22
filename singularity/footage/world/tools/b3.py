import json
NASA=lambda i:('https://images.nasa.gov/details/'+i,'Public domain (US government work, NASA)')
ESO=lambda i:('https://www.eso.org/public/videos/'+i+'/','CC BY 4.0')
S=[]
def a(id,slug,src,start,dur,speed,L,credit,what,tags,circle,dark,motion,rating,best=2,pre=None):
    S.append(dict(id=id,slug=slug,src=src,start=start,dur=dur,speed=speed,source_url=L[0],licence=L[1],credit=credit,what=what,tags=tags.split(),circle=circle,dark=dark,motion=motion,rating=rating,best_frame=best,pre=pre))

import re
db=json.load(open('tools/mixkit_db.json'))
slug={'50998':'top-view-of-the-traffic-around-a-roundabout','42041':'aerial-view-of-the-nightlife-of-a-huge-city','42040':'traffic-of-a-roundabout-during-one-night'}
def mx(i):
    s=slug.get(i) or db[i]['slug']
    assert i in slug or db[i]['lic']=='Free'
    return (f'https://mixkit.co/free-stock-video/{s}-{i}/','Mixkit Stock Video Free License')
def m(id,sl,i,start,dur,speed,what,tags,circle,dark,motion,rating,best=2,pre=None):
    a(id,sl,f'raw/m{i}.mp4',start,dur,speed,mx(i),'Mixkit',what,tags,circle,dark,motion,rating,best,pre)
m('w29','tunnel-exit-arch','2026',8.2,1.6,3,'Cars racing out of a dark tunnel into a bright round arch','tunnel exit rush cars arch',[0.5,0.62,0.2],True,'in',5)
m('w30','moto-tunnel','4136',0.3,1.2,1,'Motorbike tearing through an orange tunnel, helmet in frame','tunnel speed rush motorbike',None,True,'in',5)
m('w31','moto-burst-to-daylight','4136',1.9,1.0,1,'Motorbike bursts out of the tunnel into white daylight','tunnel burst exit speed light',[0.55,0.4,0.15],False,'in',5,8)
m('w32','night-drive-hyperlapse','42038',2.4,1.4,2,'Hyperlapse driving a night road, vanishing point centred','drive hyperlapse road lights rush',None,True,'in',5)
m('w33','dashboard-night-rush','42039',0.9,1.4,2,'Night traffic rushing at the windscreen over a lit dashboard','drive hyperlapse car city',None,True,'in',4)
m('w34','roundabout-from-above','50998',1,1.4,3,'Night roundabout from straight above, a ring of lights','roundabout circle traffic aerial spin',[0.5,0.5,0.2],True,'spin',4)
m('w35','junction-light-trails','42040',2.5,1.4,4,'Lit highway junction from above with traffic streaming round','highway junction traffic aerial trails',[0.5,0.5,0.22],True,'spin',5)
m('w36','city-grid-night','42041',1,1.4,4,'Vast city grid glittering at night from high above','city grid night aerial lights',None,True,'in',4)
m('w37','shibuya-scramble','4401',7,1.4,4,'Huge crowd flooding a scramble crossing','crowd crossing swarm city walk',None,False,'burst',4)
m('w38','plane-window-clouds','4368',8,1.4,4,'Jet window: engine and wing over a sea of cloud','plane jet clouds fly window',None,False,'in',3)
m('w39','clouds-boiling','51105',1,1.4,3,'Cumulus towers churning in time-lapse','clouds timelapse billow sky',None,False,'up',3)
m('w40','spark-fountain','683',7,1.2,1,'Golden spark fountain shooting up on black','sparks shower burst fire',None,True,'up',4)
m('w41','fireworks-burst','4064',1.0,1.4,1,'Golden fireworks bursting across the whole black frame','fireworks burst explode sparks',None,True,'burst',5)
m('w42','firework-over-crowd','4157',10.8,1.4,2,'Giant white firework flaring over silhouetted beach crowd','fireworks flare crowd silhouette',[0.57,0.25,0.15],True,'burst',4)
m('w43','ink-bloom-circle','470',0.1,1.4,2,'Black ink blooming into a fuzzy disc on white','ink bloom spread circle',[0.5,0.52,0.25],False,'burst',5,8)
m('w44','ink-splat','505',0.3,1.4,2,'Black ink drops bursting outward on white','ink splat spread burst',None,False,'burst',4,8)
m('w45','ink-mirror-bloom','489',0.1,1.2,2,'Symmetrical ink blot exploding until the frame goes black','ink bloom symmetry black wipe',None,False,'out',4,6)
m('w46','water-splash','106',0.5,1.4,1,'Drops striking water, splash crowns','water drop splash crown',None,False,'burst',3)
m('w47','code-scroll-dark','1728',5.5,1.4,4,'Macro of code typing in the dark (editor autocomplete visible)','code scroll type screen',None,True,'up',3)
m('w48','eye-blink','41180',9.6,1.4,2,'Macro human eye with screen reflection, blinking','eye iris blink look',[0.53,0.48,0.09],False,'still',4,10)
m('w49','milky-way','1610',5,1.2,8,'Dense Milky Way star field','stars galaxy milkyway sky',None,True,'left',3)
m('w50','highway-rush','52452',13,1.4,4,'Empty highway curve rushing into the low sun','highway road drive speed sun',None,False,'in',3)
json.dump(S,open('tools/b3.json','w'))
