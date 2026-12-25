"""Film müziği + ses efektleri + anlatım karışımı. python ses.py KOK CIKTI.wav
Müzik: özgün beste, MuseScore General (MIT) ses bankasıyla fluidsynth'te çalınır. Efektler sentezdir. Anlatım: KOK/ses/sec/0..8.wav"""
import sys,os,subprocess,struct,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
KOK,OUT=sys.argv[1:3];SR=48000;SURE=float(os.environ.get('SURE','51.5'));N=int((SURE+1.5)*SR);BAR=3.48;rg=np.random.default_rng(1);E=[]   # (t,sür,kanal,nota,vel)
def nota(t,s,k,n,v):
    for x in(n if isinstance(n,(list,tuple)) else [n]):E.append((max(0,t+rg.normal(0,.006)),s,k,x,int(np.clip(v+rg.normal(0,3),1,127))))
B=lambda k,q=0:BAR*(k+q/4)
P,YAY,PIZ,MAR,CEL,ARP,CES,SAN,HRN,BAS=range(10);PRG={P:0,YAY:49,PIZ:45,MAR:12,CEL:42,ARP:46,CES:8,SAN:15,HRN:60,9:43}   # kanal 9 davul: ayrıca 10 kullanılır
D,G,Bm,Em,A,Fs='D','G','Bm','Em','A','F#'
AK={'D':(38,[62,66,69]),'G':(43,[59,62,67]),'Bm':(47,[59,62,66]),'Em':(40,[59,64,67]),'A':(45,[61,64,69]),'D/F#':(42,[62,66,69]),'Asus':(45,[62,64,69])}
# piyano motifi: la-re-mi-fa# / mi-re
def motif(b,v,o=0,tam=True):
    for q,n,s in((0,69,.9),(.75,74,.9),(1.5,76,.9),(2,78,2.2))+(((3,76,.9),(3.5,74,1.6)) if tam else()):nota(B(b,q),s*BAR/4*1.6,P,n+o,v)
nota(B(0,1.),BAR,P,69,38);nota(B(0,2.),BAR,P,74,40);nota(B(0,3),BAR,P,76,42);nota(B(0,3.5),BAR*1.2,P,78,46)
motif(1,46);nota(B(1),BAR,P,[50,57],36);motif(2,52,0);nota(B(2),BAR,P,[43,55],42)
AKOR=['D','D','G','D','Bm','G','Asus','D','G','D/F#','Em','D','G','D/F#','D'];YV=[0,28,44,40,50,60,78,92,84,80,62,0,52,60,56]
for b,(a,v) in enumerate(zip(AKOR,YV)):
    k,U=AK[a]
    if v:
        s=BAR*(1.08 if b not in(10,14) else(.62 if b==10 else 1.6));nota(B(b),s,YAY,U,v);nota(B(b),s,YAY,[u+12 for u in U[1:]],int(v*.7)) if v>58 else None;nota(B(b),s,BAS,k,int(v*.95))
# inşa: pizzicato + marimba katman katman
for b in range(3,8):
    k,U=AK[AKOR[b]];d=[U[0],U[1],U[2],U[1]+12,U[2],U[1],U[0]+12,U[2]]
    for i in range(8):
        nota(B(b,i/2),.25,PIZ,d[i],44+7*(b-3)+(8 if i%4==0 else 0))
        if b>=4:nota(B(b,i/2+.25),.2,MAR,d[(i*3)%8]+12,34+7*(b-4))
        if b>=5:nota(B(b,i/2),.3,SAN,d[(i*5+2)%8]+12,30+5*(b-5))
    if b>=5:
        for i in range(16):nota(B(b,i/4),.15,PIZ,U[i%3]-12,34+6*(b-5))
# çello ezgisi
for b,q,n,s,v in((4,0,54,2,62),(4,2,57,1,64),(4,3,59,1,66),(5,0,62,2.5,72),(5,2.5,59,.75,68),(5,3.25,57,.75,68),(6,0,57,1,78),(6,1,62,1,82),(6,2,64,2,88),(7,0,66,3,94),(7,3,64,1,86),(8,0,62,1.5,84),(8,1.5,66,.5,80),(8,2,67,2,86),(9,0,69,2,88),(9,2,66,1,82),(9,3,64,1,76),(10,0,67,1,72),(10,1,64,1.6,62)):nota(B(b,q),s*BAR/4*1.05,CEL,n,v)
for b in(7,8,9):
    k,U=AK[AKOR[b]];d=[k+12,U[0],U[1],U[2],U[0]+12,U[1]+12,U[2]+12,U[1]+12]
    for i in range(8):nota(B(b,i/2),1.2,ARP,d[i],58);nota(B(b,i/2),.9,P,d[i],50)
    nota(B(b),BAR,HRN,[U[0],U[2]],54)
