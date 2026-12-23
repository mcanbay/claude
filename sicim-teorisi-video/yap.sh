#!/bin/bash
# kareleri çizer, sesi ve müziği karıştırır, sicim-teorisi.mp4 üretir
set -e; cd "$(dirname "$0")"; export OUT=${OUT:-cikti}
(echo -n 'const KEL='; cat ses/kelimeler.json) > kelimeler.js
[ -n "$SES_YALNIZ" ] || node render.js film
python3 - "$OUT" <<'P'
import json,subprocess,sys
o=sys.argv[1];z=json.load(open(f'{o}/zaman.json'));T=z['T'];inp=[];f=[];n=[]
for k,s in enumerate(z['tl']):
    inp+=['-i',f"ses/{s['i']:02d}.mp3"];d=int(s['ses']*1000)
    f.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={d}|{d}[v{k}]");n.append(f'[v{k}]')
inp+=['-i','ses/00.mp3'];k=len(n)
f.append(''.join(n)+f"amix=inputs={k}:normalize=0,highpass=f=70,loudnorm=I=-16:TP=-2:LRA=8,aresample=48000,apad,atrim=0:{T},asplit[voc][sc]")
f.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{T},loudnorm=I=-27:TP=-6,aresample=48000,afade=t=in:d=1.5,afade=t=out:st={T-4}:d=4[m]")
f.append("[m][sc]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[md]");f.append("[voc][md]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]")
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','[a]','-ar','48000',f'{o}/ses.wav'],check=True)
ts=lambda x:'%02d:%02d:%02d,%03d'%(x//3600,x%3600//60,x%60,x*1000%1000)
open('sicim-teorisi.srt','w').write('\n'.join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i,(a,b,t) in enumerate(z['caps'])))
P
ffmpeg -y -loglevel error -f concat -safe 0 -i $OUT/liste.txt -i $OUT/ses.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart sicim-teorisi.mp4
