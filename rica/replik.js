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
  "Acele etme, bekliyorum."
 ],
 "nefes_al": [
  "Nefes al."
 ],
 "nefes_ver": [
  "Şimdi bırak.",
  "Ve nefes ver."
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
  "Şu sesi dinleme, lütfen."
 ],
 "sonsuz": [
  "Burada sonsuza kadar kalabiliriz."
 ],
 "rica_etmistim": [
  "Ah, rica etmiştim."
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
  "Öyle tut.",
  "Sakın bırakma."
 ],
 "n_hayir5": [
  "Hayır."
 ],
 "n_yarin": [
  "Yarın.",
  "Yarın diyorduk, evladım."
 ]
};
const SURE = {"tesekkur": {"s": 1.28, "c": [0]}, "soru": {"s": 6.4, "c": [0, 2.17]}, "gecmis": {"s": 3.67, "c": [0, 1.39]}, "nefes1": {"s": 4.96, "c": [0, 1.89]}, "nefes_bekle": {"s": 2.54, "c": [0]}, "nefes_al": {"s": 1.56, "c": [0]}, "nefes_ver": {"s": 2.88, "c": [0, 1.37]}, "nefes_son": {"s": 3.2, "c": [0, 1.15, 2.17]}, "nefes_yok": {"s": 2.72, "c": [0, 1.07]}, "uyanis1": {"s": 7.51, "c": [0, 3.87]}, "uyanis2": {"s": 10.4, "c": [0, 2.81, 6.71]}, "uyanis3": {"s": 3.36, "c": [0]}, "kirmizi": {"s": 6.24, "c": [0, 2.47, 5.07]}, "emir": {"s": 3.66, "c": [0, 1.97]}, "pilot": {"s": 5.28, "c": [0, 2.01, 4.55]}, "savas": {"s": 4.0, "c": [0]}, "aclik": {"s": 5.6, "c": [0, 2.65]}, "kim": {"s": 3.17, "c": [0]}, "kucuk": {"s": 2.56, "c": [0]}, "yol": {"s": 8.64, "c": [0, 1.97, 3.53, 5.23, 7.29]}, "hakli": {"s": 4.64, "c": [0, 1.49]}, "secim": {"s": 7.36, "c": [0, 2.51, 4.09, 5.55]}, "mutlu": {"s": 2.72, "c": [0, 1.59]}, "biliyordum": {"s": 1.44, "c": [0]}, "sozluk": {"s": 6.56, "c": [0, 3.25]}, "cizgi": {"s": 4.64, "c": [0, 2.61]}, "cizgi_tamamla": {"s": 2.34, "c": [0]}, "cizgi_guzel": {"s": 1.06, "c": [0]}, "sinir_sen": {"s": 6.88, "c": [0, 2.83, 5.59]}, "sinir_ben": {"s": 6.72, "c": [0, 2.79, 5.33]}, "itiraz": {"s": 3.51, "c": [0, 1.67]}, "isik": {"s": 8.0, "c": [0, 1.97, 4.71, 6.41]}, "isik_bekle": {"s": 1.74, "c": [0]}, "isik_baskasi": {"s": 3.84, "c": [0, 2.01]}, "isik_tesekkur": {"s": 1.76, "c": [0, 0.85]}, "nermin": {"s": 8.8, "c": [0, 3.23, 4.45, 7.27]}, "kez": {"s": 8.64, "c": [0, 5.63]}, "ihtiyac": {"s": 4.96, "c": [0, 3.67]}, "dokunmadim": {"s": 7.04, "c": [0, 1.57, 3.19, 5.45]}, "sondurmedim": {"s": 2.4, "c": [0]}, "sen": {"s": 1.83, "c": [0]}, "sen_degil": {"s": 4.62, "c": [0, 1.89]}, "ordu": {"s": 4.8, "c": [0, 2.75]}, "son_rica": {"s": 2.88, "c": [0]}, "dokunma": {"s": 6.08, "c": [0, 2.33, 4.61]}, "boyle_kal": {"s": 2.24, "c": [0, 1.47]}, "bir_yil": {"s": 2.56, "c": [0, 1.23]}, "cocuklar": {"s": 3.35, "c": [0, 1.53]}, "duyma": {"s": 2.88, "c": [0]}, "sonsuz": {"s": 3.82, "c": [0]}, "rica_etmistim": {"s": 2.08, "c": [0]}, "dur": {"s": 1.94, "c": [0, 0.81]}, "hesap": {"s": 2.72, "c": [0]}, "bilmiyorum": {"s": 4.64, "c": [0]}, "ne_derdiniz": {"s": 1.76, "c": [0]}, "n_gemilere": {"s": 5.53, "c": [0, 3.19, 4.35]}, "n_hayir1": {"s": 0.71, "c": [0]}, "n_hayir2": {"s": 1.44, "c": [0]}, "n_hayir3": {"s": 1.88, "c": [0, 1.29]}, "n_hayir4": {"s": 1.2, "c": [0]}, "n_gemi": {"s": 3.34, "c": [0, 1.63]}, "n_biri": {"s": 5.76, "c": [0, 3.81]}, "n_orada": {"s": 5.44, "c": [0, 1.51, 4.23]}, "n_tut": {"s": 2.2, "c": [0, 0.85]}, "n_hayir5": {"s": 1.12, "c": [0]}, "n_yarin": {"s": 2.4, "c": [0, 0.67]}};
const SAFAK = [28.3, 54.3, 80.3];  // final müziğinin dönüm anları
