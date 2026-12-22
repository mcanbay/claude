"""Poly Haven'dan (CC0) kullanılan doku ve ışık haritalarını indirir."""
import json, os, subprocess, urllib.request
from concurrent.futures import ThreadPoolExecutor
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "doku")
DOKU = ["fine_grained_wood", "plywood", "polar_fleece", "clay_plaster", "grey_plaster_02", "asphalt_floor",
        "rough_linen", "plank_flooring", "oak_veneer_01", "painted_plaster_wall"]
HDRI = ["photo_studio_01", "brown_photostudio_02"]
def curl(u, o=None):
    r = subprocess.run(["curl", "-sfL", "-A", "asset-fetch/1.0", u] + (["-o", o] if o else []), capture_output=True, check=True)
    return r.stdout
def al(ad):
    d = json.loads(curl(f"https://api.polyhaven.com/files/{ad}"))
    if ad in HDRI:
        curl(d["hdri"]["2k"]["hdr"]["url"], f"{K}/{ad}.hdr"); return ad
    for harita, kisa in (("Diffuse", "renk"), ("nor_gl", "normal"), ("Rough", "puruz")):
        curl(d[harita]["2k"]["jpg"]["url"], f"{K}/{ad}_{kisa}.jpg")
    return ad
os.makedirs(K, exist_ok=True)
with ThreadPoolExecutor(6) as ex:
    for a in ex.map(al, DOKU + HDRI): print("tamam", a)
