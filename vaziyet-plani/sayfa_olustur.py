"""cikti/vaziyet_plani.svg ve cikti/ozet.json dosyalarından tek sayfalık HTML sunum üretir.

Önce `python vaziyet.py`, sonra `python sayfa_olustur.py` çalıştırın.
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


def main():
    svg = (OUT / "vaziyet_plani.svg").read_text(encoding="utf-8")
    d = json.loads((OUT / "ozet.json").read_text(encoding="utf-8"))
    p, im, k, t = d["parsel"], d["imar"], d["konut"], d["toplam"]
    taks_izin = Decimal(str(p["tevhit_alani_m2"])) * Decimal(str(im["taks"]))
    emsal_izin = Decimal(str(p["tevhit_alani_m2"])) * Decimal(str(im["emsal"]))
    konut_js = {}
    for b in d["bloklar"]:
        for u in b["konutlar"]:
            konut_js[u["no"]] = {"blok": b["ad"], "bahce": u["bahce_m2"]}
    bahceler = [u["bahce_m2"] for b in d["bloklar"] for u in b["konutlar"]]
    bahce_min, bahce_ort = min(bahceler), sum(bahceler) / len(bahceler)
    on_bahce = d["toplam"]["on_bahce_m"]
    kontrol_html = "\n".join(
        f'<li class="{"ok" if c["uygun"] else "no"}"><span class="isaret">{"✓" if c["uygun"] else "✕"}</span>'
        f'{re.sub(r"(\d)\.(\d)", r"\1,\2", c["madde"])}</li>' for c in d["kontroller"]
        if "bloğu çekme hattı içinde" not in c["madde"])
    tum_blok_ok = all(c["uygun"] for c in d["kontroller"] if "bloğu çekme hattı içinde" in c["madde"])
    kontrol_html = (f'<li class="{"ok" if tum_blok_ok else "no"}"><span class="isaret">'
                    f'{"✓" if tum_blok_ok else "✕"}</span>9 bloğun tamamı 5 m çekme hattı içinde</li>\n'
                    + kontrol_html)

    html = f"""<title>169 Ada Vaziyet Planı</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap">
