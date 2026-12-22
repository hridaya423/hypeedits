import sys,json,subprocess,urllib.parse,re,time
def api(q):
    u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(q)
    for n in range(3):
        d=subprocess.run(['curl','-sL','-m','40','-A','footage-research/1.0 (generic)',u],capture_output=True).stdout
        try:
            j=json.loads(d)
            if "error" in j: print(j["error"].get("code"));time.sleep(20);continue
            return j
        except Exception: print("limited, wait");time.sleep(45)
    return {}
for s in sys.argv[1:]:
    r=api(dict(action='query',format='json',generator='search',gsrsearch=s,gsrnamespace=6,gsrlimit=30,prop='imageinfo',iiprop='url|size|extmetadata'))
    print("##",s,flush=True)
    for p in sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        ii=p['imageinfo'][0];m=ii.get('extmetadata',{})
        l=m.get('LicenseShortName',{}).get('value','')
        if re.search('SA|NC|ND|GFDL',l) or not (ii.get('width') or 0)>=400: continue
        print(f"{p['title'][5:]} | {l} | {ii.get('width')}x{ii.get('height')} {ii.get('duration',0):.0f}s")
    time.sleep(6)
