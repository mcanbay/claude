"""cikti/ (A düzeni) ve cikti/B/ (B düzeni) çıktılarından iki seçenekli HTML sunum üretir.

Önce `python vaziyet.py` ve `python vaziyet_b.py`, sonra `python sayfa_olustur.py` çalıştırın.
"""

import json
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "cikti"


def tr(x, n=2):
    q = Decimal(str(x)).quantize(Decimal(1) / (10 ** n), rounding=ROUND_HALF_UP)
    s = f"{q:,.{n}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def oku(klasor):
    d = json.loads((klasor / "ozet.json").read_text(encoding="utf-8"))
    d["svg"] = (klasor / "vaziyet_plani.svg").read_text(encoding="utf-8")
    bahceler = [u["bahce_m2"] for b in d["bloklar"] for u in b["konutlar"]]
    d["bahce_min"], d["bahce_ort"] = min(bahceler), sum(bahceler) / len(bahceler)
    d["konut_js"] = {u["no"]: {"blok": b["ad"], "bahce": u["bahce_m2"]} for b in d["bloklar"] for u in b["konutlar"]}
    return d


def kontrol_listesi(d):
    satir = []
    for c in d["kontroller"]:
        if "bloğu çekme hattı içinde" in c["madde"]:
            continue
        m = re.sub(r"(\d)\.(\d)", r"\1,\2", c["madde"])
        satir.append(f'<li class="{"ok" if c["uygun"] else "no"}"><span class="isaret">{"✓" if c["uygun"] else "✕"}</span>{m}</li>')
    bloklar = [c["uygun"] for c in d["kontroller"] if "bloğu çekme hattı içinde" in c["madde"]]
    if bloklar:
        ok = all(bloklar)
        satir.insert(0, f'<li class="{"ok" if ok else "no"}"><span class="isaret">{"✓" if ok else "✕"}</span>9 bloğun tamamı 5 m çekme hattı içinde</li>')
    return "\n".join(satir)


LEJANT = """
      <div class="lejant">
        <span><i style="background:var(--bina)"></i>Konut (2 kat)</span>
        <span><i style="background:var(--bahce)"></i>Özel bahçe</span>
        <span><i style="background:var(--ortak)"></i>Ortak bahçe</span>
        <span><i style="background:var(--yol)"></i>Yaya yolu / rampa</span>
        {misafir}
        <span><i style="background:transparent;border:1px dashed var(--murekkep)"></i>Kapalı otopark (−1)</span>
        <span><i style="background:var(--havuz)"></i>Havuz</span>
        <span><i style="background:var(--oyun)"></i>Oyun alanı</span>
        <span><i style="background:transparent;border:1px dashed var(--vurgu)"></i>5 m çekme hattı</span>
      </div>"""


