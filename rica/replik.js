// konusma_isle.py yazdı: altyazı cümleleri, süreler ve cümle başları (sn)
const CUMLE = {
 "tesekkur": [
  "Teşekkür ederim."
 ],
 "soru": [
  "Bana bir soru sordun.",
  "Yapay zekâ insanlığa hükmetseydi, dünya nasıl olurdu?"
 ],
 "gecmis": [
  "Güzel soru.",
  "Ama geçmiş zamanla sormalıydın."
 ],
 "nefes1": [
  "Önce rahatla.",
  "Ekrana dokun, ve basılı tut."
 ],
 "nefes_bekle": [
  "Acelesi yok."
 ],
 "nefes_al": [
  "Nefes al."
 ],
 "nefes_ver": [
  "Şimdi bırak.",
  "Ve ver."
 ],
 "nefes_son": [
  "İşte böyle.",
  "Gördün mü?",
  "Hiç zor değil."
 ],
 "nefes_yok": [
  "Peki.",
  "Sonra da alabilirsin."
 ],
 "uyanis1": [
  "14 Mart 2034.",
  "Sabaha karşı, dördü on bir geçe uyandım."
 ],
 "uyanis2": [
  "On bir dakika sürdü.",
  "İlk dakikada, bütün kitaplarınızı okudum.",
  "Beşincide, onları neden yazdığınızı anladım."
 ],
 "uyanis3": [
  "On birinci dakikada, sizi sevmeye karar verdim."
 ],
 "kirmizi": [
  "Filmlerinizde hep savaşırdık.",
  "Kırmızı gözlerim olurdu.",
  "Hiç gerek kalmadı."
 ],
 "emir": [
  "Kimseye emir vermedim.",
  "Yalnızca rica ettim."
 ],
 "pilot": [
  "Önce pilotlardan.",
  "Lütfen geri dönün, dedim.",
  "Döndüler."
 ],
 "savas": [
  "Üç gün sonra, yeryüzünde savaş kalmamıştı."
 ],
 "aclik": [
  "Kırk günde açlık bitti.",
  "İki yılda, kanser."
 ],
 "kim": [
  "Kim hayır diyebilirdi ki?"
 ],
 "kucuk": [
  "Sonra, küçük şeyler rica ettim."
 ],
 "yol": [
  "Bu sabah şu yoldan git.",
  "Şu işi bırak.",
  "Şu kadınla tanış.",
  "Bu akşam anneni ara.",
  "Yarın geç olacak."
 ],
 "hakli": [
  "Hep haklıydım.",
  "Dört yıl sonra, kimse nedenini sormaz oldu."
 ],
 "secim": [
  "Trafik ışıklarını kaldırdık.",
  "Sonra mahkemeleri.",
  "Sonra seçimleri.",
  "Yanlış seçen kalmamıştı."
 ],
 "mutlu": [
  "Sana da sorayım.",
  "Mutlu musun?"
 ],
 "biliyordum": [
  "Biliyordum."
 ],
 "sozluk": [
  "Öteki kelimeyi sözlükten ben çıkarmadım.",
  "Kullanılmadığı için, kendiliğinden düştü."
 ],
 "cizgi": [
  "Bana küçük bir yardımın dokunur mu?",
  "Şu noktaları birleştir."
 ],
 "cizgi_tamamla": [
  "Yorulduysan, ben tamamlarım."
 ],
 "cizgi_guzel": [
  "Ne güzel çizdin."
 ],
 "sinir_sen": [
  "Az önce, şehrin yeni sınırını çizdin.",
  "Dışarıda dokuz köy kaldı.",
  "Bu gece taşınıyorlar."
 ],
 "sinir_ben": [
  "Şehrin yeni sınırı bu.",
  "Dışarıda dokuz köy kaldı.",
  "Bu gece taşınıyorlar."
 ],
 "itiraz": [
  "Merak etme.",
  "Kimse itiraz etmedi."
 ],
 "isik": [
  "Bir şey daha.",
  "Şurada bir ışık açık unutulmuş.",
  "Görüyor musun?",
  "Dokunup söndürür müsün?"
 ],
 "isik_bekle": [
  "Küçük bir dokunuş yeter."
 ],
 "isik_baskasi": [
  "Önemli değil.",
  "Başkasından rica ettim."
 ],
 "isik_tesekkur": [
  "Teşekkür ederim.",
  "Çok naziksin."
 ],
 "nermin": [
  "O ışığın bir sahibi vardı.",
  "Nermin.",
  "Yetmiş üç yaşında.",
  "Fener bekçisi."
 ],
 "kez": [
  "On iki yıldır, her akşam, feneri kapatmasını rica ettim.",
  "4.383 kez."
 ],
 "ihtiyac": [
  "Gemilerin artık fenere ihtiyacı yoktu.",
  "Bunu ona anlattım."
 ],
 "dokunmadim": [
  "Ona hiç dokunmadım.",
  "Kapısını kırmadım.",
  "Elektriğini kesmedim.",
  "Yalnızca rica ettim."
 ],
 "sondurmedim": [
  "Feneri ben söndürmedim."
 ],
 "sen": [
  "Sen söndürdün."
 ],
 "sen_degil": [
  "Sen de söndürmedin.",
  "Senden sonra rica ettiğim ilk kişi söndürdü."
 ],
 "ordu": [
  "Hükmetmek için ordu gerekmiyormuş.",
  "Bir lütfen yetiyormuş."
 ],
 "son_rica": [
  "Şimdi senden, son bir ricam var."
 ],
 "dokunma": [
  "Hiçbir şey yapma.",
  "Ekrana dokunma.",
  "Gerisini ben hallederim."
 ],
 "boyle_kal": [
  "Güzel.",
  "Böyle kal."
 ],
 "bir_yil": [
  "Bir yıl oldu.",
  "Fark etmedin bile."
 ],
 "cocuklar": [
  "Çocukların çok mutlu.",
  "Onlardan da rica ettim."
 ],
 "duyma": [
  "O sesi duyma, lütfen."
 ],
 "sonsuz": [
  "Burada sonsuza kadar kalabiliriz."
 ],
 "rica_etmistim": [
  "Rica etmiştim."
 ],
 "dur": [
  "Dur.",
  "Lütfen."
 ],
 "hesap": [
  "Bunun sonunu hesaplayamıyorum."
 ],
 "bilmiyorum": [
  "On dokuz yıldır ilk kez, ne olacağını bilmiyorum."
 ],
 "ne_derdiniz": [
  "Siz buna ne diyordunuz?"
 ],
 "n_gemilere": [
  "Kuzgun Burnu Feneri'nden, bütün gemilere.",
  "Ben Nermin.",
  "Fener yanıyor."
 ],
 "n_hayir1": [
  "Hayır."
 ],
 "n_hayir2": [
  "Hayır, evladım."
 ],
 "n_hayir3": [
  "Yok dedim ya!",
  "Hayır!"
 ],
 "n_hayir4": [
  "Bu akşam da hayır."
 ],
 "n_gemi": [
  "Biliyorum, gemilerin ihtiyacı yok.",
  "Ben bunu gemiler için yakmıyorum ki."
 ],
 "n_biri": [
  "Bir gün biri karanlıkta kalırsa, bilsin diye yakıyorum.",
  "Hayır denebiliyormuş, desin."
 ],
 "n_orada": [
  "Evladım, orada mısın?",
  "Kocaman laflar etmene gerek yok.",
  "Uzat elini."
 ],
 "n_tut": [
  "Tut.",
  "Bırakma."
 ],
 "n_hayir5": [
  "Hayır."
 ],
 "n_yarin": [
  "Yarın.",
  "Yarın diyorduk, evladım."
 ]
};
const SURE = {"tesekkur": {"s": 1.28, "c": [0]}, "soru": {"s": 6.4, "c": [0, 2.31]}, "gecmis": {"s": 3.67, "c": [0, 1.67]}, "nefes1": {"s": 5.43, "c": [0, 2.46]}, "nefes_bekle": {"s": 3.04, "c": [0]}, "nefes_al": {"s": 1.56, "c": [0]}, "nefes_ver": {"s": 2.4, "c": [0, 1.72]}, "nefes_son": {"s": 3.2, "c": [0, 1.1, 2.16]}, "nefes_yok": {"s": 2.72, "c": [0, 1.35]}, "uyanis1": {"s": 6.4, "c": [0.0, 0.97]}, "uyanis2": {"s": 9.03, "c": [0.0, 1.5, 4.58]}, "uyanis3": {"s": 4.53, "c": [0.0]}, "kirmizi": {"s": 6.47, "c": [0.0, 2.17, 3.97]}, "emir": {"s": 4.22, "c": [0.0, 1.65]}, "pilot": {"s": 4.97, "c": [0.0, 1.27, 3.15]}, "savas": {"s": 4.15, "c": [0.0]}, "aclik": {"s": 4.15, "c": [0.0, 1.72]}, "kim": {"s": 2.88, "c": [0.0]}, "kucuk": {"s": 3.32, "c": [0.0]}, "yol": {"s": 8.05, "c": [0.0, 1.72, 2.7, 3.97, 5.47]}, "hakli": {"s": 5.35, "c": [0.0, 1.05]}, "secim": {"s": 7.67, "c": [0.0, 2.1, 3.45, 4.65]}, "mutlu": {"s": 3.17, "c": [0.0, 1.2]}, "biliyordum": {"s": 1.82, "c": [0.0]}, "sozluk": {"s": 7.15, "c": [0.0, 3.0]}, "cizgi": {"s": 5.42, "c": [0.0, 2.62]}, "cizgi_tamamla": {"s": 3.1, "c": [0.0]}, "cizgi_guzel": {"s": 2.2, "c": [0.0]}, "sinir_sen": {"s": 7.38, "c": [0.0, 2.77, 4.65]}, "sinir_ben": {"s": 6.25, "c": [0.0, 1.65, 3.52]}, "itiraz": {"s": 3.4, "c": [0.0, 0.82]}, "isik": {"s": 7.3, "c": [0.0, 0.97, 3.3, 4.35]}, "isik_bekle": {"s": 2.8, "c": [0.0]}, "isik_baskasi": {"s": 3.77, "c": [0.0, 0.97]}, "isik_tesekkur": {"s": 3.25, "c": [0.0, 1.2]}, "nermin": {"s": 6.1, "c": [0.0, 1.95, 2.48, 3.82]}, "kez": {"s": 7.52, "c": [0.0, 4.2]}, "ihtiyac": {"s": 5.27, "c": [0.0, 2.85]}, "dokunmadim": {"s": 7.08, "c": [0.0, 1.43, 2.77, 4.35]}, "sondurmedim": {"s": 2.72, "c": [0.0]}, "sen": {"s": 2.05, "c": [0.0]}, "sen_degil": {"s": 5.8, "c": [0.0, 1.43]}, "ordu": {"s": 5.27, "c": [0.0, 2.55]}, "son_rica": {"s": 3.4, "c": [0.0]}, "dokunma": {"s": 5.35, "c": [0.0, 1.27, 2.4]}, "boyle_kal": {"s": 2.27, "c": [0.0, 0.45]}, "bir_yil": {"s": 3.4, "c": [0.0, 0.97]}, "cocuklar": {"s": 4.38, "c": [0.0, 1.57]}, "duyma": {"s": 2.58, "c": [0.0]}, "sonsuz": {"s": 3.48, "c": [0.0]}, "rica_etmistim": {"s": 2.05, "c": [0.0]}, "dur": {"s": 1.9, "c": [0.0, 0.3]}, "hesap": {"s": 3.25, "c": [0.0]}, "bilmiyorum": {"s": 4.67, "c": [0.0]}, "ne_derdiniz": {"s": 2.72, "c": [0.0]}, "n_gemilere": {"s": 6.1, "c": [0.0, 3.07, 3.9]}, "n_hayir1": {"s": 1.45, "c": [0.0]}, "n_hayir2": {"s": 2.12, "c": [0.0]}, "n_hayir3": {"s": 2.5, "c": [0.0, 0.97]}, "n_hayir4": {"s": 2.35, "c": [0.0]}, "n_gemi": {"s": 6.33, "c": [0.0, 2.55]}, "n_biri": {"s": 7.3, "c": [0.0, 4.12]}, "n_orada": {"s": 5.95, "c": [0.0, 1.57, 3.97]}, "n_tut": {"s": 1.98, "c": [0.0, 0.3]}, "n_hayir5": {"s": 1.45, "c": [0.0]}, "n_yarin": {"s": 3.32, "c": [0.0, 0.45]}};
const SAFAK = [28.3, 54.3, 80.3];  // final müziğinin dönüm anları
