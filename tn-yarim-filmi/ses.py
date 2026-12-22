"""Ses kurgusu: anlatıcı + müzik + efektler -> cikti/ses.wav (48 kHz stereo)."""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
import kurgu as K
KOK = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = int(K.SURE * SR)
rng = np.random.default_rng(7)

def oku(ad, kanal=1):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{KOK}/ses/{ad}", "-f", "f32le", "-ac", str(kanal), "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64).reshape(-1, kanal)
def db(x): return 10 ** (x / 20)
def tepe(x): return x / (np.abs(x).max() + 1e-9)
def ort(x, n): return np.maximum(0, fftconvolve(x, np.ones(n) / n, "same"))
def suz(x, f, tip): return sosfilt(butter(2, f, tip, fs=SR, output="sos"), x, axis=0)
def kenar(x, a=.01, b=.03):
    x = x.copy(); n, m = int(a * SR), int(b * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None]; return x
def koy(hat, x, t, kaz=0.0, pan=0.0):
    if x.ndim == 1: x = x[:, None]
    if x.shape[1] == 1: x = np.hstack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)]) * 1.2
    i = int(t * SR); j = max(0, -i); x = x[j:]; i = max(i, 0); n = min(len(x), N - i)
    if n > 0: hat[i:i + n] += x[:n] * db(kaz)
def an(d): return np.arange(int(d * SR)) / SR
def tok(f=180, d=.12, g=.5):
    t = an(d); return tepe(np.sin(2 * np.pi * f * t * (1 - .8 * t)) * np.exp(-t * 38) + g * suz(rng.standard_normal(len(t)), [500, 4000], "band") * np.exp(-t * 90))
def adim(): return tok(rng.uniform(380, 460), .06, .9)
def pit(f): t = an(.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + 2.2 * t / .09)) / SR) * np.exp(-t * 30) * np.minimum(1, t * 800)
def can(f, d=1.6): t = an(d); return tepe(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * s) for k, a, s in ((1, 1, 3), (2.76, .5, 6), (5.4, .25, 11))) * np.minimum(1, t * 900))
def vin(d, f0, f1):
    t = an(d); x = rng.standard_normal(len(t)); y = np.zeros_like(x); lo = 0.0; bd = 0.0
    for i in range(len(x)):                                  # süzgeci kayan gürültü
        f = 2 * np.sin(np.pi * (f0 + (f1 - f0) * i / len(x)) / SR); lo += f * bd; hi = x[i] - lo - .5 * bd; bd += f * hi; y[i] = bd
    return tepe(y * np.sin(np.pi * t / d) ** 1.3)

