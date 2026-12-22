"""Kare çekimi:  python cek.py sira kamyon ... [--olcek 100] [--ornek 32] [--zaman 1.5,3] [--dikey]"""
import argparse, os, random, sys, time
import bpy
import atolye as A, cekimler as C, kurgu as K

def main():
    p = argparse.ArgumentParser(); p.add_argument("cekim", nargs="*"); p.add_argument("--olcek", type=int, default=100); p.add_argument("--ornek", type=int, default=32)
    p.add_argument("--zaman"); p.add_argument("--dikey", action="store_true"); p.add_argument("--cikti", default=os.path.join(A.KOK, "kare")); p.add_argument("--is", dest="isl", type=int, default=0)
    p.add_argument("--jpg", action="store_true")
    a = p.parse_args(); os.makedirs(a.cikti, exist_ok=True)
    for ad in a.cekim or list(C.TUM):
        _, bas, sure = K.bul(ad); s = A.sifirla(); t0 = time.time(); poz = C.TUM[ad]()
        r = s.render; r.engine = "CYCLES"; c = s.cycles; c.samples = a.ornek; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "HIGH"; c.denoising_prefilter = "ACCURATE"
        c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1
        r.resolution_x, r.resolution_y = (1080, 1920) if a.dikey else (1920, 1080); r.resolution_percentage = a.olcek; r.use_persistent_data = True; r.film_transparent = False
        if a.isl: r.threads_mode = "FIXED"; r.threads = a.isl
        s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Punchy"; s.view_settings.exposure = .6
        r.image_settings.file_format = "JPEG" if a.jpg else "PNG"
        if a.jpg: r.image_settings.quality = 90
        n = round(sure * K.POZ); kareler = [round(float(z) * K.POZ) for z in a.zaman.split(",")] if a.zaman else range(n)
        print(f"{ad}: kurulum {time.time() - t0:.1f} sn, {len(list(kareler))} poz", flush=True)
        for k in kareler:
            yol = f"{a.cikti}/{ad}_{k:03d}." + ("jpg" if a.jpg else "png")
            if not a.zaman and os.path.exists(yol): continue
            random.seed(k * 13 + 5); poz(k / K.POZ)
            c.seed = k; s.view_settings.exposure = .6 + random.Random(k).uniform(-.018, .018)      # elle çekilmiş kare titremesi
            t1 = time.time(); r.filepath = yol + ".tmp"; r.use_file_extension = False
            bpy.ops.render.render(write_still=True); os.replace(yol + ".tmp", yol); print(f"  {ad} {k} {time.time() - t1:.1f} sn", flush=True)
main()
