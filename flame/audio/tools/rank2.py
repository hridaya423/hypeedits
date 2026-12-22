import json,glob
from earshot import api
F={(x['role'],x['id']):x for x in json.load(open('tools/found.json'))}
for role,q in (('longblow','a long hard blow of breath'),('flicker','a flame fluttering and flapping'),('rumble2','a very low deep rumble')):
    fs=glob.glob(f'_tmp/raw/{role}-*.ogg')
    for e in api.rank(fs,q,top=7)['results']:
        i=int(e['name'].split('-')[1].split('.')[0]); x=F[(role,i)]
        print(role,i,round(e['z'],1),round(x['dur'],1),x['title'][:40],'|',x['desc'][:70].replace('\n',' '))
