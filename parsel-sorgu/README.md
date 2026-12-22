# Ada Parsel Sorgulama

Parselleri uydu haritasında kenar ölçüleriyle gösteren web sitesi. İki şekilde çalışır:

| | Dosya kipi (varsayılan) | Canlı sorgu |
|---|---|---|
| Parsel nasıl bulunur? | TKGM'nin resmî sitesinde bulunur, indirilen KML/GeoJSON burada açılır | İl, ilçe, mahalle, ada, parsel girilir veya haritaya dokunulur |
| Gereken | Yok | TKGM izni ve API adresi |

## Neden canlı sorgu kapalı?

[TKGM Parsel Sorgu kullanım koşulları](https://parselsorgu.tkgm.gov.tr/app/documents/parsel-sorgu-kullanim-kosullari-v.1.0.pdf) (madde 3), web servislerine TKGM'den izin almadan doğrudan veya dolaylı erişimi; madde 4 ise bilgilerin ticari kullanımını yasaklar. İzin aldıktan sonra size bildirilen adresle açın:

```bash
TKGM_API="https://…/api" npm start
```

Canlı sorgu gerçek serviste denenmedi, yalnızca örnek yanıtlarla test edildi. İzinle birlikte kimlik doğrulama bilgisi verilirse `server.js` içindeki `fetchTkgm` işlevine eklenmelidir.

## Çalıştırma

Node.js 18 veya üzeri yeterlidir, `npm install` gerekmez.

```bash
cd parsel-sorgu
npm start
```

Tarayıcıda <http://localhost:3000> adresini açın. Port için `PORT`, dışarıdan erişim için `HOST=0.0.0.0` ortam değişkenini kullanın. Testler: `npm test`.

## İnternette yayınlama

Dosya kipi sunucu gerektirmez. GitHub Pages için: depo **Settings → Pages → Deploy from a branch**, bu dal ve **/ (root)**. Kökteki `index.html` siteye yönlendirir. Canlı sorgu için `server.js` çalıştıran bir Node.js barındırması gerekir.

## Özellikler

- Uydu ve sokak haritası, parsel sınırı, kenar ölçüleri, çevre
- Dosyada varsa alan, nitelik, mevkii, pafta; yol tarifi, KML ve GeoJSON indirme
- Haritada dokunulan noktayı TKGM'nin resmî sitesinde açma
- Canlı kipte paylaşılabilir bağlantı ve son 10 sorgu
