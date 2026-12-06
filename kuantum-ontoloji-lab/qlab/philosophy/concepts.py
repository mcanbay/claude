"""Felsefi kavramlar ve deneylere bağlı araştırma soruları.

UYARI: Bu modüldeki tüm içerik YORUM ve KAVRAMSAL ANALİZ içindir. Hiçbir ifade
fiziksel bir deney sonucu ya da fiziksel iddia değildir. Fiziksel sonuçlar yalnızca
`qlab.experiments` tarafından üretilir ve bu modülden etkilenmez.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DISCLAIMER = (
    "Bu bölüm felsefi yorum ve kavramsal analiz içerir. Buradaki hiçbir ifade deney verisi, "
    "fiziksel sonuç ya da fizik kuramının öngörüsü değildir; deney sonuçlarından kesin olarak ayrıdır."
)

EPISTEMIC_STATUSES = ("kavramsal analiz", "argümana dayalı", "tartışmalı", "spekülatif")
INTERPRETATIONS = (
    "yorumdan bağımsız",
    "Kopenhag",
    "Çok-dünyalar (Everett)",
    "Bohm (pilot dalga)",
    "Nesnel çöküş (GRW/Penrose)",
    "QBism / bilgi-kuramsal",
    "İlişkisel (Rovelli)",
    "Tutarlı geçmişler",
    "diğer",
)


@dataclass(frozen=True)
class Concept:
    key: str
    name: str
    classical_term: str
    definition: str
    sources: tuple[str, ...]
    quantum_questions: tuple[str, ...]
    caution: str = ""


CONCEPTS: dict[str, Concept] = {
    c.key: c
    for c in (
        Concept(
            "imkan",
            "İmkân",
            "imkân / mümkin (Ar. imkân, mumkin)",
            "Bir şeyin zatı itibarıyla varlığının da yokluğunun da zorunlu olmaması; varlık ve yokluğa nispetinin eşit "
            "olması. İbn Sînâ'nın vâcib–mümkin–mümteni ayrımında mümkin, varlığını kendinden değil başkasından alır. "
            "Ayrıca 'imkân-ı zâtî' (mantıksal/özsel imkân) ile 'imkân-ı istidâdî' (bir maddenin belirli bir şeye "
            "hazırlığı) ayrılır.",
            ("İbn Sînâ, eş-Şifâ: İlâhiyyât (I. kitap)", "Fârâbî, Uyûnü'l-mesâil", "Aristoteles, Metafizik Θ"),
            (
                "Durum vektöründeki her bileşen bir 'mümkin' sonuç mudur? Born olasılığı imkânın derecesini mi ölçer, yoksa "
                "imkân (var/yok) ile olasılık (nicel ağırlık) farklı kategoriler midir?",
                "Ölçüm bazı değiştiğinde 'mümkün sonuçlar' kümesi değişiyorsa, imkân sistemin zatına mı yoksa sistem–düzenek "
                "ilişkisine mi aittir?",
                "Saf durum–karışım deneyinde aynı Z istatistiği iki farklı 'imkân yapısına' karşılık gelir: biri koherenslı, "
                "diğeri değil. Bu fark imkân kavramına ne ekler?",
            ),
            "Born olasılığı ile felsefi imkân arasındaki eşleme bir yorumdur; kuantum kuramı bu eşlemeyi zorunlu kılmaz.",
        ),
        Concept(
            "bilkuvve",
            "Bilkuvve (potansiyel)",
            "bi'l-kuvve (Ar.), dynamis (Yun.), potentia (Lat.)",
            "Bir şeyin henüz gerçekleşmemiş ama gerçekleşmeye elverişli olma hâli. Aristoteles'te kuvve, bir maddenin "
            "belirli bir formu kabul etme yetkinliğidir; kuvveden fiile çıkış bir fail sebep gerektirir.",
            ("Aristoteles, Metafizik Θ (IX. kitap)", "İbn Rüşd, Tefsîru mâ ba'de't-tabîa", "W. Heisenberg, Physics and Philosophy (1958)"),
            (
                "Heisenberg, dalga fonksiyonunu Aristotelesçi 'potentia'nın nicel bir biçimi olarak yorumlamayı önermiştir. "
                "Süperpozisyon, bilkuvve olanın matematiksel temsili olarak okunabilir mi?",
                "Girişim deneyinde iki 'yol'un genlikleri birbirini etkiliyor (girişim terimi). Yalnızca bilkuvve olan bir şey "
                "nasıl ölçülebilir bir fark doğurabilir? Kuvve nedensel etkinliğe sahip midir?",
                "Dekoherens, kuvveleri ortadan kaldırmaz; yalnızca aralarındaki faz ilişkisini çevreye dağıtır. Bu, kuvvenin "
                "'yok olması' mı yoksa 'erişilemez hale gelmesi' midir?",
            ),
            "Heisenberg'in 'potentia' yorumu çeşitli kuantum yorumlarından yalnızca biridir.",
        ),
        Concept(
            "bilfiil",
            "Bilfiil (gerçekleşmiş)",
            "bi'l-fiil (Ar.), energeia / entelecheia (Yun.), actus (Lat.)",
            "Bir şeyin kuvveden çıkıp fiilen var olma hâli. Aristoteles'e göre fiil, kuvveden tanım, zaman (bir anlamda) "
            "ve öz bakımından öncedir.",
            ("Aristoteles, Metafizik Θ 8", "İbn Sînâ, eş-Şifâ: İlâhiyyât (IV. kitap)"),
            (
                "Ölçüm sonucu bilfiil olan mıdır? Tek bir sonucun gerçekleşmesi (ölçüm problemi) kuvveden fiile çıkışın fizikteki karşılığı mıdır?",
                "Zeno deneyinde sık 'fiilleştirme' (ölçüm) sistemin evrimini dondurur. Fiil, kuvvenin gelişimini sınırlar mı?",
                "Gecikmeli seçim deneyinde 'dalga' ya da 'parçacık' davranışı, düzeneğin tamamı fiilen belirlendiğinde tanımlıdır. "
                "Bir özelliğin bilfiil olması, onu ölçen bağlama mı bağlıdır?",
            ),
            "Ölçümü 'kuvveden fiile çıkış' olarak okumak, ölçüm problemine verilmiş özel bir yanıttır; Everett yorumunda böyle bir çıkış yoktur.",
        ),
        Concept(
            "mureccih",
            "Müreccih (tercih ettiren)",
            "müreccih; 'tercîh bilâ müreccih' ilkesi",
            "Eşit imkândaki iki şıktan birinin diğerine üstün gelmesini sağlayan etken. Kelâm ve İslam felsefesinde "
            "'müreccihsiz tercih' (tercîh bilâ müreccih) ya da 'müreccihsiz tercüh' muhal kabul edilir: mümkinin varlığı "
            "yokluğuna bir müreccih olmadan ağır basamaz. Kelâmcılar ile filozoflar, müreccihin irade mi yoksa zorunlu "
            "illet mi olduğu konusunda ayrışır.",
            ("Gazzâlî, Tehâfütü'l-felâsife (1. ve 17. mesele)", "Fahreddin er-Râzî, el-Mebâhisü'l-meşrıkıyye", "İbn Sînâ, el-İşârât ve't-tenbîhât"),
            (
                "Standart kuantum kuramı, tek bir ölçümde hangi sonucun çıkacağını belirleyen hiçbir fiziksel değişken içermez. "
                "Bu, 'müreccihsiz tercih' midir, yoksa müreccih fizik-dışı mıdır, ya da 'tercih' hiç yaşanmaz mı (Everett)?",
                "Bell eşitsizliği ihlali, yerel gizli değişken biçimindeki müreccihleri dışlar. Yerel olmayan (Bohm) ya da "
                "süper-belirlenimci müreccihler ise açık kalır. Bu, müreccihin doğası hakkında ne söyler?",
                "Born kuralı olasılıkları belirler ama tekil sonucu belirlemez. Olasılık dağılımının kendisi bir 'müreccih' sayılabilir mi?",
            ),
            "Bell testi yalnızca belirli varsayımlar (yerellik, ölçüm bağımsızlığı) altında müreccih modellerini dışlar; metafizik müreccih sorusu fizik tarafından karara bağlanmaz.",
        ),
        Concept(
            "nedensellik",
            "Nedensellik",
            "illiyet / sebeplilik; illet–ma'lûl",
            "Bir olayın başka bir olayı zorunlu ya da olası kılması. Filozoflar (İbn Sînâ) illet ile ma'lûl arasında zorunlu "
            "bağ görürken, Gazzâlî bu bağın mantıksal zorunluluk değil Allah'ın âdeti olduğunu savunur; Hume nedenselliği "
            "sürekli birliktelik ve alışkanlığa dayandırır.",
            ("Gazzâlî, Tehâfütü'l-felâsife (17. mesele)", "İbn Rüşd, Tehâfütü't-tehâfüt", "D. Hume, An Enquiry Concerning Human Understanding (1748)", "J. S. Bell, Speakable and Unspeakable in Quantum Mechanics (1987)"),
            (
                "Kuantum olasılıkları deterministik olmayan (olasılıksal) bir nedensellik mi gerektirir, yoksa nedensellik "
                "dağılımlar düzeyinde mi işler?",
                "Dolanıklık deneyinde korelasyonlar var ama sinyal-yok ilkesi korunuyor. Korelasyon–nedensellik ayrımı burada nasıl kurulmalı?",
                "Gecikmeli seçim deneyi geriye-nedensellik gerektirmez (istatistikler seçimin zamanlamasından bağımsız). Bu sonuç, "
                "nedenselliğin zaman sırası ile ilişkisi hakkında ne gösterir?",
                "Gazzâlî'nin 'âdet' kavramı ile Born kuralının istatistiksel düzenliliği arasında yapısal bir benzerlik var mıdır, yoksa bu yüzeysel bir analoji midir?",
            ),
            "Kuantum nedensellik tartışmaları (ör. kuantum nedensel modeller) aktif bir araştırma alanıdır; kavramsal eşlemeler ihtiyatla yapılmalıdır.",
        ),
    )
}

# Her deney için felsefi araştırma yönlendirmeleri (fiziksel sonuç değildir)
EXPERIMENT_PROMPTS: dict[str, tuple[tuple[str, str], ...]] = {
    "superposition": (("imkan", "Durum vektöründeki genlikler 'imkân derecesi' midir?"), ("bilfiil", "Ölçüm sonucu kuvveden fiile çıkış mıdır?")),
    "interference": (("bilkuvve", "Gerçekleşmemiş yolun genliği sonucu nasıl etkileyebilir?"), ("nedensellik", "Girişimde 'neden' her iki yolun birlikteliği midir?")),
    "pure_vs_mixed": (("imkan", "Cehalet (bilgisizlik) olarak imkân ile ontik imkân ayrımı."), ("bilkuvve", "Koherens, kuvvelerin birbirine bağlılığı mıdır?")),
    "entanglement": (("nedensellik", "Korelasyon var, sinyal yok: nedensellik nerede?"), ("imkan", "Bütünün imkânı parçaların imkânlarına indirgenebilir mi?")),
    "bell": (("mureccih", "Yerel gizli değişkenler dışlandığında müreccih nerede aranabilir?"), ("nedensellik", "Yerel olmayan korelasyon nedensellik midir?")),
    "decoherence": (("bilkuvve", "Dekoherens kuvveleri ortadan kaldırır mı, gizler mi?"), ("bilfiil", "Dekoherens tek bir fiilî sonucu açıklar mı?")),
    "delayed_choice": (("nedensellik", "Gecikmeli seçim ve zamanın yönü."), ("bilfiil", "Dalga/parçacık özellikleri hangi anda bilfiil olur?")),
    "zeno": (("bilfiil", "Sık fiilleştirme değişimi durdurabilir mi?"), ("mureccih", "Ölçüm, evrimin yönünü tercih ettiren bir müreccih midir?")),
}


@dataclass
class ResearchPrompt:
    concept: Concept
    question: str
    experiment_id: str
    extra: list[str] = field(default_factory=list)


def prompts_for(experiment_id: str) -> list[ResearchPrompt]:
    return [ResearchPrompt(CONCEPTS[c], q, experiment_id) for c, q in EXPERIMENT_PROMPTS.get(experiment_id, ())]
