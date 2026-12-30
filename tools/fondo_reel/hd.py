import json,subprocess,os,sys,glob
D="/mnt/user-data/uploads/KIMO/Videos/1 Para editar/20261229_%s.mp4"
M={'2.mp4':'203548','6.mp4':'203618','3.mp4':'203641','4.mp4':'203823','5.mp4':'203834'}
P=json.load(open('/tmp/c/plan.json'))
for i,fr in enumerate(P['frases']):
    tot=sum(t.get('peso',1) for t in fr['tomas'])
    for j,t in enumerate(fr['tomas']):
        s=f'{i}_{j}'
        if s not in sys.argv[1:]: continue
        n=len(glob.glob(f'f/{s}/*.png')); dur=round(fr['dur']*t.get('peso',1)/tot*30)/30; v=dur/(t['fin']-t['ini'])
        os.makedirs(f'hd/{s}',exist_ok=True)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(t['ini']),'-t',str(t['fin']-t['ini']),'-i',D%M[t['clip']],'-an','-vf',f'setpts={v:.5f}*(PTS-STARTPTS),fps=30,scale=1440:2560:flags=area,tpad=stop_mode=clone:stop_duration=1','-frames:v',str(n),'-q:v','2',f'hd/{s}/%04d.jpg'])
        print(s,n,len(os.listdir(f'hd/{s}')),flush=True)
