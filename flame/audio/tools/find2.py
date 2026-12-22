from earshot import api
import glob,json
J=[(573035,'a long hard blow of breath'),(689632,'a long hard blow of breath'),(740092,'a gas burner catching with a whoomph of flame'),(108842,'a gas burner catching with a whoomph of flame'),(169449,'a gas burner catching with a whoomph of flame'),(390160,'a gas burner catching with a whoomph of flame'),(851594,'a gas burner catching with a whoomph of flame'),(204531,'a candle flame fluttering'),(680475,'a candle flame fluttering')]
for i,q in J:
    g=glob.glob(f'_tmp/raw/*-{i}.ogg')
    if not g: print('none',i); continue
    r=api.find(g[0],q,top=3)
    print(i,q,'->',r.get('summary','')[:600])
