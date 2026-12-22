import json,sys,subprocess,os
sys.path.insert(0,'tools'); from screen import *
C={c['id']:c for c in json.load(open('tools/candidates.json'))}
ids='640660 492008 310081 558464 612687 458998 643334 494436 108871 340113 144100 159044 652645 629023 434616 448356 584547 190481 620581 182190 174725 649769 114090 333445 603540 283713 132390 113981 492113 16296 588461 589117'.split()
if __name__=='__main__':
    L=[C[i] for i in ids if i in C and not os.path.exists(f'_tmp/{i}.mp3')]
    list(ThreadPoolExecutor(10).map(fetch,L))
    R=[r for r in ProcessPoolExecutor(8).map(analyse,L) if r]
    S=json.load(open('tools/screen.json')); I={r['id']:r for r in S}
    for r in R:
        r['ok']=True; r['rank']=I.get(r['id'],{}).get('rank',0)
    ids2={r['id'] for r in R}
    new=R+[r for r in S if r['id'] not in ids2]; json.dump(new,open('tools/screen.json','w'),indent=0)
    for r in R: print(r['id'],r['cid'],r['bpm'],r['drop'],r['jump'],r['ljump'],r['post'],r['name'][:30])
    print('N',len(R))
