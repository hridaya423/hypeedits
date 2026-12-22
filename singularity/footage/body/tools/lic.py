import sys,json,subprocess,re,time,os
db=json.load(open('raw/mix.json'))
ok=json.load(open('raw/lic.json')) if os.path.exists('raw/lic.json') else {}
def get(u):
    r=subprocess.run(['curl','-sL','-m','30','-A','footage-research','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf8','ignore')
    b,c=r.rsplit('\n',1);return b,c
for i in sys.argv[1:]:
    if i in ok: print(i,ok[i]);continue
    b,c=get(f"https://mixkit.co/free-stock-video/{db[i][0]}/")
    if c=='429': print("429 at",i);break
    m=re.findall(r'data-license="(video\w+)"',b)
    ok[i]=m[0] if m else c
    print(i,ok[i],flush=True);json.dump(ok,open('raw/lic.json','w'));time.sleep(4)
