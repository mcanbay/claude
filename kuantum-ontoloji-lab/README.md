# Kuantum Ontolojisi Araştırma Laboratuvarı (`qlab`)

Python, **Qiskit**, **Qiskit Aer**, **NumPy**, **QuTiP** ve **Streamlit** ile geliştirilmiş, 1–10 qubit
destekleyen, modüler ve test edilebilir bir kuantum deney laboratuvarı. Her deney matematiksel açıklama,
araştırma hipotezi, deney sonucu ve fiziksel çıkarımlar olarak ayrı bölümlerde sunulur. Felsefi
değerlendirmeler (imkân, bilkuvve, bilfiil, müreccih, nedensellik) **ayrı bir modülde ve ayrı bir dosyada**
tutulur. Bu notlar fiziksel sonuçları hiçbir zaman değiştiremez.

## Kurulum ve çalıştırma

```bash
cd kuantum-ontoloji-lab
pip install -r requirements.txt          # ya da: pip install -e ".[ibm,dev]"
streamlit run app.py                      # web arayüzü
python -m qlab list                       # komut satırı
python -m pytest                          # 105 test
```

## Deney modülleri

| # | Modül | Qubit | Ne sınanıyor | Hipotez ölçütü |
|---|-------|-------|--------------|----------------|
| 1 | `superposition` Süperpozisyon ve ölçüm | 1–10 | Born kuralı, göreli fazın baz bağımlılığı, Pauli tomografisi | χ² uyum testi (seyrek dağılımda qubit marjinalleri + Bonferroni) |
| 2 | `interference` Kuantum girişimi | 1–10 | Mach–Zehnder H·P(φ)·H, yol-bilgisi dedektörü, D²+V² ≤ 1 | Uydurulan görünürlük ↔ V = \|cos(θ_d/2)\| |
| 3 | `pure_vs_mixed` Saf durum ↔ istatistiksel karışım | 1–10 | Aynı Z istatistiği, tamamlayıcı bazda ayrışma; karışım gerçek klasik rastgelelikle (K üyeli topluluk) üretilir | Teori-yönlü ayrım D_A ≥ max(0.1, 3σ) |
| 4 | `entanglement` Kuantum dolanıklığı | 2–10 | Korelasyon matrisleri, Σ=\|XX\|+\|YY\|+\|ZZ\| tanığı, GHZ parite-salınımı sadakati, sinyal-yok testi | (Σ−1)/σ > 3 veya (F−½)/σ > 3 |
| 5 | `bell` Bell eşitsizliği | 2–10 | CHSH (n=2, ayarlanabilir açılar), Mermin (n≥3, 2^(n−1) ölçüm ayarı) | (\|S\|−sınır)/σ > 3 |
| 6 | `decoherence` Dekoherens | 1–10 | QuTiP Lindblad (T1, T2) dinamiği, Loschmidt yankısı, GHZ'de e^(−nt/T2) ölçeklemesi | SPAM-düzeltilmiş artık RMSE |
| 7 | `delayed_choice` Gecikmeli seçim (devre modeli) | 2–10 | Kuantum-kontrollü ışın bölücü (Ionicioiu–Terno), klasik ara-ölçüm kipi, "önce/sonra" seçim | χ² homojenlik (Bonferroni) + dalga/parçacık görünürlükleri |
| 8 | `zeno` Kuantum Zeno etkisi | 1–10 | P_N = cos^(2N)(Θ/2N); ara-devre ölçüm ya da yardımcı-qubit (CNOT kaydı) | Anlamlı artış ve RMSE ≤ tolerans |

Kullanıcı şunları değiştirebilir: durum ailesi (çarpım, GHZ, W, Bell, eşit süperpozisyon, baz durumu, özel genlik
vektörü), **genlikler** (|α|²), **göreli faz** φ, **ölçüm bazı** (Z, X, Y ya da özel n(θ,φ)), **gürültü modeli ve
seviyesi** (depolarizasyon, genlik/faz sönümü, okuma hatası, birleşik), **ölçüm sayısı**, tohum ve her deneyin kendi
parametreleri.

**Görselleştirmeler:** etkileşimli Bloch küresi (indirgenmiş durumlar, tomografi kestirimleri, Lindblad yörüngesi),
yoğunluk matrisi (|ρ|, Re, Im, faz, 3B; n>6 için seçilen qubitlere indirgenmiş), durum vektörü (|c|² + faz rengi),
hata çubuklu ölçüm histogramı (deney ↔ ideal teori), Qiskit devre çizimi + OpenQASM 3, tarama eğrileri, korelasyon
ısı haritaları.

## Mimari

