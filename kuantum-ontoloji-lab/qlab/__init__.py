"""Kuantum Ontolojisi Araştırma Laboratuvarı (qlab).

Katmanlar:
    config        → tekrarlanabilir deney parametreleri (ExperimentConfig)
    states        → kuantum durum hazırlama (genlik, göreli faz, GHZ, W, ...)
    measurement   → ölçüm bazları ve sayımlardan beklenen değerler
    noise         → gürültü modelleri (Qiskit Aer)
    exact         → ideal (gürültüsüz) olasılık dağılımlarının kesin hesabı
    analysis      → saflık, entropi, dolanıklık ölçütleri, Bloch vektörleri
    stats         → istatistiksel testler (χ², TVD, Hellinger, ...)
    backends      → simülatör / gerçek donanım soyutlaması
    experiments   → sekiz deney modülü
    comparison    → simülatör ↔ donanım karşılaştırması
    export        → CSV / JSON dışa aktarımı ve tekrar-üretim manifestosu
    philosophy    → felsefi araştırma notları (fiziksel verilerden AYRI tutulur)
    visualization → Bloch küresi, yoğunluk matrisi, histogram, devre çizimi
"""

__version__ = "1.0.0"
