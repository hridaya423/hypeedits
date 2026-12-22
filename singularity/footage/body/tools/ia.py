import sys,json,subprocess,urllib.parse
for q in sys.argv[1:]:
    u="https://archive.org/advancedsearch.php?"+urllib.parse.urlencode([('q',f'({q}) AND mediatype:movies AND (collection:prelinger OR collection:fedflix OR collection:usnationalarchives OR collection:nlm OR collection:medicalheritagelibrary)'),('fl[]','identifier'),('fl[]','title'),('fl[]','collection'),('rows','15'),('output','json')])
    d=subprocess.run(['curl','-sL','-m','40','-A','footage-research',u],capture_output=True).stdout
    print('##',q,' || '.join(f"{x['identifier']}={x.get('title','')[:50]}" for x in json.loads(d)['response']['docs']))
