"""RİCA'nın müziği. Tek bir ninni, iki kere yazıldı:
   - yapay zekânın "düzelttiği" hali: Re majör, tam yarım sesler, metronomda
   - Nermin'in hali: uşşak; mi, çeyrek sese yakın pest; nefesle uzayıp kısalan bir tempo
   Kullanım: python3 muzik.py <cikis_klasoru> [parca ...]"""
import sys, os, subprocess, tempfile
import numpy as np, mido, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, resample_poly
SR=44100; SFONT='/usr/share/sounds/sf3/MuseScore_General_Full.sf3'
rng=np.random.default_rng(1934)

def filt(x,kind,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
def sil(sec): return np.zeros((int(sec*SR),2))
def put(dst,x,t,g=1.0):
    i=int(t*SR); n=min(len(x),len(dst)-i)
    if n>0: dst[i:i+n]+=x[:n]*g
def pan(m,p): a=(p+1)*np.pi/4; return np.stack([m*np.cos(a),m*np.sin(a)],1)*1.2
def env(n,a,r):
    e=np.ones(n);a=min(int(a*SR),n//2);r=min(int(r*SR),n//2)
    e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2
    if r: e[-r:]=np.cos(np.linspace(0,np.pi/2,r))**2
    return e
def ir(sec,lo=250,hi=6500,pre=.02):
    n=int(sec*SR);t=np.arange(n)/SR
    x=rng.standard_normal((n,2))*np.exp(-6.9*t/sec)[:,None]
    x=filt(x,'highpass',lo); bright=filt(x,'lowpass',hi); dark=filt(x,'lowpass',1800)
    m=np.exp(-3*t/sec)[:,None]; x=bright*m+dark*(1-m)
    x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum()/2)
IR={'oda':ir(1.6),'salon':ir(3.4),'katedral':ir(6.5,180,5000,.04)}
def rev(x,wet=.3,k='salon'):
    w=np.stack([fftconvolve(x[:,c],IR[k][:,c])[:len(x)] for c in (0,1)],1)
    return x*(1-wet*.5)+w*wet

def sf_render(notes,prog,total,vib=0,bank=0):
    """notes: (t, dur, midi_float, vel) -> stereo"""
    m=mido.MidiFile(ticks_per_beat=480); tr=mido.MidiTrack(); m.tracks.append(tr)
    ev=[]
    # kesirli perdeler ayri kanala gider ki bend digerlerini etkilemesin
    fr=sorted({round((p-round(p))*100) for _,_,p,_ in notes}); chan={f:(i if i<9 else i+1) for i,f in enumerate(fr)}
    for f,c in chan.items():
        ev.append((0,0,mido.Message('program_change',channel=c,program=prog)))
        ev.append((0,1,mido.Message('pitchwheel',channel=c,pitch=int(f/100/2*8191))))
        ev.append((0,1,mido.Message('control_change',channel=c,control=91,value=0)))
        ev.append((0,1,mido.Message('control_change',channel=c,control=93,value=0)))
        ev.append((0,1,mido.Message('control_change',channel=c,control=1,value=vib)))
    for t,d,p,v in notes:
        c=chan[round((p-round(p))*100)]; n=int(round(p))
        ev.append((t,3,mido.Message('note_on',channel=c,note=n,velocity=int(np.clip(v,1,127)))))
        ev.append((t+d,2,mido.Message('note_off',channel=c,note=n)))
    ev.sort(key=lambda e:(e[0],e[1])); last=0
    for t,_,msg in ev:
        k=int(round(t*960)); msg.time=max(0,k-last); last=max(k,last); tr.append(msg)
    with tempfile.TemporaryDirectory() as d:
        m.save(d+'/a.mid')
        subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r',str(SR),'-R','0','-C','0','-F',d+'/a.wav',SFONT,d+'/a.mid'],check=True,capture_output=True)
        x,_=sf.read(d+'/a.wav',always_2d=True)
    out=sil(total); n=min(len(x),len(out)); out[:n]=x[:n]; return out

def pluck(f,dur,bright=.5,damp=.996,pos=.18):
    """Karplus-Strong telli saz"""
    n=int(dur*SR); N=int(SR/f-.5); fr=SR/f-.5-N
    b=rng.uniform(-1,1,N); b=sosfilt(butter(1,min(.95,bright),'low',output='sos'),b)
    k=max(1,int(pos*N)); b=b-np.roll(b,k)
    y=np.zeros(n+N+2); y[:N]=b
    # blok blok gecikme hatti (N ornek birden)
    for i in range(N,n,N-1):
        e=min(i+N-1,n); s=slice(i,e); a=y[i-N:e-N]; c=y[i-N-1:e-N-1] if i-N-1>=0 else np.concatenate([[0],y[0:e-N-1]])
        y[s]=damp*((1-.5*(1-fr*.0))*a+.5*c)
    return y[:n]
def hz(p): return 440*2**((p-69)/12)
def saz(notes,total,g=1.0):
    """baglama: iki sira tel, hafif akort farki + govde rezonansi"""
    o=np.zeros(int(total*SR))
    for t,d,p,v in notes:
        L=min(3.2,d+1.6); a=pluck(hz(p),L,.35+v/220,.9965)+.8*pluck(hz(p+.045),L,.3+v/240,.996)+.35*pluck(hz(p-12.02),L,.25,.997)
        a*=np.exp(-np.arange(len(a))/SR*1.1); a[-800:]*=np.linspace(1,0,800)
        i=int(t*SR); n=min(len(a),len(o)-i)
        if n>0:o[i:i+n]+=a[:n]*(v/100)
    body=filt(o,'bandpass',[180,420])*.9+filt(o,'bandpass',[700,1500])*.5
    o=filt(o+body,'highpass',90); return pan(o*g*.35,-.12)
def ney(notes,total,g=1.0):
    """ney: nefes gurultusu + tek agirlikli armonikler, glissando ve vibrato"""
    n=int(total*SR); f=np.zeros(n); amp=np.zeros(n); prev=None
    for t,d,p,v in notes:
        a,b=int(t*SR),min(n,int((t+d)*SR)); 
        if b<=a: continue
        L=b-a; tt=np.arange(L)/SR; q=np.full(L,float(p))
        gl=min(L,int(.11*SR)); start=(prev if prev is not None and abs(prev-p)<8 else p-.7)
        q[:gl]=p+(start-p)*(.5+.5*np.cos(np.linspace(0,np.pi,gl)))
        q+=.17*np.sin(2*np.pi*4.9*tt+.7)*np.clip((tt-.35)/.6,0,1)
        f[a:b]=hz(q); amp[a:b]=np.maximum(amp[a:b],(v/100)*env(L,.09,.13)); prev=p
    f[f==0]=1; ph=2*np.pi*np.cumsum(f)/SR; amp=sosfilt(butter(1,14/(SR/2),output='sos'),amp)
    s=sum(k*np.sin(h*ph+.3*h) for h,k in [(1,1),(2,.42),(3,.30),(4,.10),(5,.07)])
    nz=rng.standard_normal(n); br=filt(nz,'bandpass',[900,3800])*.16+filt(nz,'bandpass',[250,900])*.12
    y=(s*.5*(1+.05*filt(nz,'lowpass',9)*40)+br*(1+.6*np.sin(ph)))*amp
    return pan(filt(y,'lowpass',5200)*g*.3,.1)
def pad(chords,total,cut=900,det=.07,voices=5,a=2.2,r=3.0):
    """yumusak, nefes alan sentez yastigi. chords: (t,dur,[midi])"""
    o=np.zeros((int(total*SR),2))
    for t,d,ps in chords:
        n=int((d+r)*SR); tt=np.arange(n)/SR; x=np.zeros((n,2))
        for p in ps:
            for v in range(voices):
                fr=hz(p+det*(v-(voices-1)/2)/2+.02*np.sin(v)); ph=rng.uniform(0,6.28)
                w=sum(np.sin(h*2*np.pi*fr*tt+ph*h)/h**1.6 for h in range(1,7) if fr*h<9000)
                x+=pan(w,np.sin(v*2.1+p)*.8)
        x*=env(n,a,r)[:,None]*.05/np.sqrt(len(ps)); put(o,x,t)
    return filt(o,'lowpass',cut)
def deniz(total,wave=11.0,g=1.0):
    n=int(total*SR);t=np.arange(n)/SR; o=np.zeros((n,2))
    for c in (0,1):
        nz=rng.standard_normal(n); lo=filt(nz,'lowpass',420)*1.6; mi=filt(nz,'bandpass',[400,2200]); hi=filt(nz,'bandpass',[2500,8000])
        w1=.5+.5*np.sin(2*np.pi*t/wave+c*.5); w2=.5+.5*np.sin(2*np.pi*t/(wave*.618)+2+c)
        s=w1**3*.7+w2**4*.5
        o[:,c]=lo*(.25+.5*s)+mi*(.05+.4*s**1.5)+hi*(.012+.2*s**2.6)
    return o*.16*g
def bitir(x,peak=.8,fi=0,fo=0,rms=None):
    x=filt(x,'highpass',28)
    if rms: x=x*(rms/np.sqrt((x**2).mean()))
    x=np.tanh(x*1.05)/1.05
    m=np.abs(x).max()
    if m>peak or not rms: x=x*(peak/m)
    n=len(x); e=np.ones(n)
    if fi: k=int(fi*SR); e[:k]=np.linspace(0,1,k)
    if fo: k=int(fo*SR); e[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2
    return x*e[:,None]

# ---- ninni: (vuruş, derece) ; derece Re'den itibaren
NINNI=[(2,'A'),(1,'G'), (1,'F'),(1,'G'),(1,'A'), (1.5,'G'),(.5,'F'),(1,'E'), (3,'D'),
       (1,'D'),(1,'F'),(1,'A'), (2,'c'),(1,'B'), (1.5,'A'),(.5,'G'),(1,'F'), (3,'G'),
       (2,'A'),(1,'c'), (1,'B'),(1,'A'),(1,'G'), (1.5,'F'),(.5,'G'),(1,'E'), (3,'D')]
USSAK=dict(D=62,E=63.55,F=65,G=67,A=69,B=70.55,c=72,d=74)      # Nermin
MAJOR=dict(D=62,E=64,F=66,G=67,A=69,B=71,c=73,d=74)            # "düzeltilmiş"
def ezgi(mode,beat,t0=0,oct=0,vel=80,rub=0,leg=.96):
    t=t0;o=[];i=0
    for b,k in NINNI:
        d=b*beat*(1+(rub*np.sin(i*1.7+.4) if rub else 0))
        o.append((t,d*leg,mode[k]+12*oct,vel+(6*np.sin(i*.9) if rub else 0))); t+=d;i+=1
    return o,t

def porselen():
    bt=.75; L=36*bt*2; T=L+7; x=sil(T)            # 54 sn döngü
    ch=[[50,57,62,66],[47,54,62,66],[43,55,62,67],[45,57,61,64]]*2+[[50,57,62,66],[43,55,59,67],[45,57,61,67],[50,57,62,66]]
    bar=3*bt
    x+=rev(pad([(i*bar*2,bar*2,c) for i,c in enumerate(ch)],T,1300),.5,'katedral')*1.0
    m,_=ezgi(MAJOR,bt,0,1,58); x+=rev(sf_render(m,8,T),.45,'katedral')*1.5          # celesta
    m2,_=ezgi(MAJOR,bt,36*bt,1,46); x+=rev(sf_render(m2+[(t+.0,d,p-12,v-8) for t,d,p,v in m2],11,T),.5,'katedral')*1.3
    arp=[(i*bt/1,bt*2,ch[int(i//6)%12][[1,2,3][i%3]]+12,34) for i in range(72)]
    x+=rev(sf_render(arp,46,T),.4,'salon')*1.1
    return bitir(x,.62,fo=2),L
def duzen():
    bt=60/112; L=64*bt; T=L+5; x=sil(T)           # saat gibi: 34 sn
    ch=[[50,57,62,66],[47,54,59,66],[43,55,59,62],[45,57,61,64]]*2
    mar=[];piz=[];gl=[];bas=[]
    for i in range(128):
        c=ch[i//16]; mar.append((i*bt/2,.2,c[[1,2,3,2,1,3,2,3][i%8]]+12,58+10*(i%4==0)))
        if i%4==2: piz+= [(i*bt/2,.2,p+12,54) for p in c[1:]]
        if i%8==0: bas.append((i*bt/2,bt*3.6,c[0],62))
        if i%16 in(0,6,12): gl.append((i*bt/2,.4,c[3]+24,40))
    x+=rev(sf_render(mar,12,T),.22,'oda')*1.7+rev(sf_render(piz,45,T),.3)*1.2+rev(sf_render(gl,9,T),.45)*.8+sf_render(bas,43,T)*.9
    x+=rev(pad([(i*8*bt,8*bt,c) for i,c in enumerate(ch)],T,1000,a=1.0,r=1.6),.4)*.9
    st=[]
    for i,c in enumerate(ch): st+=[(i*8*bt,8*bt,p+12,38) for p in c[2:]]
    x+=rev(sf_render(st,48,T),.4)*.9
    tick=np.sin(2*np.pi*3100*np.arange(900)/SR)*np.exp(-np.arange(900)/110)
    for i in range(64): put(x,pan(tick,(-1)**i*.5),i*bt,.035)
    return bitir(x,.6,fo=1.5),L
def fener():
    L=56; T=L+8; x=sil(T)
    x+=rev(pad([(0,L,[38,45,50]),(28,28,[41,48])],T,420,a=5,r=6),.4,'katedral')*1.5
    dr=[(0,28,38,52),(28,28,38,50),(0,28,45,38),(28,27,45,36)]
    x+=rev(sf_render(dr,42,T,30),.45,'katedral')*1.3
    U=USSAK
    n=[(3,2.6,U['A'],70),(5.6,.8,U['G'],62),(6.4,.5,U['F'],60),(6.9,.5,U['G'],62),(7.4,3.4,U['A'],72),
       (13,1.4,U['G'],66),(14.4,.4,U['F'],60),(14.8,1.5,U['E'],64),(16.3,4.5,U['D'],70),
       (26,1,U['D'],58),(27,.9,U['F'],64),(27.9,.9,U['A'],72),(28.8,2.6,U['c'],78),(31.4,.7,U['B'],70),(32.1,2.2,U['A'],70),(34.3,.6,U['G'],62),(34.9,3.6,U['G'],60),
       (43,.9,U['F'],60),(43.9,.4,U['G'],60),(44.3,1.5,U['E'],64),(45.8,5.5,U['D'],66)]
    x+=rev(ney(n,T),.6,'katedral')*1.35
    return bitir(x,.6,fo=3),L
def bosluk():
    bt=1.25; L=36*bt; T=L+9; x=sil(T)
    m,_=ezgi(MAJOR,bt,0,1,40); mb=sf_render(m,10,T)      # müzik kutusu
    k=np.arange(len(mb)); w=k+160*np.sin(2*np.pi*k/SR*.23)   # yorulmuş bant
    mb=np.stack([np.interp(w,k,mb[:,c]) for c in (0,1)],1)
    x+=rev(filt(mb,'lowpass',3200),.75,'katedral')*1.6
    x+=rev(pad([(0,L/2,[38,50,57,66]),(L/2,L/2,[35,47,54,62])],T,520,.12,a=6,r=8),.5,'katedral')*1.5
    return bitir(x,.45,fo=4),L
def kivilcim():
    """basılı tutarken yükselen gerilim: 7.5 sn"""
    T=9.5; n=int(T*SR); t=np.arange(n)/SR; x=sil(T)
    st=[];
    for i,p in enumerate([38,45,50,57,62,63.55,69,74]): st.append((i*.75,8.2-i*.75,p,45+i*8))
    x+=rev(sf_render(st,48,T,40),.4,'katedral')*1.4
    f=55*2**(t/7.5*1.0); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/7,0,1)**2*.25; x+=pan(s,0)
    nz=filt(rng.standard_normal(n),'bandpass',[600,5000])*np.clip(t/7.4,0,1)**3*.10; x+=pan(nz,.2)+pan(np.roll(nz,900),-.2)
    for i in range(16):
        tt=7.4*(1-(1-i/16)**1.6); k=np.arange(int(.25*SR)); put(x,pan(np.sin(2*np.pi*(52*k/SR+3*np.exp(-k/900)))*np.exp(-k/2600),0),tt,.25+.35*i/16)
    e=np.where(t<7.5,1,np.clip(1-(t-7.5)/1.6,0,1)); return bitir(x*e[:,None],.7),T
def safak():
    """final: ninni, sahibine geri döner"""
    bt=.72; x=sil(105); T=105; U=USSAK
    boom=np.arange(int(4*SR)); b=np.sin(2*np.pi*(44*boom/SR+5*np.exp(-boom/2500)))*np.exp(-boom/30000); put(x,pan(b,0),0,.75)
    x+=rev(sf_render([(0,3,38,100),(0,3,50,90)],47,T),.5,'katedral')*1.0
    # A: baglama tek basina  B: ney katılır, yaylılar  C: herkes
    s,t1=ezgi(U,bt,2.2,0,86,.07); 
    x+=rev(saz(s,T),.28)*1.5
    s2,t2=ezgi(U,bt,t1,1,84,.05); 
    def chords(t0,tend,vel,tr=0):
        prog=[[38,50,57,62],[41,53,57,60],[43,55,58.0,62],[38,50,57,62],[38,53,57,62],[36,48,55,60],[41,53,60,65],[43,55,62,67],[41,53,57,65],[36,48,55,60],[43,50,55,62],[38,50,57,62]]
        st=(tend-t0)/12; return [(t0+i*st,st*1.03,p+tr,vel+(i%12)) for i,c in enumerate(prog) for p in c],st
    c1,_=chords(2.2,t1,34); x+=rev(sf_render([n for n in c1 if n[2]<56],42,T,20),.5,'katedral')*.9
    x+=rev(ney([(a,d,p-12+12,v) for a,d,p,v in s2],T),.5,'katedral')*1.15
    c2,_=chords(t1,t2,58); x+=rev(sf_render(c2,48,T,15),.45,'katedral')*1.35
    low,_=ezgi(U,bt,t1,0,70,.05); x+=rev(saz(low,T),.25)*1.1
    s3,t3=ezgi(U,bt,t2,1,104,.03); c3,st=chords(t2,t3,84)
    x+=rev(sf_render(c3,48,T,20),.45,'katedral')*1.75+rev(sf_render([n for n in c3 if n[2]>=50],52,T),.6,'katedral')*1.7
    x+=rev(sf_render([(a,d,p-12,v) for a,d,p,v in s3]+s3,48,T,45),.45,'katedral')*1.5
    x+=rev(ney(s3,T),.45,'katedral')*.8+rev(saz([(a,d,p-12,v) for a,d,p,v in s3],T),.25)*1.2
    x+=rev(sf_render([(a,d,p-12,92) for a,d,p,v in s3],60,T),.5,'katedral')*.8       # korno
    dr=[]                                                                             # davul: büyüyen nabız
    k=t1
    while k<t3-.5:
        q=(k-t1)/(t3-t1); dr.append((k,.6,41,30+85*q)); 
        if q>.45: dr+=[(k+bt*1.5,.4,45,20+60*q),(k+bt*2,.4,43,24+66*q)]
        k+=bt*3
    x+=rev(sf_render(dr,116,T),.35,'katedral')*1.15
    tm=[(t2-1.6+i*.1,.2,38,30+i*5) for i in range(16)]+[(t2+i*bt*3,1.5,38 if i%2==0 else 33,95) for i in range(12)]
    x+=rev(sf_render(tm,47,T),.4,'katedral')*1.0
    end=[(t3,7,p,66-8*(p>60)) for p in(38,50,57,62)]; x+=rev(sf_render(end,48,T,10)+sf_render(end[1:],52,T),.6,'katedral')*1.3
    # kuyruk: yalnız baglama, son dört nota
    x+=rev(saz([(t3+2.4,1.1,U['F'],62),(t3+3.5,.6,U['G'],58),(t3+4.1,1.5,U['E'],60),(t3+5.7,4,U['D'],64)],T),.45)*1.2
    end_t=t3+13; print('safak bolum anlari: tel=2.2 ney=%.2f koro=%.2f kuyruk=%.2f son=%.2f'%(t1,t2,t3,end_t))
    x=x[:int(end_t*SR)]; return bitir(x,.86,fo=4),end_t
def son():
    bt=1.0; L=46; T=L+8; U=USSAK; x=sil(T)
    s,_=ezgi(U,bt,1,0,60,.09); x+=rev(saz(s,T),.4)*1.0
    x+=rev(pad([(0,23,[38,50,57]),(23,23,[43,50,58])],T,500,a=5,r=6),.4,'katedral')*1.1
    return bitir(x,.5,fo=3),L
def deniz_(): return bitir(deniz(40+4),.5,fi=4,fo=4),40
# ---- kısa sesler
def rica():   # "lütfen" çanı
    T=3.2; return bitir(rev(sf_render([(0,1.4,81,70),(.17,1.4,86,62)],8,T)+.7*sf_render([(0,2,69,40),(.17,2,74,44)],11,T),.5,'katedral'),.5,fo=.8),T
def tamam():
    T=2.4; return bitir(rev(sf_render([(0,.8,86,56),(.09,.8,90,50),(.18,1.2,93,46)],8,T),.45),.4,fo=.6),T
def nokta():
    T=1.2; return bitir(rev(sf_render([(0,.5,81,60)],11,T),.35),.35,fo=.4),T
def son_ve(): # ışık söner: röle + düşen tını
    T=5; n=int(T*SR); t=np.arange(n)/SR; x=sil(T)
    c=filt(rng.standard_normal(int(.03*SR)),'bandpass',[900,4200])*np.exp(-np.arange(int(.03*SR))/180); put(x,pan(c,0),.02,1.4); put(x,pan(c,0),.075,.7)
    f=110*np.exp(-t*.55); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.3); x+=pan(s,0)*.8
    return bitir(rev(x,.4,'katedral'),.75,fo=1.5),T
def yan():    # fener yanar
    T=6; n=int(T*SR); t=np.arange(n)/SR; x=sil(T)
    for k,g in((.0,1),(.11,.6)):
        c=filt(rng.standard_normal(int(.05*SR)),'bandpass',[300,3000])*np.exp(-np.arange(int(.05*SR))/300); put(x,pan(c,0),k,1.6*g)
    h=sum(np.sin(2*np.pi*100*k*t)/k for k in(1,2,3,4))*np.exp(-((t-.5)/.5)**2)*.16
    x+=pan(h,0); s=sum(np.sin(2*np.pi*hz(p)*t+p)*.12 for p in(50,57,62,69,74))*(1-np.exp(-t*3))*np.exp(-t*.7); x+=pan(s,0)
    return bitir(rev(x,.5,'katedral'),.8,fo=2),T
def telsiz(): # cızırtı döngüsü
    T=20; n=int(T*SR); nz=rng.standard_normal(n); a=filt(nz,'bandpass',[500,2600])*.10
    cr=np.zeros(n); idx=rng.integers(0,n-50,260); cr[idx]=rng.uniform(-1,1,260)*2; cr=filt(cr,'bandpass',[800,3400])*2.0
    w=np.sin(2*np.pi*np.cumsum(900+160*np.sin(np.arange(n)/SR*.6))/SR)*.006
    return bitir(pan(a+cr+w,0),.35,fi=1,fo=1),T-1
def ucus():   # sahne geçişi
    T=5; n=int(T*SR); t=np.arange(n)/SR; e=np.exp(-((t-2.2)/.9)**2); x=np.stack([filt(rng.standard_normal(n),'bandpass',[200,1600])*e for _ in(0,1)],1)*.5
    x+=pan(np.sin(2*np.pi*np.cumsum(60+50*e)/SR)*e*.4,0); return bitir(rev(x,.5,'katedral'),.4,fo=1),T
def nefes_al(): 
    T=4.6;n=int(T*SR);t=np.arange(n)/SR; e=np.sin(np.clip(t/4.2,0,1)*np.pi/2)**1.5*np.clip((4.6-t)/.4,0,1); nz=np.stack([filt(rng.standard_normal(n),'bandpass',[350,1400]) for _ in(0,1)],1)
    x=nz*e[:,None]*.25+pad([(0,4,[62,69,74])],T,1500,a=3.4,r=.6)*1.2; return bitir(rev(x,.3),.42,fo=.3),T
def nefes_ver():
    T=5.5;n=int(T*SR);t=np.arange(n)/SR; e=np.clip(t/.25,0,1)*np.exp(-t*.75); nz=np.stack([filt(rng.standard_normal(n),'bandpass',[220,900]) for _ in(0,1)],1)
    x=nz*e[:,None]*.35+pad([(0,1.4,[50,57,66])],T,900,a=.3,r=3.5)*1.4; return bitir(rev(x,.4),.42,fo=1),T
def kalp():
    T=1.1;x=sil(T)
    for t0,g in((0,1),(.26,.7)):
        k=np.arange(int(.35*SR)); put(x,pan(np.sin(2*np.pi*(46*k/SR+2.4*np.exp(-k/700)))*np.exp(-k/3600),0),t0,g)
    return bitir(x,.7,fo=.2),T
HEPSI=dict(porselen=porselen,duzen=duzen,fener=fener,bosluk=bosluk,kivilcim=kivilcim,safak=safak,son=son,deniz=deniz_,rica=rica,tamam=tamam,nokta=nokta,sondu=son_ve,yandi=yan,telsiz=telsiz,ucus=ucus,nefes_al=nefes_al,nefes_ver=nefes_ver,kalp=kalp)
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for k in (sys.argv[2:] or HEPSI):
        x,L=HEPSI[k](); wav=f'/tmp/_{k}_{os.getpid()}.wav'; sf.write(wav,x,SR)
        br='128k' if k in('safak','porselen','duzen','fener') else '96k'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',wav,'-b:a',br,f'{out}/{k}.mp3'],check=True); os.remove(wav)
        print(f'{k}: süre {len(x)/SR:.2f} döngü {L:.2f} rms {np.sqrt((x**2).mean()):.3f} tepe {np.abs(x).max():.2f}')
