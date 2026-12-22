import json,sys,urllib.request,urllib.parse,subprocess
for arg in sys.argv[1:]:
    k,v=arg.split('=',1)
    try: j=json.load(urllib.request.urlopen('https://images-api.nasa.gov/asset/'+urllib.parse.quote(v),timeout=30))
    except Exception as e: print(k,e); continue
    u=[i['href'] for i in j['collection']['items'] if i['href'].endswith('.mp4')]
    best=[x for x in u if '~large' in x] or [x for x in u if '~orig' in x] or u
    subprocess.run(['tools/dl.sh',k,urllib.parse.quote(best[0],safe=':/~').replace('http:','https:')])
