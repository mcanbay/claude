"""İşlenmiş ses/s_*.mp3 dosyalarında her cümlenin başladığı anı kelime zamanlarından bulur -> baslar.json
   python3 cumle_bas.py <whisper_model_klasoru>"""
import sys,os,re,json,difflib,subprocess,numpy as np
from faster_whisper import WhisperModel
K=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(K+'/replikler.json')); w=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=3); O={}
ac=lambda f: np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
sade=lambda s: re.sub(r'[^a-zçğıöşü0-9]','',s.replace('İ','i').replace('I','ı').lower().replace('â','a'))
for q in 'on':
    for k,v in R[q].items():
        C=[c.strip() for c in re.findall(r'[^.?!]+[.?!]+',v[0])]
        if len(C)<2: continue
        s,_=w.transcribe(ac(f'{K}/../ses/s_{k}.mp3'),language='tr',beam_size=3,word_timestamps=True,initial_prompt=v[0]); W=[x for g in s for x in g.words]
        har=[];an=[]
        for x in W:
            for h in sade(x.word): har.append(h);an.append(x.start)
        A=''.join(sade(c) for c in C);B=''.join(har); m=difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks(); out=[0];p=0
        for c in C[:-1]:
            p+=len(sade(c)); t=None
            for a,b,n in m:
                if n and a<=p<a+n: t=an[b+p-a];break
            out.append(None if t is None else round(max(0,t-.05),2))
        O[k]=out
json.dump(O,open(K+'/baslar.json','w')); print(json.dumps(O))
