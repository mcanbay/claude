# Ada Parsel Sorgulama

TKGM verisiyle il, ilçe, mahalle, ada ve parsel numarasından ya da haritadaki bir noktadan parsel bulan web sitesi.

## Çalıştırma

Node.js 18 veya üzeri yeterlidir, `npm install` gerekmez.

```bash
cd parsel-sorgu
npm start
```

Tarayıcıda <http://localhost:3000> adresini açın. Port için `PORT`, dışarıdan erişim için `HOST=0.0.0.0` ortam değişkenini kullanın. Testler: `npm test`.

## Özellikler

- İl, ilçe, mahalle, ada, parsel ile sorgu; adası olmayan parsellerde ada boş bırakılır
- Haritaya dokunarak veya cihaz konumundan sorgu
- Uydu ve sokak haritası, parsel sınırı, kenar ölçüleri
- Tapu alanı, nitelik, mevkii, pafta; yol tarifi, KML ve GeoJSON indirme
- Paylaşılabilir bağlantı ve tarayıcıda saklanan son 10 sorgu

## Bilinmesi gerekenler

- `server.js`, tarayıcının doğrudan erişemediği TKGM servisine istekleri aktarır. Bu nedenle site yalnızca statik dosya sunan bir barındırmada çalışmaz.
- Kullanılan TKGM adresleri herkese açık, belgelenmiş bir API değildir; değişebilir ve sorgu sınırı uygulayabilir. Siteyi herkese açmadan önce TKGM kullanım koşullarını inceleyin.
- Malik (tapu sahibi) bilgisi sunulmaz. Sonuçlar bilgi amaçlıdır, hukuki belge yerine geçmez.
