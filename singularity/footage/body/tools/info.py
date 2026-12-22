import sys,json,subprocess,urllib.parse,os
def api(q):
    d=subprocess.run(['curl','-sL','-m','40','-A','footage-research/1.0 (generic)',"https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(q)],capture_output=True).stdout
    return json.loads(d)
r=api(dict(action='query',format='json',titles='|'.join('File:'+t for t in sys.argv[1:]),prop='videoinfo',viprop='url|size|extmetadata|derivatives'))
db=json.load(open('raw/info.json')) if os.path.exists('raw/info.json') else {}
for p in r['query']['pages'].values():
    if 'videoinfo' not in p: print("MISSING",p['title']);continue
    v=p['videoinfo'][0];m=v['extmetadata'];t=p['title'][5:]
    db[t]=dict(url=v['url'],page=v['descriptionurl'],lic=m.get('LicenseShortName',{}).get('value'),artist=m.get('Artist',{}).get('value',''),w=v.get('width'),h=v.get('height'),size=v.get('size'),der=[(d.get('width'),d.get('src')) for d in v.get('derivatives',[])])
    print(t[:60],db[t]['lic'],v.get('width'),v.get('height'),v.get('size',0)//1000000,'MB',[d.get('width') for d in v.get('derivatives',[])])
json.dump(db,open('raw/info.json','w'))