<style>
/* Düzen: solda pafta (plan), sağda imar hesabı ve seçili konut paneli; dar ekranda alt alta. */
:root {{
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
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --zemin: #151b1c; --kagit: #1c2426; --murekkep: #e6ebe8; --soluk: #9fb0ad; --cizgi: #34403f;
    --vurgu: #e08a5f; --ok: #6cc28f; --no: #f08b80;
    --bina: #cdb894; --bina-cer: #0f0c07; --secili: #f4b860; --bahce: #34452f; --bahce-cer: #4b6143;
    --ortak: #40593a; --yol: #5c6261; --park: #79807e; --park-cer: #3b4241; --havuz: #3f8db5;
    --oyun: #8a7a4a; --serit: #4f7040; --parsel-ic: #263022; color-scheme: dark;
  }}
}}
:root[data-theme="dark"] {{
  --zemin: #151b1c; --kagit: #1c2426; --murekkep: #e6ebe8; --soluk: #9fb0ad; --cizgi: #34403f;
  --vurgu: #e08a5f; --ok: #6cc28f; --no: #f08b80;
  --bina: #cdb894; --bina-cer: #0f0c07; --secili: #f4b860; --bahce: #34452f; --bahce-cer: #4b6143;
  --ortak: #40593a; --yol: #5c6261; --park: #79807e; --park-cer: #3b4241; --havuz: #3f8db5;
  --oyun: #8a7a4a; --serit: #4f7040; --parsel-ic: #263022; color-scheme: dark;
}}
* {{ box-sizing: border-box; }}
body {{
  background: var(--zemin); color: var(--murekkep); font-family: var(--f-metin);
  font-size: 15px; line-height: 1.55;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 28px 48px;
}}
.sayfa {{ max-width: 1280px; margin: 0 auto; display: grid; gap: 24px; }}
header {{ display: grid; gap: 6px; }}
.ust {{ font-family: var(--f-sayi); font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--soluk); }}
h1 {{ font-family: var(--f-baslik); font-weight: 700; font-size: clamp(28px, 4vw, 42px); line-height: 1.1; margin: 0; text-wrap: balance; letter-spacing: -0.01em; }}
.alt {{ color: var(--soluk); max-width: 70ch; margin: 0; }}
.rakamlar {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: var(--cizgi); border: 1px solid var(--cizgi); }}
.rakam {{ background: var(--kagit); padding: 14px 16px; display: grid; gap: 2px; min-width: 0; }}
.rakam .e {{ font-size: 12px; color: var(--soluk); letter-spacing: .04em; text-transform: uppercase; font-family: var(--f-sayi); }}
.rakam .v {{ font-family: var(--f-baslik); font-size: 24px; font-weight: 600; font-variant-numeric: tabular-nums; }}
.rakam .v small {{ font-size: 14px; font-weight: 500; color: var(--soluk); }}
.rakam .n {{ font-size: 13px; color: var(--soluk); font-family: var(--f-sayi); font-variant-numeric: tabular-nums; }}
.govde {{ display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 24px; align-items: start; }}
.pafta {{ background: var(--kagit); border: 1px solid var(--cizgi); padding: 12px; position: relative; }}
.pafta-bas {{ display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; font-family: var(--f-sayi); font-size: 12px; color: var(--soluk); padding: 2px 4px 10px; border-bottom: 1px solid var(--cizgi); margin-bottom: 8px; }}
.plan-kap {{ overflow-x: auto; }}
svg.plan {{ width: 100%; height: auto; display: block; max-height: 1100px; }}
svg.plan text {{ font-family: var(--f-metin); fill: var(--murekkep); }}
.parsel {{ fill: var(--parsel-ic); stroke: var(--murekkep); stroke-width: .35; }}
.cekme {{ fill: none; stroke: var(--vurgu); stroke-width: .22; stroke-dasharray: 1.2 .8; }}
.bahce {{ fill: var(--bahce); stroke: var(--bahce-cer); stroke-width: .12; transition: fill .15s; }}
.bahce.on {{ fill: var(--secili); fill-opacity: .45; }}
.ortak {{ fill: var(--ortak); stroke: none; }}
.serit {{ fill: var(--serit); }}
.oyun {{ fill: var(--oyun); stroke: var(--bina-cer); stroke-width: .1; stroke-opacity: .4; }}
.yol {{ fill: var(--yol); }}
.park {{ fill: var(--park); stroke: var(--park-cer); stroke-width: .18; }}
.havuz {{ fill: var(--havuz); stroke: var(--murekkep); stroke-width: .12; stroke-opacity: .5; }}
.kulube {{ fill: var(--murekkep); }}
.rampa {{ fill: var(--yol); stroke: var(--murekkep); stroke-width: .12; stroke-opacity: .5; }}
.garaj {{ fill: none; stroke: var(--murekkep); stroke-width: .22; stroke-dasharray: 1 .6; opacity: .7; pointer-events: none; }}
.garajpark {{ fill: none; stroke: var(--murekkep); stroke-width: .08; stroke-dasharray: .4 .4; opacity: .45; pointer-events: none; }}
.eski {{ fill: none; stroke: var(--soluk); stroke-width: .15; stroke-dasharray: .5 .5; }}
.konut {{ fill: var(--bina); stroke: var(--bina-cer); stroke-width: .12; cursor: pointer; transition: fill .15s; }}
.konut:hover, .konut.on {{ fill: var(--secili); }}
.blokcer {{ fill: none; stroke: var(--bina-cer); stroke-width: .4; pointer-events: none; }}
svg.plan .kno {{ fill: var(--bina-cer); font-family: var(--f-sayi); font-weight: 500; pointer-events: none; }}
svg.plan .bad {{ fill: var(--kagit); font-family: var(--f-baslik); font-weight: 700; pointer-events: none; }}
svg.plan .badc {{ fill: var(--murekkep); pointer-events: none; }}
svg.plan .olcu {{ stroke: var(--vurgu); stroke-width: .12; }}
svg.plan .olcuuc {{ fill: var(--vurgu); }}
svg.plan .olcut {{ fill: var(--vurgu); font-family: var(--f-sayi); paint-order: stroke; stroke: var(--kagit); stroke-width: .45px; stroke-linejoin: round; }}
svg.plan .kenar {{ fill: var(--soluk); font-family: var(--f-sayi); }}
svg.plan .etiket {{ fill: var(--murekkep); font-family: var(--f-sayi); pointer-events: none; }}
svg.plan .etiket2 {{ fill: var(--kagit); font-family: var(--f-sayi); letter-spacing: .1px; pointer-events: none; }}
svg.plan .etiket3 {{ fill: var(--soluk); font-family: var(--f-sayi); letter-spacing: .1px; pointer-events: none; }}
svg.plan .giris {{ fill: var(--vurgu); font-family: var(--f-baslik); font-weight: 700; letter-spacing: .2px; }}
svg.plan .kuzey path {{ fill: var(--murekkep); }}
svg.plan .kuzey text {{ font-family: var(--f-baslik); font-weight: 700; }}
svg.plan .olcek rect {{ fill: var(--murekkep); }}
svg.plan .olcek rect.bos {{ fill: var(--kagit); stroke: var(--murekkep); stroke-width: .15; }}
svg.plan .olcek text {{ font-family: var(--f-sayi); fill: var(--soluk); }}
.blok-et {{ font-family: var(--f-baslik); font-weight: 700; }}
.lejant {{ display: flex; flex-wrap: wrap; gap: 8px 16px; padding: 10px 4px 2px; font-size: 13px; color: var(--soluk); border-top: 1px solid var(--cizgi); margin-top: 8px; }}
.lejant span {{ display: inline-flex; align-items: center; gap: 6px; }}
.lejant i {{ width: 14px; height: 10px; display: inline-block; border: 1px solid var(--cizgi); }}
aside {{ display: grid; gap: 20px; min-width: 0; }}
section.kart {{ background: var(--kagit); border: 1px solid var(--cizgi); padding: 16px 18px; min-width: 0; }}
h2 {{ font-family: var(--f-baslik); font-size: 17px; font-weight: 600; margin: 0 0 10px; letter-spacing: .005em; }}
table {{ width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; font-size: 14px; }}
td, th {{ padding: 6px 0; border-bottom: 1px solid var(--cizgi); text-align: left; vertical-align: top; }}
th {{ font-weight: 500; color: var(--soluk); font-size: 12px; text-transform: uppercase; letter-spacing: .05em; font-family: var(--f-sayi); }}
td.s, th.s {{ text-align: right; font-family: var(--f-sayi); white-space: nowrap; padding-left: 10px; }}
tr.top td {{ font-weight: 600; }}
.secili-kutu {{ display: grid; gap: 10px; }}
.secili-bas {{ display: flex; align-items: baseline; gap: 10px; }}
.secili-no {{ font-family: var(--f-baslik); font-size: 34px; font-weight: 700; line-height: 1; }}
.secili-blok {{ color: var(--soluk); font-family: var(--f-sayi); font-size: 13px; }}
.ipucu {{ color: var(--soluk); font-size: 13px; margin: 0; }}
ul.kontrol {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; font-size: 14px; }}
ul.kontrol li {{ display: grid; grid-template-columns: 20px 1fr; gap: 6px; }}
ul.kontrol .isaret {{ font-weight: 700; }}
ul.kontrol li.ok .isaret {{ color: var(--ok); }}
ul.kontrol li.no .isaret {{ color: var(--no); }}
ul.liste {{ margin: 0; padding-left: 18px; display: grid; gap: 6px; font-size: 14px; }}
.not {{ font-size: 13px; color: var(--soluk); }}
.tam {{ grid-column: 1 / -1; }}
.ikili {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 24px; }}
@media (max-width: 960px) {{
  .govde {{ grid-template-columns: minmax(0, 1fr); }}
  .rakamlar {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .ikili {{ grid-template-columns: minmax(0, 1fr); }}
}}
@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}
</style>

