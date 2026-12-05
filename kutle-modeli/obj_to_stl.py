"""kutle_modeli.obj -> kutle_modeli.stl (ikili STL, Z yukarı, metre).
GitHub .stl dosyalarını döndürülebilir 3B görüntüleyicide gösterir."""
import struct
from pathlib import Path

here = Path(__file__).parent
V, tris = [], []
for line in (here / "kutle_modeli.obj").read_text().splitlines():
    if line.startswith("v "):
        x, y, z = map(float, line.split()[1:4])
        V.append((x, -z, y))  # Y yukarı -> Z yukarı (X doğu, Y kuzey)
    elif line.startswith("f "):
        idx = [int(t.split("/")[0]) for t in line.split()[1:]]
        idx = [i - 1 if i > 0 else len(V) + i for i in idx]
        for k in range(1, len(idx) - 1):
            tris.append((idx[0], idx[k], idx[k + 1]))

def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]; w = [c[i] - a[i] for i in range(3)]
    n = (u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0])
    l = sum(x * x for x in n) ** 0.5 or 1
    return [x / l for x in n]

with open(here / "kutle_modeli.stl", "wb") as f:
    f.write(b"Odunluk 4632/9 kutle modeli".ljust(80, b" "))
    f.write(struct.pack("<I", len(tris)))
    for t in tris:
        a, b, c = (V[i] for i in t)
        f.write(struct.pack("<12fH", *normal(a, b, c), *a, *b, *c, 0))
print(len(tris), "üçgen")
