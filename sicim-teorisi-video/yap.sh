#!/bin/bash
# kareleri çizer, müziği sentezler, sesi karıştırır, sicim-teorisi.mp4 üretir
set -e; cd "$(dirname "$0")"; export OUT=${OUT:-cikti}
(echo -n 'const KEL='; cat ses/kelimeler.json) > kelimeler.js
[ -n "$SES_YALNIZ" ] || node render.js film
python3 - "$OUT" <<'P'
import json,subprocess,sys,re
o=sys.argv[1];z=json.load(open(f'{o}/zaman.json'));T=z['T'];inp=[];f=[];n=[]
def lufs(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
subprocess.run([sys.executable,'muzik.py',str(T),f'{o}/muzik.wav'],check=True)
# yalnızca sabit kazanç: otomatik seviye/sıkıştırma arka planı kabarttığı için kullanılmaz
for k,s in enumerate(z['tl']):
    p=f"ses/{s['i']:02d}.flac";inp+=['-i',p];d=int(s['ses']*1000)
    f.append(f"[{k}:a]highpass=f=65,volume={-19.5-lufs(p):.2f}dB,aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={d}|{d}[v{k}]");n.append(f'[v{k}]')
inp+=['-i',f'{o}/muzik.wav'];k=len(n)
f.append(f"[{k}:a]volume={-35-lufs(f'{o}/muzik.wav'):.2f}dB[m]")
f.append(''.join(n)+f"[m]amix=inputs={k+1}:normalize=0:duration=longest,alimiter=limit=0.84:level=0:attack=3:release=80,atrim=0:{T}[a]")
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','[a]','-ar','48000','-c:a','pcm_s24le',f'{o}/ses.wav'],check=True)
ts=lambda x:'%02d:%02d:%02d,%03d'%(x//3600,x%3600//60,x%60,x*1000%1000)
open('sicim-teorisi.srt','w').write('\n'.join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i,(a,b,t) in enumerate(z['caps'])))
P
ffmpeg -y -loglevel error -f concat -safe 0 -i $OUT/liste.txt -i $OUT/ses.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart sicim-teorisi.mp4
