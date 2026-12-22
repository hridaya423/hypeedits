import sys,json,urllib.request,urllib.parse
UA={'User-Agent':'Mozilla/5.0'}
import subprocess
def get(u): return json.loads(subprocess.run(['curl','-sSfL','--max-time','60','-A','Mozilla/5.0',u],capture_output=True,check=True).stdout)
mode=sys.argv[1]
if mode=='nasa':
    for q in sys.argv[2:]:
        d=get('https://images-api.nasa.gov/search?'+urllib.parse.urlencode({'q':q,'media_type':'video','page_size':12}))
        print('##',q)
        for i in d['collection']['items']:
            x=i['data'][0]; print(' ',x['nasa_id'],'|',x['title'][:80])
elif mode=='nasaa':
    for n in sys.argv[2:]:
        d=get('https://images-api.nasa.gov/asset/'+urllib.parse.quote(n))
        print('##',n,[urllib.parse.quote(i['href'],safe=':/%~') for i in d['collection']['items'] if i['href'].endswith(('.mp4','.mov'))])
elif mode=='ia':
    for q in sys.argv[2:]:
        d=get('https://archive.org/advancedsearch.php?'+urllib.parse.urlencode([('q',q),('fl[]','identifier'),('fl[]','title'),('fl[]','licenseurl'),('fl[]','collection'),('rows','15'),('output','json'),('sort[]','downloads desc')]))
        print('##',q)
        for x in d['response']['docs']:
            c=x.get('collection',[]); print(' ',x['identifier'],'|',str(x.get('title'))[:70],'|',(x.get('licenseurl') or '')[-25:],'|',','.join(c if isinstance(c,list) else [c])[:50])
elif mode=='iaf':
    for n in sys.argv[2:]:
        d=get('https://archive.org/metadata/'+n)
        m=d['metadata']; print('##',n,'|',m.get('licenseurl'),'|',m.get('collection'),'|',str(m.get('description'))[:200])
        for f in d['files']:
            if f['name'].lower().endswith(('.mp4','.mpeg','.mpg','.ogv','.mov','.avi','.mkv')):
                print('   ',f['name'],int(f.get('size',0))//10**6,'MB',f.get('width'),f.get('height'),f.get('length'))
elif mode=='svs':
    for q in sys.argv[2:]:
        d=get('https://svs.gsfc.nasa.gov/api/search/?'+urllib.parse.urlencode({'search':q,'limit':10}))
        print('##',q)
        for i in d['results']: print(' ',i['id'],'|',i['title'][:90])
elif mode=='svsf':
    for n in sys.argv[2:]:
        d=get('https://svs.gsfc.nasa.gov/api/%s/'%n)
        print('##',n,d['title'])
        seen=[]
        def walk(o):
            if isinstance(o,dict):
                u=o.get('url')
                if isinstance(u,str) and u.endswith(('.mp4','.mov','.webm')) and u not in seen: seen.append(u); print('   ',u,o.get('width'),o.get('height'))
                for v in o.values(): walk(v)
            elif isinstance(o,list):
                for v in o: walk(v)
        walk(d)