```
qlab/
├── config.py          ExperimentConfig / StateSpec / BasisSpec / NoiseSpec (+ SHA-256 parmak izi)
├── states.py          durum hazırlama devreleri (tersinir; StatePreparation)
├── measurement.py     baz dönüşümleri, marjinaller, parite beklenen değerleri
├── exact.py           ideal dağılımların kesin hesabı (ara ölçüm, reset, if_test dahil)
├── noise.py           NoiseSpec → Aer NoiseModel; delay → T1/T2 termal gevşeme
├── analysis.py        saflık, entropi, koherens, concurrence (QuTiP), negatiflik, Bloch
├── stats.py           χ², TVD, Hellinger, KL, Wilson aralığı
├── results.py         sonuç veri yapıları (felsefi alan YOK)
├── experiments/       Experiment temel sınıfı + 8 deney (build → run → analyze)
├── backends/          QuantumBackend soyutlaması
│   ├── simulator.py       Aer (ideal/gürültülü; gerektiğinde yoğunluk matrisi yöntemi)
│   ├── qiskit_adapter.py  herhangi bir Qiskit BackendV2 (sahte IBM cihazları, IonQ, Braket…)
│   ├── ibm.py             IBM Quantum gerçek donanım (SamplerV2)
│   ├── external.py        başka ortamda koşturulmuş sayımları içe aktarma
│   └── registry.py        kayıt + `qlab.backends` giriş noktası eklentileri
├── comparison.py      simülatör ↔ donanım karşılaştırması (TVD, Hellinger, KL, χ² homojenlik, metrik farkları)
├── export.py          CSV / JSON / ZIP dışa aktarım, tekrarlanabilirlik manifestosu
├── philosophy/        kavramlar, araştırma yönlendirmeleri, NoteStore (ayrı JSON deposu)
├── visualization.py   Plotly / Matplotlib figürleri
└── cli.py             python -m qlab {list, run, replay}
app.py                 Streamlit arayüzü (ince katman; tüm mantık qlab içinde)
```

Her deney aynı yaşam döngüsünü izler: `build(cfg)` donanıma taşınabilir devreleri üretir, ideal teorik
dağılımlar `exact.ideal_distribution` ile kesin olarak hesaplanır, devreler **herhangi bir arka uçta**
koşturulur, `analyze()` metrikleri, hipotez kararını ve veriye dayalı fiziksel çıkarımları üretir.

## Gerçek donanım ve karşılaştırma

* **Sahte donanım** (`fake`): gerçek IBM cihazlarının kalibrasyon verisiyle gürültü; kimlik bilgisi gerekmez.
* **IBM Quantum** (`ibm`): token arayüzde girilir ya da `QISKIT_IBM_TOKEN` ortam değişkeninden okunur;
  dışa aktarılan dosyalara asla yazılmaz.
* **Harici sonuçlar** (`external`): devreleri QASM 3 olarak indirin, herhangi bir donanımda koşturun,
  `{"devre adı": {"bit dizisi": sayım}}` JSON'unu yükleyin; analiz simülatörle **birebir aynı kodla** yapılır.
* Arayüzdeki "Simülatör ↔ Donanım" sekmesi aynı yapılandırmayı ikinci arka uçta koşturur ve devre devre
  karşılaştırır.

Yeni sağlayıcı eklemek:

```python
from qlab.backends import QuantumBackend, register_backend
from qlab.backends.base import BackendRunResult

class BenimDonanimim(QuantumBackend):
    name, is_hardware = "benim_cihazim", True
    def _run_batch(self, circuits, shots, seed, **options):
        counts = ...  # sağlayıcı API'si
        return BackendRunResult(counts, self.name, True)

register_backend("benim", "Benim cihazım", lambda **kw: BenimDonanimim())
```

Ya da bir Qiskit BackendV2'yi doğrudan sarın: `QiskitBackendAdapter(provider.get_backend("..."))`.
Paketler `[project.entry-points."qlab.backends"]` ile eklenti olarak da kayıt olabilir. Yeni bir deney ise
`Experiment` alt sınıfı yazılıp `qlab.experiments.register_experiment()` ile eklenir.

## Tekrarlanabilirlik ve dışa aktarım

Her koşu şunları üretir: `config.json` (tam parametreler + SHA-256 parmak izi + yazılım sürümleri),
`result.json` (bölümler, metrikler, hipotez kararı, sayımlar, teorik dağılımlar, OpenQASM 3 devreleri, ≤5 qubit
için yoğunluk matrisleri), `counts.csv`, `metrics.csv`, `series.csv`, `table_*.csv`.

```bash
python -m qlab run bell -n 2 --shots 4096 --noise depolarizing --level 0.02 --out data/runs
python -m qlab replay data/runs/<klasör>/config.json --check   # → "BİREBİR AYNI ✓"
```

Aynı tohum ve aynı yazılım sürümleriyle simülatör sayımları bit bit tekrarlanır (testlerle doğrulanır).

## Fizik ↔ felsefe ayrımı

* `ExperimentResult` yapısında felsefi alan yoktur; sonuç JSON'unda felsefi terim bulunmadığı testle denetlenir.
* Notlar `data/philosophy_notes.json` dosyasında tutulur. Bir not bir koşuya yalnızca **salt-okunur alıntı**
  (derin kopya: run_id, hipotez kararı, seçili metrikler) ile bağlanır.
* Her not bir **epistemik statü** (kavramsal analiz / argümana dayalı / tartışmalı / spekülatif) ve bir
  **yorum çerçevesi** (Kopenhag, Everett, Bohm, QBism…) taşır. Dışa aktarımlarda "FELSEFİ YORUM — fiziksel
  sonuç değildir" ibaresi bulunur.

## Bilinen sınırlılıklar

* Bell deneyi kuantum öngörüsünü doğrular; yerellik ve özgür-seçim açıkları kapatılmadığından kesin bir
  Bell testi değildir (arayüzde de belirtilir).
* Gürültülü 10 qubit Mermin testi 512 devre gerektirir ve ~25 sn sürebilir.
* Ara-devre ölçüm kullanan kipler (Zeno `mid_circuit`, gecikmeli seçim `classical`) dinamik devre destekleyen
  donanım ister; yardımcı-qubit / kuantum kipleri her donanımda çalışır.
