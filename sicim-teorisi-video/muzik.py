"""Fon müziği: çekilen teller + yumuşak ped, tamamen sentez. kullanım: python3 muzik.py SÜRE çıktı.wav"""
import sys, wave, numpy as np
T=float(sys.argv[1]); SR=48000; N=int(T*SR); R=np.random.default_rng(3)
hz=lambda m:440*2**((m-69)/12)
L=np.zeros(N+SR*8); D=np.zeros(N+SR*8)
def ekle(x,t,pan,g):
    i=int(t*SR); n=min(len(x),len(L)-i)
    if n>0: L[i:i+n]+=x[:n]*g*np.cos(pan*np.pi/2); D[i:i+n]+=x[:n]*g*np.sin(pan*np.pi/2)
def tel(m,sure=5.0):                      # çekilen tel: üst sesler daha çabuk söner
    t=np.arange(int(sure*SR))/SR; f=hz(m); x=0
    for k in range(1,9):
        fk=f*k*np.sqrt(1+.00012*k*k)
        if fk<6000: x=x+np.sin(2*np.pi*fk*t+k)*np.sin(np.pi*k*.21)/k**1.5*np.exp(-t*(.75+.55*k)*(f/220)**.35)
    return x*np.minimum(1,t/.006)*np.minimum(1,(sure-t)/.3)
def ped(m,sure):                          # ped: hafif akortsuz üç ses, yavaş açılıp kapanır
    t=np.arange(int(sure*SR))/SR; x=0
    for c in(-.0011,0,.0013):
        for k,a in((1,1),(2,.28),(3,.1),(4,.03)): x=x+a*np.sin(2*np.pi*hz(m)*(1+c)*k*t+R.uniform(0,6.28))
    e=np.clip(t/3.2,0,1)*np.clip((sure-t)/3.6,0,1); return x/3*np.sin(e*np.pi/2)**2
# D majör dokusu; her akor 9 sn, en pes ses 110 Hz civarı (uğultu olmasın)
AK=[(50,[57,62,66,69]),(47,[57,62,66,71]),(55,[59,62,66,71]),(57,[57,61,64,71]),(54,[57,61,66,69]),(55,[59,62,67,69]),(52,[59,62,67,71]),(57,[62,64,69,73])]
OLC=9.0; vur=[0,1.5,2.25,3.75,4.5,6,6.75,8.25]; i=0
while i*OLC<T-6:
    kok,ses=AK[i%8]; t0=i*OLC; kok=kok if kok>=50 else kok+12
    for j,m in enumerate([kok]+ses[:3]): ekle(ped(m,OLC+3.4),max(0,t0-.2),.3+.13*j,.10 if j else .085)
    s=[ses[0]+12,ses[2]+12,ses[1]+12,ses[3]+12,ses[2]+12,ses[1]+24,ses[3]+12,ses[2]+12]
    for j,v in enumerate(vur):
        if i==0 and j<2 or R.random()<.18: continue
        ekle(tel(s[j]),t0+v+R.uniform(-.012,.012),R.uniform(.25,.75),.15*R.uniform(.6,1))
    i+=1
for j,m in enumerate([62,69,74,78,81]): ekle(tel(m,7),i*OLC+.35*j,.3+.1*j,.15)
def yanki(x,tohum):                       # yankı: süzülmüş, sönen gürültüyle katlama
    r=np.random.default_rng(tohum); n=int(2.8*SR); h=r.standard_normal(n)*np.exp(-np.arange(n)/SR*2.3); M=len(x)+n; F=np.fft.rfftfreq(M,1/SR)
    H=np.fft.rfft(h/np.sqrt((h**2).sum()),M)/(1+(F/2600)**4)*(F/180)**2/(1+(F/180)**2); return np.fft.irfft(np.fft.rfft(x,M)*H,M)[:len(x)]
L,D=L+.45*yanki(L,1),D+.45*yanki(D,2)
Y=np.stack([L,D],1)[:N]; F=np.fft.rfftfreq(N,1/SR); hp=(F/75)**4/(1+(F/75)**4)
Y=np.stack([np.fft.irfft(np.fft.rfft(Y[:,c])*hp,N) for c in(0,1)],1)
t=np.arange(N)/SR; Y*=(np.clip(t/2,0,1)*np.clip((T-t)/4,0,1))[:,None]; Y*=.5/abs(Y).max()
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767+R.uniform(-.5,.5,Y.shape)).astype('<i2').tobytes())