nota(B(7),BAR,P,[38,50,74,78],74)
# akşam: sessizlik, ışık, geri dönen motif
nota(B(11),4,CES,[81,86],50);nota(B(11,.5),4,CES,90,42);nota(B(11),BAR*1.3,YAY,[62,69],26)
motif(11,40,0,True)
for i,n in enumerate((79,83,86,91,86,83,79,86)):nota(B(12,i/2),1.4,CES if i%2 else ARP,n-(0 if i%2 else 12),40+i)
for b in(12,13):
    k,U=AK[AKOR[b]]
    for i in range(8):nota(B(b,i/2),.3,PIZ,[U[0],U[1],U[2],U[1]][i%4],36)
nota(B(13),BAR/2,CEL,66,66);nota(B(13,2),BAR/2,CEL,64,64);nota(B(14),BAR*1.4,CEL,[50,62],62);motif(13,52,0);nota(B(14),5,P,[38,50,57,62,66,69,74],56);nota(B(14),5,ARP,[62,69,74],46);nota(B(14,.5),5,CES,[86,90],38)
def midi(fn):
    T=480;q=lambda t:int(t*T*2)   # 120 bpm: 1 sn = 2 vuruş
    def vl(n):
        o=[n&127];n>>=7
        while n:o.append((n&127)|128);n>>=7
        return bytes(o[::-1])
    ev=[(0,0,bytes([0xC0|c,p])) for c,p in((c if c<9 else 10,p) for c,p in PRG.items())]
    for t,s,c,n,v in E:c=c if c<9 else 10;ev+=[(q(t),2,bytes([0x90|c,n,v])),(q(t+s),1,bytes([0x80|c,n,0]))]
    ev.sort(key=lambda x:(x[0],x[1]));d=b'\0\xff\x51\x03'+(500000).to_bytes(3,'big');s=0
    for t,_,b in ev:d+=vl(t-s)+b;s=t
    d+=b'\x60\xff\x2f\0';open(fn,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,T)+b'MTrk'+struct.pack('>I',len(d))+d)
os.makedirs(KOK+'/ses',exist_ok=True);midi(KOK+'/ses/m.mid')
subprocess.run(['fluidsynth','-ni','-q','-r',str(SR),'-g','.55','-R','0','-C','0','-F',KOK+'/ses/m.wav','/usr/share/sounds/sf3/MuseScore_General_Full.sf3',KOK+'/ses/m.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def boy(a):a=np.atleast_2d(a.T).T;a=np.repeat(a,2,1) if a.shape[1]==1 else a;o=np.zeros((N,2));o[:min(N,len(a))]=a[:N];return o
def filt(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def yanki(x,sn,kar,on=.018):
    n=int(sn*2.2*SR);t=np.arange(n)/SR;ir=rg.standard_normal((n,2))*np.exp(-6.9*t/sn)[:,None];ir=sosfilt(butter(1,5200,fs=SR,output='sos'),ir,axis=0);ir[:int(on*SR)]=0;ir/=np.sqrt((ir**2).sum(0));return x+kar*np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)] for i in(0,1)],1)
muz=yanki(boy(sf.read(KOK+'/ses/m.wav')[0]),2.6,.42);muz*=.22/np.abs(muz).max()/.42*.9
# --- efektler
fx=np.zeros((N,2));T=np.arange(N)/SR
def koy(t,x,k=1.,pan=0.):
    i=int(t*SR);x=x[:max(0,N-i)];
    if i>=0 and len(x):fx[i:i+len(x)]+=np.outer(x,(np.sqrt((1-pan)/2)*1.41,np.sqrt((1+pan)/2)*1.41))*k
zarf=lambda n,a,r:np.minimum(1,np.arange(n)/max(1,a*SR))*np.minimum(1,np.arange(n)[::-1]/max(1,r*SR))
def surtme(s):   # kalem sesi
    n=int(s*SR);x=filt(rg.standard_normal(n),1800,7500);m=np.interp(np.arange(n)/SR,np.arange(0,s+.05,.05),.35+.65*rg.random(len(np.arange(0,s+.05,.05)))**1.5);return x*m*zarf(n,.12,.25)
koy(.5,surtme(3.1),.030,-.1);koy(10.8,surtme(2.4),.020,.1);koy(44.7,surtme(3.6),.014)
def ruzgar(s,lo,hi):n=int(s*SR);return filt(rg.standard_normal(n),lo,hi)*np.sin(np.pi*np.arange(n)/n)**2
koy(6.2,ruzgar(4.9,140,900),.11);koy(8.2,ruzgar(2.9,500,2600),.045);koy(20.6,ruzgar(4.4,250,3000),.05)
# maket parçaları: gerçek oturma anlarında küçük tahta/karton tıkları
if os.path.exists(KOK+'/oturma.npy'):
    O=np.load(KOK+'/oturma.npy');h=np.histogram(O,np.arange(0,240,1))[0]
    for f,n in enumerate(h):
        for _ in range(min(4,int(np.ceil(n/16)))):
            m=int(.05*SR);t=np.arange(m)/SR;fr=rg.uniform(500,2100);x=(np.sin(6.283*fr*t)*.6+rg.standard_normal(m)*.5)*np.exp(-t*rg.uniform(90,190));koy(float(os.environ.get('MAKET','10.75'))+f/24+rg.random()/24,x,.018*min(1.6,.5+n/60),rg.uniform(-.7,.7))
