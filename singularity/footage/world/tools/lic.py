import re,sys,json
db=json.load(open('tools/mixkit_lic.json')) if __import__('os').path.exists('tools/mixkit_lic.json') else {}
for f in sys.argv[1:]:
    h=open(f).read()
    for m in re.finditer(r'"@id":"https://mixkit\.co/free-stock-video/[a-z0-9-]+-(\d+)/#video".{0,900}?"copyrightNotice":"([^"]*)"',h,re.S):
        db[m.group(1)]=m.group(2)
json.dump(db,open('tools/mixkit_lic.json','w'))
print(db)