<div class="sayfa">
  <header>
    <div class="ust">Bursa · Nilüfer · İrfaniye Mah. · Karaçalılık Mevkii · Pafta H21c02a3a-3D</div>
    <h1>169 Ada 1 + 2 Parsel Vaziyet Planı</h1>
    <p class="alt">İki parselin tevhidiyle oluşan {tr(p["tevhit_alani_m2"])} m² arsa üzerinde 36 adet iki katlı villa: dokuz adet dörtlü blok. Araçlar orta şeridin altındaki kapalı otoparka iner; yüzeyde yaya yolu ve her villanın kendi bahçesi kalır.</p>
  </header>

  <div class="rakamlar" role="list">
    <div class="rakam" role="listitem"><span class="e">Tevhit alanı</span><span class="v">{tr(p["tevhit_alani_m2"])} <small>m²</small></span><span class="n">{tr(p["tapu_alanlari_m2"][0])} + {tr(p["tapu_alanlari_m2"][1])}</span></div>
    <div class="rakam" role="listitem"><span class="e">Taban alanı · TAKS</span><span class="v">{tr(t["taban_m2"])} <small>m²</small></span><span class="n">izin {tr(taks_izin)} · {tr(t["taks_kullanim"], 3)}</span></div>
    <div class="rakam" role="listitem"><span class="e">İnşaat alanı · Emsal</span><span class="v">{tr(t["insaat_m2"])} <small>m²</small></span><span class="n">izin {tr(emsal_izin)} · {tr(t["emsal_kullanim"], 3)}</span></div>
    <div class="rakam" role="listitem"><span class="e">Otopark</span><span class="v">{t["otopark"] + t["misafir_otopark"]} <small>araç</small></span><span class="n">{t["otopark"]} kapalı + {t["misafir_otopark"]} misafir</span></div>
  </div>

  <div class="govde">
    <div class="pafta">
      <div class="pafta-bas"><span>VAZİYET PLANI · KUZEY YUKARI</span><span>ITRF96 / TM30 · ölçüler metre</span></div>
      <div class="plan-kap">
{svg}
      </div>
      <div class="lejant">
        <span><i style="background:var(--bina)"></i>Konut (2 kat)</span>
        <span><i style="background:var(--bahce)"></i>Özel bahçe</span>
        <span><i style="background:var(--ortak)"></i>Ortak bahçe</span>
        <span><i style="background:var(--yol)"></i>Yaya yolu / rampa</span>
        <span><i style="background:var(--park)"></i>Misafir otoparkı</span>
        <span><i style="background:transparent;border:1px dashed var(--murekkep)"></i>Kapalı otopark (−1)</span>
        <span><i style="background:var(--havuz)"></i>Havuz</span>
        <span><i style="background:var(--oyun)"></i>Oyun alanı</span>
        <span><i style="background:transparent;border:1px dashed var(--vurgu)"></i>5 m çekme hattı</span>
      </div>
    </div>

    <aside>
      <section class="kart" aria-live="polite">
        <h2>Seçili konut</h2>
        <div class="secili-kutu" id="secili">
          <div class="secili-bas"><span class="secili-no" id="s-no">—</span><span class="secili-blok" id="s-blok">Planda bir konuta dokunun</span></div>
          <table>
            <tr><td>Taban ölçüsü</td><td class="s">{tr(k["taban_olcu_m"][0])} × {tr(k["taban_olcu_m"][1])} m</td></tr>
            <tr><td>Kat başına taban</td><td class="s">{tr(k["taban_alani_m2"])} m²</td></tr>
            <tr><td>Brüt inşaat (2 kat)</td><td class="s">{tr(k["brut_alan_m2"])} m²</td></tr>
            <tr class="top"><td>Özel bahçe</td><td class="s" id="s-bahce">—</td></tr>
          </table>
          <p class="ipucu">Her konut bloğun bir köşesinde yer alır ve iki cephesi bahçeye açılır. Girişler blok aralarındaki 6 m bahçelerden verilir.</p>
        </div>
      </section>

      <section class="kart">
        <h2>İmar hesabı</h2>
        <table>
          <tr><th>Kalem</th><th class="s">İzin</th><th class="s">Proje</th></tr>
          <tr><td>Taban alanı (TAKS {tr(im["taks"])})</td><td class="s">{tr(taks_izin)}</td><td class="s">{tr(t["taban_m2"])}</td></tr>
          <tr><td>İnşaat alanı (Emsal {tr(im["emsal"])})</td><td class="s">{tr(emsal_izin)}</td><td class="s">{tr(t["insaat_m2"])}</td></tr>
          <tr><td>Konut başına taban</td><td class="s">{tr(taks_izin / 36)}</td><td class="s">{tr(k["taban_alani_m2"])}</td></tr>
          <tr><td>Konut başına brüt</td><td class="s">{tr(emsal_izin / 36)}</td><td class="s">{tr(k["brut_alan_m2"])}</td></tr>
          <tr class="top"><td>Kalan hak</td><td class="s"></td><td class="s">{tr(emsal_izin - Decimal(str(t["insaat_m2"])))} m²</td></tr>
        </table>
      </section>

      <section class="kart">
        <h2>Kontroller</h2>
        <ul class="kontrol">
{kontrol_html}
        </ul>
      </section>
    </aside>
  </div>

  <div class="ikili">
    <section class="kart">
      <h2>Yerleşim kararları</h2>
      <ul class="liste">
        <li><b>Her villanın bahçesi var.</b> En küçük özel bahçe {tr(bahce_min, 1)} m², ortalama {tr(bahce_ort, 1)} m². Yola bakan villaların önünde {tr(on_bahce)} m derinlikte ön bahçe, yanında blok arası bahçe bulunuyor.</li>
        <li><b>Otopark yolun altında.</b> Orta şeridin altında tek katlı kapalı otopark var: 6 m koridor ve tek sıra dik park, {t["otopark"]} araç. Rampa güney girişte, ortak alanın kenarında. Girişte {t["misafir_otopark"]} misafir cebi var. Kapalı otopark emsale dahil değil.</li>
        <li><b>Dörtlü blok, 2 × 2 sırt sırta.</b> Dört villa bir blokta toplanıyor ve hepsi köşe konut oluyor. Dördü yan yana dizilen sıralı tipte 9 grup bu parsele sığmıyor; parsel 55 m genişliğinde ve uzun ekseni 115 m.</li>
        <li><b>İki sıra blok, ortada 4 m yaya ve acil durum yolu.</b> Doğuda 5 blok (A–E), batıda 4 blok (F–I) var. Bloklar parselin uzun eksenine paralel, kuzey-kuzeydoğu yönünde.</li>
        <li><b>Blok araları 6 m</b> (3 + 3 m yan bahçe). Villaların girişleri bu aralıklardan veriliyor.</li>
        <li><b>Ortak alan güneyde.</b> Batı sırasının güneyinde havuz (5 × 10 m) ve oyun alanı; girişte güvenlik kulübesi.</li>
      </ul>
    </section>
    <section class="kart">
      <h2>Teyit edilmesi gerekenler</h2>
      <ul class="liste">
        <li><b>Çekme mesafeleri.</b> Ada 169'un yalnızca bu iki parselden oluştuğu ve dört yandan yola cepheli olduğu varsayılarak tüm cephelerde 5 m alındı. İmar durumunda farklı bir mesafe ya da yan komşu varsa yerleşim rahatlar.</li>
        <li><b>Giriş yönü.</b> Ana yolun güneyde olduğu varsayıldı. Giriş başka cepheden olacaksa yol ve ortak alan aynı mantıkla döndürülür.</li>
        <li><b>Koordinat hassasiyeti.</b> TKGM koordinatları yaklaşık ±0,5 m hassasiyette. Bu yüzden bloklar çekme hattına 0,50 m pay bırakılarak yerleştirildi. Koordinattan hesaplanan alan {tr(p["koordinattan_hesaplanan_alan_m2"])} m², tapu alanı {tr(p["tevhit_alani_m2"])} m².</li>
        <li><b>Tevhit sırasında terk (DOP).</b> Yola veya kamuya terk çıkarsa net parsel alanı ve buna bağlı taban/emsal hakkı düşer, konut ölçüsü küçülür.</li>
        <li><b>Kapalı otopark maliyeti.</b> Otoparkı açıkta tutmak mümkün, ama o zaman 14 villanın önü otopark olur ve bahçeleri 24 m²'ye düşer. Açık otoparkla her villaya bahçe vermek için villa tabanının yaklaşık 52 m²'ye inmesi gerekiyor; bu da emsalin %17'sini kaybettirir.</li>
        <li><b>Rampa, havuz ve itfaiye.</b> Rampanın ve havuzun bahçe mesafesindeki konumu, misafir otoparkı oranı ve 4 m yaya yolunun itfaiye erişimi için yeterliliği belediye ve itfaiyeyle teyit edilmeli.</li>
        <li><b>Emsal dışı alanlar.</b> Bodrum kat, çatı arası, sığınak gibi emsale girmeyen alanlar imar durumuna göre konut alanına eklenebilir.</li>
      </ul>
      <p class="not">Bu çalışma avan (ön) vaziyet önerisidir. Ruhsat projesi için güncel imar durumu belgesi ve aplikasyon krokisi esas alınmalıdır.</p>
    </section>
  </div>
