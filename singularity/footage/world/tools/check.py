import json,subprocess,os
m=json.load(open('manifest.json'));bad=[]
for x in m:
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',x['file']]))
    v=j['streams'][0];d=float(j['format']['duration'])
    if not(len(j['streams'])==1 and v['width']==1920 and v['height']==1080 and v['r_frame_rate']=='30/1' and v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and 0.69<=d<=2.01): bad.append((x['id'],v['width'],v['r_frame_rate'],d))
files={x['file'] for x in m}
print(len(m),'clips; bad:',bad,'; orphans:',[f for f in os.listdir('clips') if 'clips/'+f not in files],'; circles:',sum(bool(x['circle']) for x in m))
