import json,os,glob,re
from earshot import api
Q={'match':'a match being struck and flaring into flame, close up','flutter':'a small candle flame fluttering close to the microphone','buffet':'a flame buffeted and flapping in a gust of wind','blow':'a person blowing out a candle with a puff of breath','hiss':'a flame being extinguished with a short hiss and sizzle','ember':'quiet glowing embers crackling very close','heart':'a slow deep heartbeat','suck':'a reverse air whoosh sucking inward, a deep inhale','fireball':'a huge fireball ignition whooshing into flames','roar':'a large sustained roaring fire','gas':'a gas burner igniting with a soft whoomph','rocket':'a rocket engine igniting and roaring','sub':'a deep sub bass impact boom','impact':'a heavy metal or stone impact with a long ringing tail','paper':'old parchment paper unrolling and crackling','arc':'an electric arc buzzing and crackling','rumble':'a very low deep rumble','room':'a very quiet room tone'}
F={ (x['role'],x['id']):x for x in json.load(open('tools/found.json'))}
bad=re.compile(r'synth|generated|audacity gener|fl studio|vst|8.?bit|cartoon|moan|sexy|kiss',re.I)
out={}
for role,q in Q.items():
    fs=[f"_tmp/raw/{role}-{i}.ogg" for (r,i),x in F.items() if r==role and not bad.search(x['title']+' '+x['desc'])]
    fs=[f for f in fs if os.path.exists(f)]
    r=api.rank(fs,q,top=10)
    out[role]=r
    if role=='match': print(json.dumps(r,default=str)[:1500])
    json.dump(out,open('tools/rank.json','w'),default=str)
