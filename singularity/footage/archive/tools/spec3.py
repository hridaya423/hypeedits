import json
a={x['id']:x for x in json.load(open('tools/spec2.json'))}
def mod(i,**k): x=dict(a[i]); x.update(k); return x
eq='eq=contrast=1.45:gamma=0.8:saturation=1.3'
out=[mod('C12',zoom=1.28,y=1,dur=.8),mod('C13',zoom=1.28,y=1),
 mod('C06',ss=16.2,speed=2.3),mod('B09',ss=765,speed=7,dur=1.3),mod('B10',ss=860,speed=2.5,rating=3,pre='crop=iw*0.6:ih*0.86:iw*0.2:ih*0.12,eq=contrast=1.4:gamma=0.75'),
 mod('C01',pre=eq,rating=3,dark=False),mod('C02',pre=eq,rating=3),mod('C03',pre=eq)]
json.dump(out,open('tools/spec3.json','w'))
