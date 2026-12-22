# İç içe evrenler

Tarayıcıda çalışan, sonsuz iç içe geçmiş ve paralel evrenlerde uçulan gerçek zamanlı bir deneyim. Kütüphane kullanmaz, WebGL2 ister.

Çalıştırmak için bu klasörde `python3 -m http.server` komutunu ver ve `http://localhost:8000` adresini aç.

| Dosya | İçerik |
| --- | --- |
| `universe.js` | Evren üretimi, yol ve kodlar, gölgelendiricinin okuduğu tablo |
| `shaders.js` | Sahne (ışın yürütme), zamansal birikim, parlama, son görüntü |
| `app.js` | Çizim döngüsü, uçuş, otopilot, paralel dallar, arayüz |
| `audio.js` | Shepard tonuna dayalı üretken ses |

## Nasıl işliyor

- Her evren yarıçapı 10 olan bir küredir. İçindeki küreler de aynı ölçüde birer evrendir. Tek bir ışın bu sınırları geçerek ilerler, bu yüzden bir küreye girerken görüntü kesilmez.
- Bir sınır geçildiğinde koordinatlar yeni evrene göre yeniden ölçeklenir. Böylece derinlik ne olursa olsun sayı hassasiyeti bozulmaz.
- `up` ve `down` birbirinin tersi olan iki fonksiyondur. Her evrenin tek bir üst evreni vardır ve dışarı çıkıp dönen yolcu aynı evreni bulur.
- Paralel dal değişince kürelerin yeri aynı kalır; tür, renk ve zamanın akışı değişir. Ekrandaki her piksel tek bir dala ait olduğundan yedi dalı birden göstermek ek geçiş gerektirmez.
- Çözünürlük, ölçülen kare hızına göre kendini ayarlar.
