"""Kareler + ses -> film.  python montaj.py [--kare kare] [--ad TN_Yarim] [--altyazi] [--taslak]"""
import argparse, glob, os, subprocess
import cv2, numpy as np
import kurgu as K
KOK = os.path.dirname(os.path.abspath(__file__))
ALT = [(1.95, 3.4, "Bu, Yarım."), (3.75, 7.3, "Herkes tamdı… O, yarımdı."), (8.2, 10.9, "O yüzden… kimse onu almadı."), (12.35, 14.2, "Kapı tutmayı denedi."), (15.0, 16.3, "Olmadı."),
       (16.8, 18.7, "Masaya ayak oldu."), (19.75, 21.2, "O da olmadı."), (21.4, 23.1, "Kale direği bile oldu!"), (24.3, 26.3, "Hiç olmadı."), (28.0, 32.4, "Oysa tek istediği… bir evin parçası olmaktı."),
       (33.6, 37.1, "Sonra bir sabah… birileri bir duvar ördü."), (40.3, 43.8, "Ve duvarın ucunda, küçücük bir boşluk kaldı."), (44.0, 46.7, "Tam da… yarım kadar."), (50.3, 54.0, "Meğer bir evi tamamlayan… Yarım'mış."), (56.6, 58.4, "TN İnşaat.")]

def renk(im, vin):
    """Sıcak, canlı ve biraz daha kontrastlı baskı."""
    x = im.astype(np.float32) / 255
    x = np.clip((x - .035) / .90, 0, 1); x = x + .32 * (x * x * (3 - 2 * x) - x)
    g = (x * (.114, .587, .299)).sum(2, keepdims=True).astype(np.float32); x = g + (x - g) * 1.2
    x *= np.array((.965, 1.0, 1.025), np.float32)
    return np.clip(x * vin, 0, 1)

def altyazi_kati(W, H, metin):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", int(H * .042)); im = Image.new("RGBA", (W, H), 0); d = ImageDraw.Draw(im)
    w = d.textlength(metin, font=f); x, y, p = (W - w) / 2, H * .885, H * .016
    d.rounded_rectangle((x - p * 1.6, y - p * .7, x + w + p * 1.6, y + H * .05 + p * .7), p, fill=(20, 16, 14, 165)); d.text((x, y), metin, font=f, fill=(255, 246, 230, 255))
    a = np.asarray(im).astype(np.float32) / 255; return a[:, :, 2::-1], a[:, :, 3:]

def main():
    p = argparse.ArgumentParser(); p.add_argument("--kare", default=f"{KOK}/kare"); p.add_argument("--ad", default="TN_Insaat_Yarim"); p.add_argument("--altyazi", action="store_true"); p.add_argument("--boy", type=int, default=1080)
    a = p.parse_args(); H = a.boy; W = H * 16 // 9 // 2 * 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r2 = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2 * .8) * 2; vin = (1 - .26 * r2 ** 1.3)[:, :, None]
    rng = np.random.default_rng(3); gren = [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), .8)[:, :, None] * .011 for _ in range(6)]
    yol = f"{KOK}/cikti/{a.ad}.mp4"; os.makedirs(f"{KOK}/cikti", exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-i", f"{KOK}/cikti/ses.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-af", "loudnorm=I=-15:TP=-1.2:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", yol], stdin=subprocess.PIPE)
    kat = {}; son = None
    for ad, bas, sure in K.CEKIM:
        for k in range(round(sure * K.POZ)):
            f = next((q for q in (f"{a.kare}/{ad}_{k:03d}.png", f"{a.kare}/{ad}_{k:03d}.jpg") if os.path.exists(q)), None)
            if f is None:
                if son is None: continue
                im = son
            else: im = cv2.imread(f); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = renk(im, vin); son = im
            t = bas + k / K.POZ
            if a.boy >= 720:                                 # büyütme sonrası hafif keskinlik
                b = cv2.GaussianBlur(im, (0, 0), 1.6); c = np.clip(im + .35 * (im - b), 0, 1)
            else: c = im
            if a.altyazi:
                for t0, t1, m in ALT:
                    if t0 <= t < t1:
                        if m not in kat: kat[m] = altyazi_kati(W, H, m)
                        q, al = kat[m]; c = c * (1 - al) + q * al
            kar = min(1, t / .35 + .1) * min(1, max(0, (K.SURE - t) / .6))
            for j in (0, 1): ff.stdin.write((np.clip(c * kar + gren[(2 * k + j) % 6], 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print(yol, os.path.getsize(yol) // 1024, "KB")
main()