def efektler():
    e = np.zeros((N, 2)); b = {a: s for a, s, _ in K.CEKIM}
    def dosya(ad): return oku(ad)
    # 1 sıra
    for i in range(8): koy(e, pit(300 + 40 * i), .27 + .06 * i, -24, (i - 3.5) / 5)
    koy(e, pit(620), 1.35, -14); t = an(1.0); koy(e, tepe(np.sin(2 * np.pi * np.cumsum(520 + 260 * t + 22 * np.sin(2 * np.pi * 19 * t)) / SR) * np.sin(np.pi * t) ** .5), 5.2, -27); koy(e, tok(150, .15), 6.5, -10)
    # 2 kamyon
    koy(e, kenar(dosya("kamyon.mp3"), .05, .8), b["kamyon"] - .1, -9, .25)
    for i in range(13): koy(e, adim(), b["kamyon"] + .08 + i * .161, -17, -.4 + i * .03)
    # 3 kapı: çarpma anı dosyadaki tepeyle eşlenir
    koy(e, tepe(kenar(dosya("gicirti.mp3"), .1, .1))[:int(1.6 * SR)], b["kapi"] + .72, -13, -.2)
    k = dosya("kapi.mp3"); z = np.argmax(np.abs(k[:, 0])) / SR; koy(e, kenar(k), b["kapi"] + 2.25 - z, -5); koy(e, tok(90, .3, .8), b["kapi"] + 2.25, -6)
    koy(e, tok(300, .1, .9), b["kapi"] + 2.96, -10); koy(e, pit(480), b["kapi"] + 3.05, -14)
    # 4 masa: kırılma anı
    for i in range(3): koy(e, adim(), b["masa"] + .05 + i * .16, -17, .5)
    koy(e, tok(130, .2), b["masa"] + 1.1, -9, .3)
    k = dosya("cam.mp3"); en = ort(np.abs(np.diff(k[:, 0], prepend=0)), 480); z = np.argmax(en) / SR; koy(e, kenar(k, .02, .3), b["masa"] + 2.85 - z, -7, -.45)
    # 5 kale
    koy(e, kenar(dosya("cocuk.mp3"), .15, .5), b["kale"], -13); v = b["kale"]
    k = dosya("top.mp3"); z = np.argmax(np.abs(k[:, 0]) > .5 * np.abs(k).max()) / SR
    koy(e, tok(110, .18, .7), v + 1.75, -6); koy(e, k[int(z * SR):], v + 2.3, -6, .3); koy(e, vin(.45, 500, 2600), v + 2.33, -15)
    koy(e, tok(75, .3, 1.3), v + 2.73, -3); t = an(1.5); koy(e, tepe(np.sin(2 * np.pi * np.cumsum(900 - 330 * t + 60 * np.sin(2 * np.pi * 7 * t)) / SR) * np.sin(np.pi * t / 1.5) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 13 * t)))), v + 3.35, -29)
    # 6 yağmur
    koy(e, kenar(dosya("yagmur.mp3"), .5, .9)[:int(7.3 * SR)] if True else 0, b["yagmur"] - .25, -11); koy(e, tok(900, .05, .3), b["yagmur"] + .75, -12, -.3)
    # 7 duvar: her tuğla bir vuruş, perdesi yükselir
    tg = tepe(dosya("tugla.mp3")); z = np.argmax(np.abs(tg[:, 0]) > .4) ; tg = kenar(tg[max(0, z - 200):][:int(.4 * SR)], .001, .1); n = 31
    for i in range(n):
        o = 1 + .012 * i; x = np.interp(np.arange(0, len(tg) - 1, o), np.arange(len(tg)), tg[:, 0]); koy(e, x, b["duvar"] + .25 + 3.8 * (i / (n - 1)) ** .8, -12 + rng.uniform(-1.5, 1.5), rng.uniform(-.5, .5))
    # 8 boşluk
    for t_ in (1.15, 1.6): koy(e, tg, b["bosluk"] + t_, -7, .2)
    for i in range(9): koy(e, suz(rng.standard_normal(int(.06 * SR)), 2500, "high") * np.hanning(int(.06 * SR)), b["bosluk"] + 2.95 + i * .13, -31)
    for i in range(4): koy(e, pit(420 + 50 * i), b["bosluk"] + 3.7 + i * .2625, -17, -.5 + .25 * i); koy(e, adim(), b["bosluk"] + 3.96 + i * .2625, -14, -.4 + .25 * i)
    koy(e, can(1318, .8), b["bosluk"] + 4.95, -25)
    # 9 tık
    koy(e, vin(.7, 300, 900), b["tik"] + .05, -27); koy(e, tg, b["tik"] + 2.13, -2); koy(e, tok(120, .22, .3), b["tik"] + 2.13, -7); koy(e, can(1568, 2.2), b["tik"] + 2.2, -20)
    # 10 bina: katlar oturur, ışıklar yanar
    koy(e, vin(3.4, 180, 700), b["bina"] + .1, -20)
    for i in range(6): koy(e, tok(84 - 4 * i, .32, .9), b["bina"] + .85 + .4 * i, -5); koy(e, tg, b["bina"] + .85 + .4 * i, -12)
    gam = [523, 587, 659, 784, 880, 1047, 1175, 1319]
    for s in range(1, 9):
        if s != 4: koy(e, can(gam[s - 1] * 2, .9), b["bina"] + 3.4 + (s - 1) * .11, -25, (s - 4.5) / 5)
    # 11 kapanış
    for t_, f in ((.3, 95), (.52, 85)): koy(e, tok(f, .3, .8), b["kapanis"] + t_, -7)
    for i in range(6): koy(e, pit(330 + 45 * i), b["kapanis"] + .84 + .09 * i, -19, (i - 2.5) / 6)
    koy(e, tok(160, .15), b["kapanis"] + 2.15, -13); koy(e, pit(620), b["kapanis"] + 2.9, -18, .4); koy(e, can(2093, 1.4), b["kapanis"] + 4.58, -17, .35)
    return e

