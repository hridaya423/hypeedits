import json,glob
from earshot import api
F={(x['role'],x['id']):x for x in json.load(open('tools/found.json'))}
for e in api.rank(glob.glob('_tmp/raw/whoomph-*.ogg'),'a gas burner igniting with a deep whoomph of flame',top=8)['results']:
    x=F[('whoomph',int(e['name'].split('-')[1].split('.')[0]))]; print(x['id'],round(e['z'],1),round(x['dur'],1),x['title'][:40],'|',x['desc'][:80].replace('\n',' '))
