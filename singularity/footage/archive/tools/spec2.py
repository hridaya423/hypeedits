import json
exec(open('tools/spec1.py').read().split('L=')[0])
P='Public domain (NASA media usage guidelines; US government work, credit NASA)'
def N(id,slug,key,nid,ss,what,tags,credit='NASA',**kw):
    from urllib.parse import quote
    return S(id,slug,f'raw/{key}.mp4',ss,what,tags,'https://images.nasa.gov/details/'+quote(nid),P,credit,**kw)
art3='KSC-20260401-MH-CSH01-0001-Artemis_III_Launch-M19183'; wb='KSC-20221116-MH-GEB01-Artemis_I_Launch_Video_WB-57-WON_3328855'
fl='GSFC_20160426_SDO_m12224_SolarFlare_4K'; bh='GSFC_20181002_SMBH_m13043_Simulation'; bu='GSFC_20160624_SDO_m12292_Bursts'
A11=dict(src='raw/a11.ogv',page='https://commons.wikimedia.org/wiki/File:Apollo_11_launch,_video_of_engines_at_500_fps_(camera_E-8).ogv')
def E8(id,slug,ss,what,tags,**kw): return S(id,slug,A11['src'],ss,what,tags,A11['page'],P,'NASA / Kennedy Space Center, camera E-8',**kw)
specs=[
 E8('B01','saturn5-fireball-bloom',22,'Saturn V ignition: black and orange fireball filling the frame','saturn ignition fireball flame burst',speed=5,rating=5),
 E8('B02','saturn5-engines-light',120,'Saturn V F-1 engines lighting into a white-gold blaze','saturn engine ignition blaze launch',speed=12,rating=5,motion='burst',dark=False),
 E8('B03','saturn5-sparks-debris',76,'Sparks and debris spraying off the pad around the Saturn V','saturn sparks debris smoke pad',speed=6,rating=4,motion='up'),
 N('B04','sls-ignition-pad','art3',art3,25,'SLS engines ignite on the pad at dusk, flame and steam burst','rocket ignition flame steam pad',speed=6,rating=4,circle=None,motion='burst',zoom=1.5,x=.35,y=1),
 N('B05','sls-liftoff-pillar','art3',art3,37,'SLS climbing on a blinding pillar of flame','rocket liftoff flame pillar rise',speed=5,rating=5,motion='up',zoom=1.25,x=.35,y=.6),
 N('B06','sls-liftoff-wide','cause','KSC ART II Cause Way Launch low angle',40,'Silhouette wide shot: rocket climbs on fire over the water','rocket launch rise plume water',speed=8,dur=1.3,rating=4,motion='up',zoom=1.7,x=.55,y=.25),
 N('B07','pad-fireball-from-air','wb57',wb,199,'Launch seen from an aircraft: a round orange-white fireball on the pad','rocket launch fireball above round glow',speed=4,rating=5,circle=[.55,.55,.2],pre='crop=iw*0.7:ih*0.86:iw*0.15:ih*0.12'),
 N('B08','rocket-streak-from-above','wb57',wb,260,'Rocket and plume tearing diagonally across the frame, seen from above','rocket plume streak diagonal fly',speed=5,rating=5,motion='right',pre='crop=iw*0.75:ih*0.86:iw*0.125:ih*0.12'),
 N('B09','booster-separation','wb57',wb,755,'Boosters peel away from the core, three comets in black','rocket stage separation boosters split',speed=9,dur=1.4,rating=5,motion='burst',pre='crop=iw*0.75:ih*0.86:iw*0.125:ih*0.12'),
 N('B10','infrared-rocket-twin-plumes','wb57',wb,858,'Black and white tracking view of rocket with twin booster plumes','rocket infrared plume monochrome climb',speed=4,rating=4,motion='up',dark=False,pre='crop=iw*0.6:ih*0.86:iw*0.2:ih*0.12'),
 N('B11','orion-stage-separation','icps','jsc2022m000272_Artemis_I_Orion_ICPS_Separation_Hi-Res',29.6,'Upper stage drops away from Orion beside the solar array','stage separation spacecraft drift split',speed=2.5,dur=1.2,rating=4,motion='up'),
 N('C01','reentry-plasma','reent','art001m1203451716',285,'Re-entry seen through the capsule window: plasma streaks rush outward','reentry plasma streaks window rush',speed=6,rating=5,motion='out'),
 N('C02','reentry-fireball-trail','gopr','GOPR1149',638,'Capsule window as re-entry fire ball swirls above the Earth limb','reentry fire swirl earth window',speed=8,rating=4,dark=False,motion='burst'),
 N('C03','orion-parachutes','reent','art001m1203451716',1288,'Three striped round parachutes snapping open overhead','parachute open round striped three',speed=5,rating=4,circle=[.33,.3,.13],dark=False,motion='spin'),
 N('C04','sun-disc-amber','flare',fl,7,'Whole solar disc in amber wavelength','sun disc sphere flare solar',speed=4,rating=4,circle=[.5,.5,.24],motion='spin',zoom=1.3),
 N('C05','sun-disc-red','flare',fl,11.3,'Whole solar disc, red-orange wavelength, bright active regions','sun disc sphere solar',speed=3,rating=4,circle=[.5,.5,.24],motion='spin',zoom=1.3),
 N('C06','sun-disc-teal','flare',fl,16.3,'Whole solar disc in teal ultraviolet','sun disc sphere teal solar',speed=3,rating=4,circle=[.5,.5,.24],motion='spin',zoom=1.3),
 N('C07','sun-flare-erupting','flare',fl,30,'Flare loops erupting at the solar limb, pink wavelength','solar flare erupt loops limb',speed=6,rating=4,motion='burst'),
 N('C08','sun-flare-flash-teal','flare',fl,42,'Solar flare flashing white on a teal sun','solar flare flash burst sun',speed=2.3,rating=4,motion='burst'),
 N('C09','sun-prominence-eruption','bursts',bu,11.7,'Red prominence whipping off the limb of the sun','sun prominence eruption limb red',speed=1.5,rating=4,motion='left',circle=None),
 N('C10','eclipse-diamond-ring','bursts',bu,21.3,'Diamond ring: sun blazing from behind a dark disc (NASA animation)','eclipse diamond ring flare disc',speed=2,rating=4,circle=[.34,.5,.07],motion='right',zoom=1.6,x=.2),
 N('C11','blackhole-pair-spiral','bh',bh,110.3,'Two black holes and their gas spirals orbiting','black hole accretion spiral orbit spin',speed=4,rating=5,circle=[.5,.5,.3],motion='spin'),
 N('C12','blackhole-purple-vortex','bh',bh,38.4,'Purple vortex of gas round two black holes','black hole vortex swirl spiral',speed=2,dur=.8,rating=5,circle=[.5,.5,.35],motion='spin'),
 N('C13','blackhole-tilted-disks','bh',bh,93.3,'Tilted orange accretion disks whirling','black hole accretion disk whirl',speed=2.5,dur=1.0,rating=4,motion='spin'),
 N('C14','moon-approach','flyby','lunarflyby_1min_2160p30',8,'Moon swelling toward camera as the terminator sweeps (NASA visualization)','moon sphere approach grow phase',credit="NASA Scientific Visualization Studio",speed=18,dur=1.5,rating=5,circle=[.54,.5,.2],motion='in'),
]
json.dump(specs,open('tools/spec2.json','w'))
