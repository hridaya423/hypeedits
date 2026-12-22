import sys,json,subprocess
for i in sys.argv[1:]:
    d=json.loads(subprocess.run(['curl','-sL','-m','40','-A','footage-research',f"https://archive.org/metadata/{i}"],capture_output=True).stdout)
    m=d.get('metadata',{})
    print('##',i,'|',m.get('licenseurl'),'|',m.get('rights','')[:80],'|',m.get('collection'))
    print('  ',[(f['name'],int(f.get('size',0))//1000000,f.get('width'),f.get('height'),f.get('length')) for f in d.get('files',[]) if f['name'].lower().endswith(('.mp4','.mov','.mpeg','.mpg','.ogv'))])
