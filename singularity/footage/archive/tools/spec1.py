import json
def S(id,slug,src,ss,what,tags,page,lic,credit,best=6,circle=None,dark=True,motion='burst',rating=4,**kw):
    return dict(id=id,slug=slug,src=src,ss=ss,what=what,tags=tags.split(),source_url=page,licence=lic,credit=credit,best_frame=best,circle=circle,dark=dark,motion=motion,rating=rating,**kw)
L='Public domain / CC0 1.0 (item licenceurl on archive.org; US DOE government work)'
def doe(name,id,slug,ss,what,tags,**kw):
    ident={'teapot':'0800017','damage':'0800014','redwing':'0800019'}[name]
    kw.setdefault('m',0.05)
    return S(id,slug,'doe:'+name,ss,what,tags,f'https://archive.org/details/gov.doe.{ident}',L,'U.S. Department of Energy, nuclear test film',**kw)
specs=[
 doe('teapot','A01','fireball-dome',1176.6,'Huge nuclear fireball dome over desert floor','nuclear fireball glow swell dome sun',speed=2,rating=5,circle=[.5,.45,.3],y=.3),
 doe('teapot','A02','fireball-smoke-trails',1337.3,'Night nuclear fireball rolling into mushroom with smoke rocket trails','nuclear mushroom fireball rise night',speed=4,rating=5,y=.6),
 doe('teapot','A03','fireball-horizon-rise',1442.3,'White-hot fireball bursting up from bottom of frame','nuclear fireball rise flash horizon',speed=2.5,rating=4,circle=[.5,.93,.1],motion='up',y=.9),
 doe('teapot','A04','ground-burst-spikes',439,'Underground nuclear burst throwing spikes of earth','explosion burst dirt spikes erupt',speed=4,dark=False,rating=4,y=.6),
 doe('teapot','A05','ring-cloud',1731.2,'Perfect ring-shaped nuclear cloud in the sky','nuclear ring cloud circle smoke torus',speed=3,rating=5,circle=[.47,.5,.2],dark=False,motion='burst'),
 doe('teapot','A06','shaft-rings-tunnel',248,'Looking into a corrugated steel shaft, concentric rings','tunnel rings shaft circle steel',speed=1,rating=3,circle=[.5,.85,.3],motion='still',y=.8),
 doe('damage','A07','blast-hits-jeeps',642,'Shock wave throwing vehicles across the desert','shockwave blast truck smash dust',speed=1.3,rating=5,motion='right'),
 doe('damage','A08','blast-bends-pines',972,'Shock wave bending a pine forest','shockwave trees bend forest wind',speed=1.5,rating=5,motion='right'),
 doe('damage','A09','blast-strikes-building',284,'Shock wave smashing a structure into smoke and debris','shockwave house explode debris smoke',speed=1.3,dur=1.3,rating=5,motion='right'),
 doe('damage','A10','blast-tears-house',48.6,'Blast ripping the roof off a test house','shockwave house collapse roof tear',speed=1.2,dur=1.0,rating=5,dark=False,motion='right'),
 doe('damage','A11','house-heat-flash',266.2,'Test house lit by the thermal flash then swallowed in smoke','house flash smoke nuclear',speed=1.5,rating=4,motion='burst'),
 doe('damage','A12','blast-smoke-wall',263.8,'Blast wave wall of smoke hurling debris past a post','shockwave smoke debris blast',speed=1.3,rating=4,motion='right'),
 doe('redwing','A13','dome-shockwave-island',693,'Hemispherical fireball dome with shock ring seen from the air','nuclear dome shockwave ring island expand',speed=4,rating=5,circle=[.5,.55,.12],dark=False,dur=1.4),
 doe('redwing','A14','fireball-cloud-bands',796,'Blazing round fireball banded by condensation clouds at night','nuclear fireball round glow sphere clouds',speed=4,rating=5,circle=[.47,.45,.2]),
 doe('redwing','A15','fireball-flat-halo',822,'Small fireball under a flat halo cloud over the sea','nuclear fireball halo ring sea',speed=3,rating=4,circle=[.5,.72,.07]),
]
json.dump(specs,open('tools/spec1.json','w'))
