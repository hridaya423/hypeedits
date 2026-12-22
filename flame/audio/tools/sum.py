import json
o=json.load(open('tools/listen.json'));A={r['id']:r for r in json.load(open('tools/screen.json'))}
for i,v in o.items():
    r=A.get(i); 
    if not r: continue
    z={x['query'].split()[1 if x['query'].startswith('a ') else 0]:x['z'] for x in v['m']['results']}
    q=[x['z'] for q_ in ['massive dark','epic awe','drum and','happy','rapping','cheesy'] for x in v['m']['results'] if q_ in x['query']]
    mh=lambda d:', '.join(f"{t['term'][:30]} {t['z']:.1f}" for t in d['music_hints'][:4])
    print(i,r['cid'],r['bpm'],r['name'][:30],'| trap/awe/dnb/happy/voc/cheese',' '.join(f'{a:.1f}' for a in q),'|',mh(v['d']),'| PRE',mh(v['p']))