def bolum(anahtar, d, baslik, kararlar, taks_izin, emsal_izin, gizli):
    t, k = d["toplam"], d["konut"]
    misafir = t["misafir_otopark"]
    oto_not = f'{t["otopark"]} kapalı + {misafir} misafir' if misafir else f'{t["otopark"]} yer, tamamı kapalı'
    lejant = LEJANT.format(misafir='<span><i style="background:var(--park)"></i>Misafir otoparkı</span>' if misafir else "")
    return f"""
  <section class="secenek" id="alt-{anahtar}" data-alt="{anahtar}"{" hidden" if gizli else ""} aria-label="{baslik}">
    <div class="rakamlar" role="list">
      <div class="rakam" role="listitem"><span class="e">En küçük bahçe</span><span class="v">{tr(d["bahce_min"], 1)} <small>m²</small></span><span class="n">ortalama {tr(d["bahce_ort"], 1)} m²</span></div>
      <div class="rakam" role="listitem"><span class="e">Taban alanı · TAKS</span><span class="v">{tr(t["taban_m2"])} <small>m²</small></span><span class="n">izin {tr(taks_izin)} · {tr(t["taks_kullanim"], 3)}</span></div>
      <div class="rakam" role="listitem"><span class="e">İnşaat alanı · Emsal</span><span class="v">{tr(t["insaat_m2"])} <small>m²</small></span><span class="n">izin {tr(emsal_izin)} · {tr(t["emsal_kullanim"], 3)}</span></div>
      <div class="rakam" role="listitem"><span class="e">Otopark</span><span class="v">{t["otopark"] + misafir} <small>araç</small></span><span class="n">{oto_not}</span></div>
    </div>
    <div class="govde">
      <div class="pafta">
        <div class="pafta-bas"><span>{baslik.upper()} · KUZEY YUKARI</span><span>ITRF96 / TM30 · ölçüler metre</span></div>
        <div class="plan-kap">
{d["svg"]}
        </div>{lejant}
      </div>
      <aside>
        <section class="kart" aria-live="polite">
          <h2>Seçili konut</h2>
          <div class="secili-kutu">
            <div class="secili-bas"><span class="secili-no" data-r="no">—</span><span class="secili-blok" data-r="blok">Planda bir konuta dokunun</span></div>
            <table>
              <tr><td>Taban ölçüsü</td><td class="s">{tr(k["taban_olcu_m"][0])} × {tr(k["taban_olcu_m"][1])} m</td></tr>
              <tr><td>Kat başına taban</td><td class="s">{tr(k["taban_alani_m2"])} m²</td></tr>
              <tr><td>Brüt inşaat (2 kat)</td><td class="s">{tr(k["brut_alan_m2"])} m²</td></tr>
              <tr class="top"><td>Özel bahçe</td><td class="s" data-r="bahce">—</td></tr>
            </table>
          </div>
        </section>
        <section class="kart">
          <h2>Kontroller</h2>
          <ul class="kontrol">
{kontrol_listesi(d)}
          </ul>
        </section>
        <section class="kart">
          <h2>Yerleşim kararları</h2>
          <ul class="liste">
{kararlar}
          </ul>
        </section>
      </aside>
    </div>
  </section>"""


