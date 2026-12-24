"""Ham konuşma kayıtlarını kırpar, seviyeler, cümle başlarını bulur; ses/s_*.mp3 ve replik.js yazar.
   python3 konusma_isle.py <ham_klasor> [--sina <whisper_model>]"""
import sys,os,re,json,subprocess,glob,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
K=os.path.dirname(os.path.abspath(__file__)); KOK=os.path.dirname(K); ham=sys.argv[1]
R=json.load(open(K+'/replikler.json')); SEC=json.load(open(K+'/secim.json')) if os.path.exists(K+'/secim.json') else {}
GOR={"On dört Mart iki bin otuz dört.":"14 Mart 2034.","Dört bin üç yüz seksen üç kez.":"4.383 kez."}
SAFAK=json.load(open(K+'/safak.json')) if os.path.exists(K+'/safak.json') else [28.3,54.3,80.3]
def zarf(x,sr,w=.02): n=int(w*sr); e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same')); return e
def kirp(x,sr,pay=(.03,.18)):
    e=zarf(x,sr); th=max(.0035,e.max()*.035); i=np.where(e>th)[0]
    a=max(0,i[0]-int(pay[0]*sr)); b=min(len(x),i[-1]+int(pay[1]*sr)); x=x[a:b].copy(); f=int(.012*sr); g=int(.12*sr); x[:f]*=np.linspace(0,1,f); x[-g:]*=np.linspace(1,0,g); return x
def seviye(x,sr,hedef=.115):
    x=sosfilt(butter(2,70/(sr/2),'high',output='sos'),x); e=zarf(x,sr,.05); r=np.sqrt((x[e>e.max()*.12]**2).mean()); x=x*hedef/r; return np.tanh(x*1.05)/1.05*.95
def baslar(x,sr,cum):
    if len(cum)==1: return [0]
    e=zarf(x,sr,.03); s=e<max(.004,np.median(e)*.22); bos=[];i=0
    while i<len(s):
        if s[i]:
            j=i
            while j<len(s) and s[j]: j+=1
            if (j-i)/sr>.09 and i>0 and j<len(s): bos.append((i,j))
            i=j
        else: i+=1
    top=sum(map(len,cum)); bek=np.cumsum([len(c) for c in cum])[:-1]/top*len(x); out=[0]; son=0
    for k,b in enumerate(bek):
        A=[(((j-i)/sr)*1.6-abs((i+j)/2-b)/sr*.9,j) for i,j in bos if j>son+.25*sr]
        j=max(A)[1] if A else int(b); out.append(round(max(0,j/sr-.06),2)); son=j
    return out
def yaz(k,x,sr): sf.write('/tmp/_s.wav',x,sr); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/_s.wav','-ac','1','-ar','44100','-b:a','80k',f'{KOK}/ses/s_{k}.mp3'],check=True)
BAS=json.load(open(K+'/baslar.json')) if os.path.exists(K+'/baslar.json') else {}
CUM={};SURE={};eksik=[]
for w in 'on':
    for k,v in R[w].items():
        CUM[k]=[GOR.get(c,c) for c in re.findall(r'[^.?!]+[.?!]+',v[0])]; CUM[k]=[c.strip() for c in CUM[k]]; CUM[k]=[GOR.get(c,c) for c in CUM[k]]
        f=f'{ham}/{k}{SEC.get(k,"")}.wav'
        if not os.path.exists(f): eksik.append(k); SURE[k]={'s':round(1+len(v[0])*.075,2),'c':[round(sum(map(len,CUM[k][:i]))*.075,2) for i in range(len(CUM[k]))]}; continue
        x,sr=sf.read(f); x=seviye(kirp(x,sr),sr,.115 if w=='o' else .125); yaz(k,x,sr); SURE[k]={'s':round(len(x)/sr,2),'c':[h if b is None else b for h,b in zip(baslar(x,sr,CUM[k]),BAS.get(k) or [None]*9)]}
for i in (1,2,3,4,6,7,8):   # kalabalık: her kayıttan üç "hayır"
    f=f'{ham}/k{i}{SEC.get("k%d"%i,"")}.wav'
    if not os.path.exists(f): eksik.append(f'k{i}'); continue
    x,sr=sf.read(f); x=seviye(kirp(x,sr),sr,.12); e=zarf(x,sr,.04); s=e>e.max()*.07; par=[];i0=None
    for n in range(0,len(s),64):
        if s[n] and i0 is None: i0=n
        if i0 is not None and (not s[n]):
            if par and (i0-par[-1][1])/sr<.10: par[-1][1]=n
            else: par.append([i0,n])
            i0=None
    if i0 is not None: par.append([i0,len(s)])
    par=[p for p in par if (p[1]-p[0])/sr>.18]; print(f'k{i}',[(round(a/sr,2),round(b/sr,2)) for a,b in par])
    for h,p in zip('abc',(par*3)[:3] if par else []): yaz(f'k{i}{h}',kirp(x[max(0,p[0]-int(.04*sr)):p[1]+int(.12*sr)],sr),sr)
open(KOK+'/replik.js','w').write('// konusma_isle.py yazdı: altyazı cümleleri, süreler ve cümle başları (sn)\nconst CUMLE = '+json.dumps(CUM,ensure_ascii=False,indent=1)+';\nconst SURE = '+json.dumps(SURE)+';\nconst SAFAK = '+json.dumps(SAFAK)+';  // final müziğinin dönüm anları\n')
print('eksik',eksik); print('toplam',round(sum(v['s'] for v in SURE.values())),'sn')