def anlatici():
    h = np.zeros((N, 2)); x = oku("anlatici.mp3"); x = suz(x, 75, "high")
    for (a, b), t in K.SOZ:                                  # her cümle aynı algılanan seviyeye
        p = kenar(x[int(a * SR):int(b * SR)], .02, .06); z = np.sqrt(ort(p[:, 0] ** 2, SR // 20)); ak = z > .15 * z.max()
        p = p * (np.maximum(z, .25 * z.max()) / z.max())[:, None] ** -.35                       # hafif kompresör
        p *= db(-18) / np.sqrt((p[ak] ** 2).mean()); koy(h, np.tanh(p * 1.6) / 1.6, t, 1.2)
    return h

def yanki(x, d=.9, kat=.1):
    t = an(d); ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 7)[:, None]; ir = suz(ir, [300, 5000], "band"); ir /= np.sqrt((ir ** 2).sum(0))
    return x + kat * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)

def main():
    v = anlatici(); e = efektler()
    M = np.zeros((N, 2))
    def bolum(ad, bas, son, hedef, yay=0.0, soner=.05, ac=.003):
        """Müzik parçasını RMS'ini eşitleyip zaman çizelgesine koyar. yay: kısık yerleri yükseltme oranı."""
        x = oku(ad, 2)[:int((son - bas) * SR)]
        if yay:
            z = np.sqrt(ort((x ** 2).mean(1), SR // 2)) + 1e-4; x = x * (z ** -yay)[:, None]
        x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * db(hedef); koy(M, kenar(x, ac, soner), bas)
    bolum("muzik1.mp3", 0, 23.3, -19, soner=.03)          # top çarpınca müzik de susar
    bolum("huzun.mp3", 26.45, 33.2, -22, yay=.75, soner=.7)
    bolum("umut.mp3", 32.95, 48.4, -19, yay=.15, soner=1.0)
    bolum("final2.mp3", 51.45, 65.0, -15.5, soner=.6)
    zar = np.sqrt(ort((v ** 2).sum(1), 4800)); hed = np.where(zar > .012, db(-11), 1.0); al = np.exp(-1 / (.16 * SR))
    hed = hed[::48]; o = np.empty_like(hed); y = 1.0; al = np.exp(-1 / (.18 * 1000))
    for i, q in enumerate(hed): y = q + al * (y - q); o[i] = y                                       # söz altında müziği kıs
    M *= np.repeat(o, 48)[:N, None]
    T = np.arange(N) / SR; M *= np.interp(T, *zip(*K.MUZIK))[:, None]
    son = yanki(v, .7, .04) + yanki(e * .5 * np.repeat(.55 + .45 * o, 48)[:N, None], .8, .08) + M * 1.05
    son *= np.interp(T, [0, .02, K.SURE - .9, K.SURE], [0, 1, 1, 0])[:, None]
    son = np.tanh(son * 1.05) ; son /= np.abs(son).max() / .95
    os.makedirs(f"{KOK}/cikti", exist_ok=True); wavfile.write(f"{KOK}/cikti/ses.wav", SR, (son * 32767).astype(np.int16))
if __name__ == "__main__": main()