def kus(t,f,k,pan):
    for i in range(rg.integers(2,6)):
        n=int(rg.uniform(.05,.12)*SR);u=np.arange(n)/n;x=np.sin(np.cumsum(6.283*(f*(1+rg.uniform(-.12,.2)*u+.08*np.sin(u*rg.uniform(6,18))))/SR))*np.sin(np.pi*u)**1.5;koy(t+i*rg.uniform(.10,.16),x,k,pan)
for t in np.sort(np.r_[rg.uniform(24.5,36.,16)]):kus(t,rg.uniform(2600,4600),rg.uniform(.012,.032),rg.uniform(-.8,.8))
n=int(3.2*SR);su=filt(rg.standard_normal(n),350,1500)*(.5+.5*np.interp(np.arange(n),np.linspace(0,n,22),rg.random(22)))*zarf(n,.6,.7);koy(30.6,su,.04)
I0=float(os.environ.get('ISIK','38.28'));m=int(.03*SR);koy(I0-.02,rg.standard_normal(m)*np.exp(-np.arange(m)/SR*260),.10);koy(I0+.045,rg.standard_normal(m)*np.exp(-np.arange(m)/SR*330),.05)   # anahtar
a=int((SURE-35.6)*SR);t=np.arange(a)/SR
for f,h,p in((4150,15.5,-.6),(4480,13.2,.6)):koy(35.6,np.sin(6.283*f*t)*np.clip(np.sin(6.283*h*t),0,1)**2*(np.sin(6.283*t/1.7+p)>-.3)*zarf(a,1.5,3),.0035,p)
fx=yanki(fx,1.1,.16)
# --- anlatım
ZM=[float(x) for x in os.environ.get('ANLATIM','0.95,4.55,12.3,16.0,28.15,31.25,33.65,36.65,45.2').split(',')];an=np.zeros((N,2));KAZ={a.split(':')[0]:float(a.split(':')[1]) for a in os.environ.get('KAZ','').split(',') if a}   # cümle vurguları
for i,z in enumerate(ZM):
    fn=f"{KOK}/ses/{os.environ.get('SEC','sec')}/{i}.wav"
    if not os.path.exists(fn):print('anlatim yok',i);continue
    x,r=sf.read(fn);x=x if x.ndim==1 else x.mean(1);x=resample_poly(x,SR//100,r//100);k=np.where(np.abs(x)>.02*np.abs(x).max())[0];x=x[max(0,k[0]-1500):k[-1]+4000];x=sosfilt(butter(2,75,'high',fs=SR,output='sos'),x);al=sosfilt(butter(1,260,fs=SR,output='sos'),x);hv=sosfilt(butter(2,[2600,5200],'band',fs=SR,output='sos'),x);x=x+float(os.environ.get('SICAK','.18'))*al+.16*hv
    e=np.sqrt(fftconvolve(x**2,np.ones(2400)/2400,'same').clip(0));x=x*(np.maximum(e,.02)/.1)**-float(os.environ.get('SIKI','.25'));x*=.165/np.sqrt((x[np.abs(x)>.02]**2).mean());i0=int(z*SR);x=x[:N-i0]*KAZ.get(str(i),1.);an[i0:i0+len(x)]+=x[:,None]*.95;print(i,z,'->',round(z+len(x)/SR,2))
an=yanki(an,.9,.10)
e=np.sqrt(fftconvolve((an**2).mean(1),np.ones(9600)/9600,'same').clip(0));dk=1-.55*np.clip(e/.05,0,1);dk=fftconvolve(dk,np.ones(12000)/12000,'same')
mx=muz*dk[:,None]+fx+an;son=np.interp(T,[0,.02,SURE-1.3,SURE],[0,1,1,0]);mx*=son[:,None];mx=np.tanh(mx*1.45)/1.0;mx*=.89/np.abs(mx).max();sf.write(OUT,mx[:int(SURE*SR)],SR,subtype='PCM_16')
ko=np.sqrt((an**2).mean(1))>.03;print('konusurken ses/muzik farki dB',round(20*np.log10(np.sqrt((an[ko]**2).mean())/np.sqrt(((muz*dk[:,None])[ko]**2).mean())),1))
for a,b in((0,4),(4,10),(13,20),(21,27),(28,35),(36,40),(41,45),(46,51)):print(a,b,'dB muz',round(20*np.log10(np.sqrt((muz[a*SR:b*SR]**2).mean())+1e-9),1),'fx',round(20*np.log10(np.sqrt((fx[a*SR:b*SR]**2).mean())+1e-9),1),'ses',round(20*np.log10(np.sqrt((an[a*SR:b*SR]**2).mean())+1e-9),1),'top',round(20*np.log10(np.sqrt((mx[a*SR:b*SR]**2).mean())+1e-9),1))