</div>

<script>
(function () {{
  var veri = {json.dumps(konut_js)};
  var blokBahce = {{}};
  var noEl = document.getElementById("s-no");
  var blokEl = document.getElementById("s-blok");
  var bahceEl = document.getElementById("s-bahce");
  function fmt(x) {{ return x.toLocaleString("tr-TR", {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }}) + " m²"; }}
  function sec(k) {{
    document.querySelectorAll(".konut.on, .bahce.on").forEach(function (e) {{ e.classList.remove("on"); }});
    document.querySelectorAll('[data-k="' + k + '"]').forEach(function (e) {{ e.classList.add("on"); }});
    var v = veri[k];
    noEl.textContent = "K" + k;
    blokEl.textContent = v.blok + " Blok";
    bahceEl.textContent = fmt(v.bahce);
  }}
  document.querySelectorAll(".konut").forEach(function (e) {{
    e.setAttribute("tabindex", "0");
    e.setAttribute("role", "button");
    e.setAttribute("aria-label", "Konut " + e.dataset.k);
    e.addEventListener("click", function () {{ sec(e.dataset.k); }});
    e.addEventListener("keydown", function (ev) {{ if (ev.key === "Enter" || ev.key === " ") {{ ev.preventDefault(); sec(e.dataset.k); }} }});
  }});
  sec("13");
}})();
</script>
"""
    (OUT / "vaziyet.html").write_text(html, encoding="utf-8")
    print("cikti/vaziyet.html yazıldı")


if __name__ == "__main__":
    main()
