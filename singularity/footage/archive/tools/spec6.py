import json
exec(open('tools/spec1.py').read().split('L=')[0])
P='Public domain (NASA media usage guidelines; US government work, credit NASA)'
s4={x['id']:x for x in json.load(open('tools/spec4.json'))}; s5={x['id']:x for x in json.load(open('tools/spec5.json'))}
def m(i,**k): x=dict(s5.get(i) or s4[i]); x.update(k); return x
ISS='https://images.nasa.gov/details/jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition'
def I(id,slug,f,ss,what,tags,**kw): return S(id,slug,f'raw/{f}.mp4',ss,what,tags,ISS,P,'NASA / ISS Expedition 67-68 crews',**kw)
def A(id,slug,f,ident,ss,what,tags,cred,lic='Public domain (item licenceurl on archive.org, Prelinger Archives)',**kw):
    kw.setdefault('m',0.025); return S(id,slug,f'raw/{f}.mp4',ss,what,tags,'https://archive.org/details/'+ident,lic,cred,**kw)
PJ=('16mmMoti1961_2','US Air Force training film TF 1-5421a (1961), Prelinger Archives')
AM=('america_marching_on','America Marching On, Prelinger Archives')
specs=[
 m('D11',dur=.7,speed=.8,pre='delogo=x=280:y=110:w=40:h=24'),m('D06',dur=1.0),m('D15',pre='delogo=x=292:y=286:w=44:h=22'),
 I('S01','aurora-over-limb','iss510',14.5,'Green and red aurora rippling along the limb from the space station','aurora ribbon glow orbit earth',speed=4,rating=5,motion='right'),
 I('S02','earth-night-lights-orbit','iss120',5,'Night Earth from orbit rolling past with lights under clouds','earth night city lights orbit rush',speed=8,rating=4,motion='down'),
 I('S03','orbital-dawn-flash','iss726',8,'Thin blue limb igniting into a white dawn blade','sunrise limb flash dawn orbit',speed=3.5,dur=1.0,rating=5,motion='burst'),
 S('S04','jupiter-globe-turning','raw/jup.mp4',135.9,'Whole Jupiter globe with the red spot turning on black','jupiter planet globe spin sphere','https://images.nasa.gov/details/GSFC_20190808_HST_m13279_Jupiter',P,'NASA Goddard / Hubble (credit NASA, ESA)',dur=.9,speed=2,rating=4,circle=[.5,.5,.29],motion='spin',zoom=1.25),
 A('G01','muybridge-galloping-horse','muy','0882_Muybridge_Motion_Picture_Experiments_13_53_57_00',40.5,'Muybridge galloping horse and rider flickering on a screen','horse gallop run silhouette motion','Prelinger Archives (Muybridge motion picture experiments)',lic='Public domain (Prelinger Archives collection; Muybridge images are pre-1900)',speed=2,rating=3,motion='left',pre='crop=176:104:282:160'),
 A('G02','projector-reels-lens','proj',PJ[0],67,'Film projector with twin spoked reels and lens','projector reels lens film spin',PJ[1],speed=2,rating=4,circle=[.47,.25,.14],motion='spin',y=.2),
 A('G03','projector-film-rollers','proj',PJ[0],866.5,'Film threading over round projector rollers close-up','projector rollers film thread',PJ[1],speed=2,rating=3,motion='spin'),
 A('G04','crowd-legs-walking','amo',AM[0],380.3,'Legs of a crowd striding past on a sunlit pavement','crowd legs walk march street',AM[1],speed=1.3,rating=4,motion='left',dark=False),
 A('G05','traffic-from-above','amo',AM[0],461.5,'1930s cars crossing a street seen from high above','street traffic cars cross city',AM[1],speed=1.5,rating=3,motion='right',dark=False),
]
json.dump(specs,open('tools/spec6.json','w'))