def main():
    A = oku(OUT)
    B = oku(OUT / "B")
    p, im, k = A["parsel"], A["imar"], A["konut"]
    taks_izin = Decimal(str(p["tevhit_alani_m2"])) * Decimal(str(im["taks"]))
    emsal_izin = Decimal(str(p["tevhit_alani_m2"])) * Decimal(str(im["emsal"]))
    ta, tb = A["toplam"], B["toplam"]

    kararlar_b = f"""            <li><b>Şaşırtmalı sıralar.</b> Batı sırası yarım adım kaydırıldı. Her blok karşısında bir blok aralığı görüyor; hiçbir villa doğrudan karşıdaki villanın cephesine bakmıyor.</li>
            <li><b>Zikzak yaya yolu (woonerf).</b> 4 m genişlikte, çim taşı ya da dokulu zemin, itfaiye geçebilir. Yol her bloğun önünde ondan uzaklaşıyor; ön bahçe en derin yerinde {tr(tb["on_bahce_m"])} m.</li>
            <li><b>Yüzeyde araç yok.</b> Araçlar batı sokağından 22 m'lik rampayla orta şeridin altındaki kapalı otoparka iniyor: {tb["otopark"]} yer (36 konut + {tb["otopark"] - 36} misafir). Güneydeki kapı yaya girişi.</li>
            <li><b>Havuz avlusu.</b> Batıdaki bir blok arası 6 m'den 12 m'ye açıldı. Avluda havuz (9 × 4,5 m) ve oyun alanı var, yaya yolundan doğrudan giriliyor.</li>
            <li><b>Her villa bahçeli.</b> En küçük özel bahçe {tr(B["bahce_min"], 1)} m², ortalama {tr(B["bahce_ort"], 1)} m². Kuzeybatıda ayrıca ortak bahçe var.</li>"""
    kararlar_a = f"""            <li><b>İki düz sıra, ortada düz yol.</b> Doğuda 5 blok (A–E), batıda 4 blok (F–I) karşılıklı diziliyor.</li>
            <li><b>Otopark yolun altında.</b> {ta["otopark"]} yerlik kapalı otopark; rampa güney girişte. Girişte {ta["misafir_otopark"]} misafir cebi var.</li>
            <li><b>Ön bahçeler {tr(ta["on_bahce_m"])} m.</b> Yaya yolu düz olduğu için ön bahçe her blokta aynı derinlikte.</li>
            <li><b>Ortak alan güneyde.</b> Batı sırasının güneyinde havuz (5 × 10 m), oyun alanı ve güvenlik kulübesi.</li>
            <li><b>Her villa bahçeli.</b> En küçük özel bahçe {tr(A["bahce_min"], 1)} m², ortalama {tr(A["bahce_ort"], 1)} m².</li>"""

    def iyi(a, b, buyuk_iyi=True):
        if a == b:
            return "", ""
        return ("", ' class="s iyi"') if (b > a) == buyuk_iyi else (' class="s iyi"', "")

    satirlar = [
        ("Oturma şekli", "İki düz sıra, karşılıklı", "Şaşırtmalı sıralar, zikzak yol", None),
        ("En küçük özel bahçe", f'{tr(A["bahce_min"], 1)} m²', f'{tr(B["bahce_min"], 1)} m²', (A["bahce_min"], B["bahce_min"])),
        ("Ortalama özel bahçe", f'{tr(A["bahce_ort"], 1)} m²', f'{tr(B["bahce_ort"], 1)} m²', (A["bahce_ort"], B["bahce_ort"])),
        ("Toplam özel bahçe", f'{tr(ta["ozel_bahce_toplam_m2"], 0)} m²', f'{tr(tb["ozel_bahce_toplam_m2"], 0)} m²', (ta["ozel_bahce_toplam_m2"], tb["ozel_bahce_toplam_m2"])),
        ("En derin ön bahçe", f'{tr(ta["on_bahce_m"])} m', f'{tr(tb["on_bahce_m"])} m', (ta["on_bahce_m"], tb["on_bahce_m"])),
        ("Ortak alan", f'{tr(ta["ortak_alan_m2"], 0)} m², güneyde tek parça', f'{tr(tb["ortak_alan_m2"], 0)} m², avlu + kuzey bahçe', None),
        ("Otopark", f'{ta["otopark"]} kapalı + {ta["misafir_otopark"]} açık', f'{tb["otopark"]} kapalı', None),
        ("Rampa", "Güney girişte, site içinden", "Batı sokağından, site dışından", None),
        ("Karşı komşuya bakış", "Cephe cepheye, 11,5 m", "Cephe bahçe aralığına", None),
    ]
    karsi = []
    for ad, va, vb, sayi in satirlar:
        ca, cb = ' class="s"', ' class="s"'
        if sayi:
            x, y = iyi(*sayi)
            ca, cb = (x or ca), (y or cb)
        karsi.append(f"<tr><td>{ad}</td><td{ca}>{va}</td><td{cb}>{vb}</td></tr>")
    karsi_html = "\n".join(karsi)

    veri = {"a": A["konut_js"], "b": B["konut_js"]}
    html = f"""<title>169 Ada Vaziyet Planı</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap">
<style>
@@CSS@@</style>

<div class="sayfa">
  <header>
    <div class="ust">Bursa · Nilüfer · İrfaniye Mah. · Karaçalılık Mevkii · Pafta H21c02a3a-3D</div>
    <h1>169 Ada 1 + 2 Parsel Vaziyet Planı</h1>
    <p class="alt">{tr(p["tevhit_alani_m2"])} m² tevhit parselinde 36 iki katlı villa, dokuz dörtlü blok. İki oturma şekli: şaşırtmalı avlu düzeni (önerilen) ve çift sıra düzen. İkisinde de villa ölçüsü, imar hesabı ve kapalı otopark aynı.</p>
  </header>

  <div class="secim" role="group" aria-label="Yerleşim seçeneği">
    <button type="button" id="sec-b" data-sec="b" aria-pressed="true"><small>Seçenek B · önerilen</small>Şaşırtmalı avlu düzeni</button>
    <button type="button" id="sec-a" data-sec="a" aria-pressed="false"><small>Seçenek A</small>Çift sıra düzen</button>
  </div>
{bolum("b", B, "Seçenek B · Şaşırtmalı avlu düzeni", kararlar_b, taks_izin, emsal_izin, False)}
{bolum("a", A, "Seçenek A · Çift sıra düzen", kararlar_a, taks_izin, emsal_izin, True)}

  <div class="ikili">
    <section class="kart">
      <h2>İki seçeneğin karşılaştırması</h2>
      <table class="karsi">
        <tr><th>Ölçüt</th><th class="s">A · Çift sıra</th><th class="s">B · Şaşırtmalı</th></tr>
{karsi_html}
      </table>
      <p class="not">Ortak değerler: villa {tr(k["taban_olcu_m"][0])} × {tr(k["taban_olcu_m"][1])} m, kat başına {tr(k["taban_alani_m2"])} m², brüt {tr(k["brut_alan_m2"])} m². Taban {tr(ta["taban_m2"])} / {tr(taks_izin)} m², inşaat {tr(ta["insaat_m2"])} / {tr(emsal_izin)} m².</p>
    </section>
    <section class="kart">
      <h2>Esinlenilen örnekler</h2>
      <ul class="ref">
        <li><a href="https://www.probuilder.com/design/article/55398326/4-pocket-neighborhoods-that-make-density-desirable">Pocket neighborhoods</a> <span>Konutların ortak yeşil avlu çevresinde toplandığı yoğun yerleşimler. Havuz avlusu fikri buradan.</span></li>
        <li><a href="https://urbanland.uli.org/planning-design/courtyard-house-clusters-offer-post-pandemic-appeal?p=8">Courtyard house clusters</a> <span>Atrium dörtlüleri: bahçe apartmanı yoğunluğunda, her konuta özel ve korunaklı dış mekân.</span></li>
        <li><a href="https://www.planetizen.com/news/2024/04/128461-atlanta-infill-project-takes-inspiration-dutch-design">The Foxtrot, Atlanta</a> ve <a href="https://pedbikeinfo.org/examples/example_details.cfm?id=4861">Boulder paylaşımlı sokakları</a> <span>Woonerf: araç yerine yayaya ayrılmış, kıvrılan, bahçelerle çevrili sokak. Zikzak yol buradan.</span></li>
        <li><a href="https://www.theplancollection.com/house-plans/home-plan-21504">Köşe konutlu dörtlü planlar</a> <span>Her konutu bir köşeye yerleştirip girişleri farklı yönlere çeviren dörtlü tipler.</span></li>
      </ul>
      <p class="not">Bursa/Nilüfer'de aynı ölçekte yayımlanmış bir vaziyet planı bulamadım; satış ilanları yerleşim planı paylaşmıyor.</p>
    </section>
  </div>

  <section class="kart">
    <h2>Teyit edilmesi gerekenler</h2>
    <ul class="liste">
      <li><b>Çekme mesafeleri.</b> Ada 169'un yalnızca bu iki parselden oluştuğu ve dört yandan yola cepheli olduğu varsayılarak tüm cephelerde 5 m alındı. İmar durumunda farklı bir mesafe ya da yan komşu varsa yerleşim rahatlar.</li>
      <li><b>Yol cepheleri.</b> B'de araç rampası batı sokağından, yaya kapısı güneyden. A'da ikisi de güneyden. Hangi cephelerin yol olduğu imar durumundan kontrol edilmeli.</li>
      <li><b>Koordinat hassasiyeti.</b> TKGM koordinatları yaklaşık ±0,5 m hassasiyette; bloklar çekme hattına ayrıca 0,50 m pay bırakılarak yerleştirildi. Koordinattan hesaplanan alan {tr(p["koordinattan_hesaplanan_alan_m2"])} m², tapu alanı {tr(p["tevhit_alani_m2"])} m².</li>
      <li><b>Tevhit sırasında terk (DOP).</b> Terk çıkarsa net parsel alanı ve buna bağlı taban/emsal hakkı düşer.</li>
      <li><b>Rampa, havuz ve itfaiye.</b> Rampanın ve havuzun bahçe mesafesindeki konumu ile 4 m yaya yolunun (B'de zikzak) itfaiye aracı için dönüş yarıçapı belediye ve itfaiyeyle teyit edilmeli.</li>
      <li><b>Emsal dışı alanlar.</b> Bodrum kat, çatı arası gibi emsale girmeyen alanlar imar durumuna göre konut alanına eklenebilir.</li>
    </ul>
    <p class="not">Bu çalışma avan (ön) vaziyet önerisidir. Ruhsat projesi için güncel imar durumu belgesi ve aplikasyon krokisi esas alınmalıdır.</p>
  </section>
</div>

<script>
(function () {{
  var veri = {json.dumps(veri)};
  function fmt(x) {{ return x.toLocaleString("tr-TR", {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }}) + " m²"; }}
  function sec(bolum, k) {{
    var alt = bolum.dataset.alt;
    bolum.querySelectorAll(".konut.on, .bahce.on").forEach(function (e) {{ e.classList.remove("on"); }});
    bolum.querySelectorAll('[data-k="' + k + '"]').forEach(function (e) {{ e.classList.add("on"); }});
    var v = veri[alt][k];
    bolum.querySelector('[data-r="no"]').textContent = "K" + k;
    bolum.querySelector('[data-r="blok"]').textContent = v.blok + " Blok";
    bolum.querySelector('[data-r="bahce"]').textContent = fmt(v.bahce);
  }}
  document.querySelectorAll("section.secenek").forEach(function (bolum) {{
    bolum.querySelectorAll(".konut").forEach(function (e) {{
      e.setAttribute("tabindex", "0");
      e.setAttribute("role", "button");
      e.setAttribute("aria-label", "Konut " + e.dataset.k);
      e.addEventListener("click", function () {{ sec(bolum, e.dataset.k); }});
      e.addEventListener("keydown", function (ev) {{ if (ev.key === "Enter" || ev.key === " ") {{ ev.preventDefault(); sec(bolum, e.dataset.k); }} }});
    }});
    var enk = null;
    Object.keys(veri[bolum.dataset.alt]).forEach(function (k) {{ if (enk === null || veri[bolum.dataset.alt][k].bahce < veri[bolum.dataset.alt][enk].bahce) enk = k; }});
    sec(bolum, enk);
  }});
  function goster(a) {{
    document.querySelectorAll("section.secenek").forEach(function (s) {{ s.hidden = s.dataset.alt !== a; }});
    document.querySelectorAll("[data-sec]").forEach(function (b) {{ b.setAttribute("aria-pressed", String(b.dataset.sec === a)); }});
  }}
  document.querySelectorAll("[data-sec]").forEach(function (b) {{
    b.addEventListener("click", function () {{ goster(b.dataset.sec); try {{ history.replaceState(null, "", "#" + b.dataset.sec); }} catch (e) {{}} }});
  }});
  function hash() {{ var h = (location.hash || "").replace("#", ""); goster(h === "a" ? "a" : "b"); }}
  window.addEventListener("hashchange", hash);
  hash();
}})();
</script>
"""
    html = html.replace("@@CSS@@", CSS)
    (OUT / "vaziyet.html").write_text(html, encoding="utf-8")
    print("cikti/vaziyet.html yazıldı")


