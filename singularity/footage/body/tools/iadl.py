import sys,json,subprocess
for short,i in (a.split('=') for a in sys.argv[1:]):
    d=json.loads(subprocess.run(['curl','-sL','-m','40','-A','footage-research',f"https://archive.org/metadata/{i}"],capture_output=True).stdout)
    fs=[f['name'] for f in d['files'] if f['name'].endswith('.mp4') and '512kb' not in f['name'] and int(f.get('size',0))<400e6]
    subprocess.run(['curl','-sfL','-m','250','-A','footage-research','-o',f'raw/ia_{short}.mp4',f'https://archive.org/download/{i}/{fs[0]}'])
    print(short,fs[0],d['metadata'].get('licenseurl'),d['metadata'].get('collection'))
