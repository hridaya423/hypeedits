import sys,json,subprocess,re,time
res={}
for q in sys.argv[2:]:
    s=subprocess.run(['curl','-sL','-m','40','-A','footage-research',f"https://coverr.co/s?q={q}"],capture_output=True).stdout.decode('utf8','ignore')
    sl=[x for x in dict.fromkeys(re.findall(r'cdn\.coverr\.co/videos/(coverr-[a-z0-9-]+)/',s)) if 'premium' not in x][:10]
    res[q]=sl;print(q,len(sl));time.sleep(1.5)
json.dump(res,open(sys.argv[1],'w'))