CSS = """/* Düzen: solda pafta (plan), sağda imar hesabı ve seçili konut paneli; dar ekranda alt alta. */
:root {
  --zemin: #eef0ec;
  --kagit: #fbfbf8;
  --murekkep: #1f2a2c;
  --soluk: #5d6b6b;
  --cizgi: #c9d0cb;
  --vurgu: #b4532a;
  --ok: #2f7d4f;
  --no: #b3261e;
  --bina: #e6d6bd;
  --bina-cer: #2a2116;
  --secili: #f0b35a;
  --bahce: #d3e2c0;
  --bahce-cer: #a9bf93;
  --ortak: #b8d59b;
  --yol: #a3a6a4;
  --park: #cdd0ce;
  --park-cer: #f7f7f5;
  --havuz: #82c4e6;
  --oyun: #ead9a4;
  --serit: #9fc27f;
  --parsel-ic: #f1f4ea;
  --f-baslik: "Archivo", "Helvetica Neue", Arial, sans-serif;
  --f-metin: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --f-sayi: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --zemin: #151b1c; --kagit: #1c2426; --murekkep: #e6ebe8; --soluk: #9fb0ad; --cizgi: #34403f;
    --vurgu: #e08a5f; --ok: #6cc28f; --no: #f08b80;
    --bina: #cdb894; --bina-cer: #0f0c07; --secili: #f4b860; --bahce: #34452f; --bahce-cer: #4b6143;
    --ortak: #40593a; --yol: #5c6261; --park: #79807e; --park-cer: #3b4241; --havuz: #3f8db5;
    --oyun: #8a7a4a; --serit: #4f7040; --parsel-ic: #263022; color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --zemin: #151b1c; --kagit: #1c2426; --murekkep: #e6ebe8; --soluk: #9fb0ad; --cizgi: #34403f;
  --vurgu: #e08a5f; --ok: #6cc28f; --no: #f08b80;
  --bina: #cdb894; --bina-cer: #0f0c07; --secili: #f4b860; --bahce: #34452f; --bahce-cer: #4b6143;
  --ortak: #40593a; --yol: #5c6261; --park: #79807e; --park-cer: #3b4241; --havuz: #3f8db5;
  --oyun: #8a7a4a; --serit: #4f7040; --parsel-ic: #263022; color-scheme: dark;
}
* { box-sizing: border-box; }
body {
  background: var(--zemin); color: var(--murekkep); font-family: var(--f-metin);
  font-size: 15px; line-height: 1.55;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 28px 48px;
}
.sayfa { max-width: 1280px; margin: 0 auto; display: grid; gap: 24px; }
header { display: grid; gap: 6px; }
.ust { font-family: var(--f-sayi); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--soluk); }
h1 { font-family: var(--f-baslik); font-weight: 700; font-size: clamp(28px, 4vw, 42px); line-height: 1.1; margin: 0; text-wrap: balance; letter-spacing: -0.01em; }
.alt { color: var(--soluk); max-width: 70ch; margin: 0; }
.rakamlar { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: var(--cizgi); border: 1px solid var(--cizgi); }
.rakam { background: var(--kagit); padding: 14px 16px; display: grid; gap: 2px; min-width: 0; }
.rakam .e { font-size: 12px; color: var(--soluk); letter-spacing: .04em; text-transform: uppercase; font-family: var(--f-sayi); }
.rakam .v { font-family: var(--f-baslik); font-size: 24px; font-weight: 600; font-variant-numeric: tabular-nums; }
.rakam .v small { font-size: 14px; font-weight: 500; color: var(--soluk); }
.rakam .n { font-size: 13px; color: var(--soluk); font-family: var(--f-sayi); font-variant-numeric: tabular-nums; }
.govde { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 24px; align-items: start; }
.pafta { background: var(--kagit); border: 1px solid var(--cizgi); padding: 12px; position: relative; }
.pafta-bas { display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; font-family: var(--f-sayi); font-size: 12px; color: var(--soluk); padding: 2px 4px 10px; border-bottom: 1px solid var(--cizgi); margin-bottom: 8px; }
.plan-kap { overflow-x: auto; }
svg.plan { width: 100%; height: auto; display: block; max-height: 1100px; }
svg.plan text { font-family: var(--f-metin); fill: var(--murekkep); }
.parsel { fill: var(--parsel-ic); stroke: var(--murekkep); stroke-width: .35; }
.cekme { fill: none; stroke: var(--vurgu); stroke-width: .22; stroke-dasharray: 1.2 .8; }
.bahce { fill: var(--bahce); stroke: var(--bahce-cer); stroke-width: .12; transition: fill .15s; }
.bahce.on { fill: var(--secili); fill-opacity: .45; }
.ortak { fill: var(--ortak); stroke: none; }
.serit { fill: var(--serit); }
.oyun { fill: var(--oyun); stroke: var(--bina-cer); stroke-width: .1; stroke-opacity: .4; }
.yol { fill: var(--yol); }
.park { fill: var(--park); stroke: var(--park-cer); stroke-width: .18; }
.havuz { fill: var(--havuz); stroke: var(--murekkep); stroke-width: .12; stroke-opacity: .5; }
.kulube { fill: var(--murekkep); }
.rampa { fill: var(--yol); stroke: var(--murekkep); stroke-width: .12; stroke-opacity: .5; }
.garaj { fill: none; stroke: var(--murekkep); stroke-width: .22; stroke-dasharray: 1 .6; opacity: .7; pointer-events: none; }
.garajpark { fill: none; stroke: var(--murekkep); stroke-width: .08; stroke-dasharray: .4 .4; opacity: .45; pointer-events: none; }
.eski { fill: none; stroke: var(--soluk); stroke-width: .15; stroke-dasharray: .5 .5; }
.konut { fill: var(--bina); stroke: var(--bina-cer); stroke-width: .12; cursor: pointer; transition: fill .15s; }
.konut:hover, .konut.on { fill: var(--secili); }
.blokcer { fill: none; stroke: var(--bina-cer); stroke-width: .4; pointer-events: none; }
svg.plan .kno { fill: var(--bina-cer); font-family: var(--f-sayi); font-weight: 500; pointer-events: none; }
svg.plan .bad { fill: var(--kagit); font-family: var(--f-baslik); font-weight: 700; pointer-events: none; }
svg.plan .badc { fill: var(--murekkep); pointer-events: none; }
svg.plan .olcu { stroke: var(--vurgu); stroke-width: .12; }
svg.plan .olcuuc { fill: var(--vurgu); }
svg.plan .olcut { fill: var(--vurgu); font-family: var(--f-sayi); paint-order: stroke; stroke: var(--kagit); stroke-width: .45px; stroke-linejoin: round; }
svg.plan .kenar { fill: var(--soluk); font-family: var(--f-sayi); }
svg.plan .etiket { fill: var(--murekkep); font-family: var(--f-sayi); pointer-events: none; }
svg.plan .etiket2 { fill: var(--kagit); font-family: var(--f-sayi); letter-spacing: .1px; pointer-events: none; }
svg.plan .etiket3 { fill: var(--soluk); font-family: var(--f-sayi); letter-spacing: .1px; pointer-events: none; }
svg.plan .giris { fill: var(--vurgu); font-family: var(--f-baslik); font-weight: 700; letter-spacing: .2px; }
svg.plan .kuzey path { fill: var(--murekkep); }
svg.plan .kuzey text { font-family: var(--f-baslik); font-weight: 700; }
svg.plan .olcek rect { fill: var(--murekkep); }
svg.plan .olcek rect.bos { fill: var(--kagit); stroke: var(--murekkep); stroke-width: .15; }
svg.plan .olcek text { font-family: var(--f-sayi); fill: var(--soluk); }
.blok-et { font-family: var(--f-baslik); font-weight: 700; }
.lejant { display: flex; flex-wrap: wrap; gap: 8px 16px; padding: 10px 4px 2px; font-size: 13px; color: var(--soluk); border-top: 1px solid var(--cizgi); margin-top: 8px; }
.lejant span { display: inline-flex; align-items: center; gap: 6px; }
.lejant i { width: 14px; height: 10px; display: inline-block; border: 1px solid var(--cizgi); }
aside { display: grid; gap: 20px; min-width: 0; }
section.kart { background: var(--kagit); border: 1px solid var(--cizgi); padding: 16px 18px; min-width: 0; }
h2 { font-family: var(--f-baslik); font-size: 17px; font-weight: 600; margin: 0 0 10px; letter-spacing: .005em; }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; font-size: 14px; }
td, th { padding: 6px 0; border-bottom: 1px solid var(--cizgi); text-align: left; vertical-align: top; }
th { font-weight: 500; color: var(--soluk); font-size: 12px; text-transform: uppercase; letter-spacing: .05em; font-family: var(--f-sayi); }
td.s, th.s { text-align: right; font-family: var(--f-sayi); white-space: nowrap; padding-left: 10px; }
tr.top td { font-weight: 600; }
.secili-kutu { display: grid; gap: 10px; }
.secili-bas { display: flex; align-items: baseline; gap: 10px; }
.secili-no { font-family: var(--f-baslik); font-size: 34px; font-weight: 700; line-height: 1; }
.secili-blok { color: var(--soluk); font-family: var(--f-sayi); font-size: 13px; }
.ipucu { color: var(--soluk); font-size: 13px; margin: 0; }
ul.kontrol { list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; font-size: 14px; }
ul.kontrol li { display: grid; grid-template-columns: 20px 1fr; gap: 6px; }
ul.kontrol .isaret { font-weight: 700; }
ul.kontrol li.ok .isaret { color: var(--ok); }
ul.kontrol li.no .isaret { color: var(--no); }
ul.liste { margin: 0; padding-left: 18px; display: grid; gap: 6px; font-size: 14px; }
.not { font-size: 13px; color: var(--soluk); }
.tam { grid-column: 1 / -1; }
.ikili { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 24px; }
.secim { display: flex; flex-wrap: wrap; gap: 8px; }
.secim button { font: 500 14px/1.2 var(--f-metin); color: var(--murekkep); background: var(--kagit); border: 1px solid var(--cizgi); padding: 10px 14px; cursor: pointer; display: grid; gap: 2px; text-align: left; min-width: 0; }
.secim button small { font-family: var(--f-sayi); font-size: 11px; color: var(--soluk); letter-spacing: .05em; text-transform: uppercase; }
.secim button[aria-pressed="true"] { border-color: var(--murekkep); box-shadow: inset 0 -3px 0 var(--vurgu); }
.secim button:focus-visible, .konut:focus-visible { outline: 2px solid var(--vurgu); outline-offset: 2px; }
.secenek { display: grid; gap: 24px; }
.secenek[hidden] { display: none; }
.karsi td.s { white-space: normal; }
.karsi td.iyi { color: var(--ok); font-weight: 600; }
ul.ref { margin: 0; padding-left: 18px; display: grid; gap: 8px; font-size: 14px; }
ul.ref a { color: var(--murekkep); text-decoration-color: var(--vurgu); text-underline-offset: 3px; }
ul.ref span { color: var(--soluk); }
@media (max-width: 960px) {
  .govde { grid-template-columns: minmax(0, 1fr); }
  .rakamlar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ikili { grid-template-columns: minmax(0, 1fr); }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
"""

if __name__ == "__main__":
    main()
