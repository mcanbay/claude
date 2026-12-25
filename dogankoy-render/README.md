# Doğanköy: SketchUp modelinden render, film ve web sunumu

SketchUp'tan alınan `.dae` dosyasını Blender (Cycles) ile gerçekçi görsellere, filme ve tarayıcıda gezilen 3D sayfaya çevirir. Model dosyası ve çıktılar depoda tutulmaz.

```bash
pip install bpy==5.3.1 numpy scipy pillow shapely OpenEXR
python dae_oku.py model.dae m.npz            # COLLADA -> üçgenler (metre)
python temizle.py m.npz mc.npz               # çift (ön/arka) yüzleri atar
python varlik_indir.py v                     # Poly Haven (CC0) doku, gökyüzü, bitki
python sahne.py mc.npz v sahne.blend         # sahneyi kurar
python render.py sahne.blend v son hepsi 2560 40        # kareler; ör. "02,08" de olur
python video.py sahne.blend v vk a_drone,b_cadde,c_havuz,d_ticari,e_gece 1600 12 6
python ara_kare.py sahne.blend v vk a_drone vo 1600     # her çekim için: ara kareler
bash film.sh vo film.mp4
python plan.py mc.npz plan.json              # kat planı + döşeme alanları
python web_veri.py mc.npz model.bin          # web görüntüleyici verisi
```

- Kamera ve ışıklar: `render.py` içindeki `KR` ve `IS`. Malzemeler: `sahne.py` içindeki `M`.
- Dokular, MTL dosyasındaki ortalama renge eşitlenir; orijinal `.jpg` dokular gerekmez.
- `ara_kare.py`: sahne sabit olduğu için her 6 karede bir gerçek render alınır, aradakiler derinlikten üretilir (denemede gerçek kareye göre 32 dB PSNR).
- `site/index.html` içindeki `/*PLAN*/` yerine `plan.json` içeriği konur; `img/`, `film.mp4` ve `model.json` (`{"b64": model.bin}`) aynı klasöre eklenir.
- Çevre (ağaç, tepe, araç, mobilya) temsilidir. Kuzey yönü +Y kabul edilmiştir.

## Reklam filmi (`reklam/`): "Çizgi, ev olur."

51,5 saniye, 1920×1080, 24 kare/sn, 1236 kare. Tek bir çizgi Uludağ'ın siluetini çizer, gerçek yolları izleyip 7500 ada 5 parsele iner, sınırı dolaşır; plan maket olur, maket gerçeğe döner, gün geçer ve pencereler yanar.

| Dosya | İş |
|---|---|
| `parsel.py` | modeli TKGM parsel sınırına oturtur (KML kullanıcıdan) |
| `arazi.py`, `cizgi.py` | uydu görüntüsü ve yükseklikle arazi; çizginin yolu, parsel ve plan çizgileri |
| `maket.py` | planın makete, maketin gerçeğe dönüşmesi |
| `gun.py` | sabah salonu, öğlen havuzu, akşamüstü bahçesi |
| `gece.py`, `insan.py` | akşam ışıkları ve penceredeki figürler |
| `ses.py`, `seslendir.py` | müzik, efekt ve karışım; anlatıcı (VoxCPM2, yapay zekâ sesi) |
| `kurgu.py`, `bitir.sh` | kareleri birleştirir, yazıları ekler; iki anlatıcıyla filmi yazar |

- `gun.py` sahnelerinde kamera sabittir: ışığın hareketi 960 pikselde hesaplanır (`gun/<ad>_k`), ince ayrıntı üç tam çözünürlüklü kareden (`gun/<ad>`) eklenir.
- Modelin parsele oturuşu en iyi eşleştirmedir (örtüşme 0,97; sınırda en büyük fark 4,9 m), aplikasyon ölçüsü değildir. Çevre, bitki ve figürler temsilidir.

## Yürünebilen gezinti (`gezinti/`)

Sıra: `gez_geo.py` (örnek daireleri ayırır, kapıları açar) → `gez_isik.py` (2+1 ve 3+1 daireyi döşer, ışığını pişirir; `--mobilya` / `--kabuk` yalnız o parçayı yeniler) → `gez_varlik.py` (dokular, gökyüzü, ağaç resimleri) → `gez_paket.py … dis` ve `… daire` (web verisi). `gez.js` içindeki `__TOPLAM__`, üç `.json` dosyasının toplam bayt sayısıyla değiştirilir (`.bin` dosyaları `{"b64":"…"}` biçiminde JSON'a çevrilerek yayınlanır).

Modelde olmayıp gezinti için eklenen veya değiştirilenler: iç kapılar ve mobilyalar, C blok zemin holünün döşemesi ve asansör kapısı, C blok 1. katta merdiven boşluğu korkuluğu; merdiven kolunun başını kapatan 11 cam korkuluk kaldırıldı.

## Oyun (`oyun/`)

Haritası bu proje olan, botlara karşı takım çatışması. `gezinti/gez.js` haritayı ve çarpışmayı kurar; `window.OYUN` tanımlıysa kalan işi `oyun/oyun.js` üstlenir.

- `ek.js`: yalnız oyunda olan C blok zemin - 1. kat merdiveni (modelde yok).
- `ag.js`: botların yürüyüş ağını hesaplar (`AG_HESAP`), sonucu `ag.json`.
- `oyun.js`: silahlar, botlar, dirilme, ses, arayüz. `index.html`: menü ve göstergeler.
- Yayın klasörü: `index.html`, `ek.js`, `oyun.js`, `ag.json`, toplam boyutu yazılmış `gez.js` ve turun `d/` verisi.

### Silahlar (`oyun/silah/`)

Gerçek ölçülü modeller. Kalaşnikof (`ak.py`), pompalı (`pompa.py`) ve hafif makineli (`smg.py`) burada modellenir; tabanca, keskin nişancı tüfeği ve hançer Poly Haven'dan gelir (CC0). Eldivenli eller `eller.py`, malzemeler `mal.py`.

    python onizle.py ak cikti.png sol            # hızlı önizleme
    python pisir.py tufek PISMIS                 # model, eller ve dokular (silah başına)
    python paket.py PISMIS SITE/s                # oyunun s/ klasörü

`oyun/silah.js` bu verileri yükler; elde tutuş, nişan, şarjör değiştirme, mekanizma ve kovan hareketleri oradadır.

### Askerler (`oyun/asker/`)

Gövde, iskelet ve ağırlıklar MakeHuman/MPFB verisinden gelir (CC0). Üniforma küçük bir kumaş çözücüyle gövdenin üstüne serilir; kask, çelik yelek, gözlük, dizlik ve botlar kodla modellenir.

    MH=.../mpfb2/ python asker.py CIKTI --on     # önizleme
    MH=.../mpfb2/ python asker.py CIKTI          # düşük çokgenli model, iki takım rengi, normal ve pürüzlülük dokuları
    python paket.py CIKTI SITE/a                 # oyunun a/ klasörü

`oyun/asker.js` yürüme, koşma, çömelme, nişan alma, silahı iki elle tutma ve düşme hareketlerini her karede hesaplar; hazır animasyon kullanılmaz.
