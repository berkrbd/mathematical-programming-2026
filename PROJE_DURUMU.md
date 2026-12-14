# Proje durum özeti ve yapılacaklar

**IE415 / IE515 Mathematical Programming — Fall 2026**  
**Güncelleme: 14 Aralık 2026 (Part I ve Part II)**  
Bu belge ortak çalışma ve görev takibi içindir; nihai teslim raporu değildir.

## 1. Projenin kapsamı

| Bölüm | Puan | Durum |
|---|---:|---|
| Part I – Mathematical Modelling | 30 | İki sayfalık İngilizce rapor hazır; ortak son kontrol ve demo kaldı |
| Part II – Algorithm Implementation | 30 | 153 doğrulanmış deney, rapor ve çalışma notları hazır; büyük dosyaların GitHub aktarımı ve demo kaldı |
| Part III – Optimization Solvers | 40 | Model ve HiGHS ön sonuçları main'de; uygulama PR #1'de |

Hoca iki kişilik çalışma, kısa sunum/demo ve her iki kişinin de üç bölümü açıklayabilmesini istiyor. Değerlendirmede matematiksel modelleme, yapılan deneyler ve bunların açıklamaları öncelikli; yazılımın gereksiz yere karmaşıklaştırılması gerekmiyor.

## 2. Part I — Mathematical Modelling (30 puan)

**Konu:** Supply Chain Disruption and Resource Allocation.

**Seçilen makale:** Pichler & Farmer (2022), *Simultaneous supply and demand constraints in input–output networks: the case of Covid-19 in Germany, Italy, and Spain*. [DOI](https://doi.org/10.1080/09535314.2021.1926934) · [Açık tam metin](https://arxiv.org/abs/2101.07818).

### Şu ana kadar yapılanlar

- [x] Proje yönergesinin incelenmesi, alternatif konu ve makalelerin değerlendirilmesi.
- [x] Makalenin seçilmesi; arz ve talep şokları ile sektörler arası bağımlılıkların incelenmesi.
- [x] Input-output matrisi, Leontief denklemi ve iki LP modelinin (toplam üretim ve nihai tüketim maksimizasyonu) matematiksel analizi.
- [x] Temsili iki ve üç sektör örnekleri, kısıtların ve uygulanabilir bölgenin açıklanması.
- [x] Modelin güçlü/zayıf yönleri, pratik çözülebilirliği ve alternatif kaynak dağıtım kurallarının değerlendirilmesi.
- [x] [13 sayfalık Türkçe çalışma notları](part1/Math_Prog_Part_I_Detayli_Calisma_Notlari.pdf).

Çalışmanın konusu bitirme projesindeki arz kesintisi ve kaynak tahsisi yaklaşımıyla ilişkili. Part I için özgün Türkiye verisi toplamak veya makaledeki tüm deneyleri yeniden yapmak zorunlu değil.

### Kalan işler

- [ ] İki kişinin de çalışma notlarını ve makalenin LP formülasyonlarını okuması.
- [ ] Özellikle amaç fonksiyonları, varsayımlar, modelin sınırlamaları ve çözülebilirlik hakkındaki kendi değerlendirmelerimizin netleştirilmesi.
- [x] [İki sayfalık İngilizce teslim raporu](part1/Part_I_Report.pdf) hazır.
- [ ] Teslim öncesi iki grup üyesinin isim/öğrenci numarası gereksinimlerini ve raporu kontrol etmesi.
- [ ] Makale atıflarının, denklemlerin ve kaynakların kontrolü; öğretici örnekleri makalenin gerçek bulgularıyla karıştırmamak.
- [ ] Sunum için modelleri ve neden farklı ekonomik öncelikleri temsil ettiklerini anlatabilmek.

## 3. Part II — Gauss-Newton (30 puan)

### 14 Aralık güncellemesi (öncelikli)

- [x] 153 deney tamamlandı; 144 referans doğruluğu, 134 tolerans durması. Armijo + scaled stopping: 9/9 doğruluk ve 9/9 durma.
- [x] 492 sayısal gözlem ikinci NIST metniyle eşleşti; tekrar deneylerinin CSV hash'leri aynı. Özgün .dat dosyası byte düzeyinde doğrulanmadı.
- [x] Sabit adım, tolerans, linear solver ve Armijo rho taramaları; grafikler ve İngilizce PDF rapor yerelde tamamlandı.
- [x] [Nihai kod ve rapor metni](part2/README.md), [doğrulama](part2/VERIFICATION.md), [toplu sonuçlar](part2/results_full/aggregate_summary.csv) GitHub'da.
- [x] Türkçe çalışma PDF'i yerelde hazır.
- [ ] PDF, PNG ve tam CSV arşivinin GitHub aktarımı.
- [ ] İki grup üyesinin son okuması, kimlik bilgisi kontrolü ve demo.

Aşağıdaki ilk plan ve pilot bulguları tarihsel kayıt olarak korunmuştur.

Hoca algoritmayı ve üç problemi belirledi: DanWood, Gauss1, Hahn1. Yeni bir konu seçmemiz gerekmiyor. Özgün katkımız deney tasarımımız ve sonuçlara ilişkin matematiksel açıklamalarımız olacak.

### Şu ana kadar yapılanlar

- [x] NIST modelleri, başlangıç noktaları ve sertifikalı referans değerleri incelendi.
- [x] Gauss-Newton türetildi: residual, Jacobian, gradient, yaklaşık Hessian ve doğrusal least squares alt problemi.
- [x] Üç modelin analitik Jacobian fonksiyonları yazıldı ve sayısal olarak kontrol edildi.
- [x] Genel Gauss-Newton algoritması; sabit adım ve Armijo backtracking seçenekleri geliştirildi.
- [x] Normal ve ölçeklendirilmiş gradient durdurma kriterleri eklendi.
- [x] Üç problem × üç başlangıç noktası × üç konfigürasyon = 27 ön deney yapıldı.

Kodlar: [gauss_newton.py](part2/gauss_newton.py), [problems.py](part2/problems.py), [run_tests.py](part2/run_tests.py). Sonuçlar: [pilot_summary.csv](part2/results/pilot_summary.csv), [iteration_history.csv](part2/results/iteration_history.csv), [jacobian_checks.csv](part2/results/jacobian_checks.csv).

### Ön deneylerde ne öğrendik?

| Problem / başlangıç | Klasik GN (normal gradient) | GN + ölçekli durdurma | GN + ölçekli durdurma + Armijo |
|---|---|---|---|
| DanWood / Start 1 | 5 iterasyon | 5 | 5 |
| Gauss1 / Start 1 | 9 | 6 | 6 |
| Hahn1 / Start 1 | 21, rank deficient | 21, rank deficient | 10, referans RSS'ye ulaştı |
| Hahn1 / Start 2 | 141, not_descent; RSS doğruya yakın | 11 | 11 |

Hahn1'de kötü Jacobian koşullanması ve adım seçimi önemli inceleme alanları. Durdurma kriterinin başarısı ile referans RSS'ye ulaşmak ayrı değerlendirilmeli. Ayrıca Gauss1'in sertifikalı çözümünden başlatılan Armijo deneyi 7 iterasyon ve 36 geri adım denemesi içeriyor; optimuma yakın bölgede sayısal hassasiyetin de incelenmesi gerekiyor. Bu sonuçlar ön deney kayıtlarıdır, nihai sonuçlar değildir.

### Kalan işler (önerilen deney planı)

- [ ] Orijinal NIST .dat dosyalarını indirip 27 ön deneyi yeniden çalıştırmak; veri sayısı ve referans RSS'leri doğrulamak.
- [ ] Sabit adım büyüklüğü karşılaştırması (ör. 0.25, 0.5, 1, 1.5).
- [ ] Durdurma toleransı karşılaştırması (ör. 1e-4, 1e-6, 1e-8, 1e-10).
- [ ] Normal equations ile doğrudan linear least squares çözümünü karşılaştırmak; Jacobian condition number ile ilişkilendirmek.
- [ ] Gerekirse Armijo parametreleri için küçük bir duyarlılık deneyi.
- [ ] Yakınsama, gradient normu, adım büyüklüğü ve model uyumu grafiklerini oluşturmak.
- [ ] Başarılı ve başarısız deneyleri birlikte yorumlamak; iterasyon, RSS, parametre hatası ve durdurma durumunu karşılaştırmak.
- [ ] Part II teslim raporunu yazmak, literatürü ilgili metin içi noktalarda belirtmek.

Bu deney listesi hocanın birebir dayattığı bir liste değil; kapsamı yönetilebilir tutmak için önerimiz. Öncelik başlangıç, adım, tolerans ve sayısal koşullanma.

### Kodları kendi bilgisayarında çalıştırma

1. Python 3 ve NumPy kur.
2. [NIST resmi sayfasından](https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml) DanWood.dat, Gauss1.dat ve Hahn1.dat dosyalarını indir.
3. Dosyaları yerel olarak `part2/data/` klasörüne koy.
4. Repo kök dizininden aşağıdaki komutları çalıştır:

```bash
cd part2
python -m pip install numpy
python run_tests.py --data data --out results_recheck
```

`results_recheck` ayrı çıktı dizini olarak seçildi; mevcut pilot sonuçlarının üzerine yazma. Ön deneylerde Gauss1 ve Hahn1 gözlemleri resmi metin sayfalarından aktarılmıştı. Bu nedenle özgün dosyalarla yeniden üretim henüz yapılması gereken bir doğrulama adımıdır. Ayrıntılar: [Part II README](part2/README.txt). Ham verileri repoya veya teslim ZIP'ine ekleme.

## 4. Part III — Minimum Cost Flow (40 puan)

14 Aralık itibarıyla [ortak model ve HiGHS baseline](part3/README.md) main'de; [PR #1](https://github.com/berkrbd/mathematical-programming-2026/pull/1) uygulama altyapısını içeriyor. Aşağıdaki ilk plan tarihsel kayıt olarak korunmuştur.

Henüz uygulama yapılmadı. Hoca üç instance ve en az iki LP solver ile deney yapılmasını istiyor. Akış değişkenleri sürekli olmalı; algoritma ve solver ayarlarını biz belirleyeceğiz.

### Kalan işler

- [ ] [LEMON benchmark kaynağından](https://lemon.cs.elte.hu/trac/lemon/wiki/MinCostFlowData) gridgen_8_08a, gridgen_sr_08a ve road_flow_01_DC_a verilerini bulmak ve formatı incelemek.
- [ ] Minimum cost flow LP modelini kurmak: toplam maliyet minimizasyonu, düğüm akış dengesi, alt/üst akış sınırları.
- [ ] İki LP solver seçmek ve kurulum/lisans erişimini doğrulamak. Öneri: HiGHS ve Gurobi (akademik lisans mümkünse); nihai seçim yapılmadı.
- [ ] Veri okuyucu ve solver'lar için ortak model yapısı geliştirmek.
- [ ] Önce her instance'ı varsayılan solver ayarlarıyla çözmek; objective ve feasibility kontrollerini yapmak.
- [ ] Desteklenen simplex / interior-point algoritmaları, presolve ve tolerans ayarlarıyla kontrollü deneyler yapmak.
- [ ] Çözüm süresi, optimum maliyet, kısıt ihlalleri, iterasyon ve solver durumlarını karşılaştırmak. Aynı makine/benzer thread ayarları ve tekrarlı ölçümler tercih edilmeli.
- [ ] Grafikler, matematiksel yorumlar, metin içi kaynaklar ve teslim raporunu hazırlamak.

## 5. Önerilen iş bölümü — birlikte kesinleştirilecek

| Sorumlu (öneri) | İlk görev | Sonraki görev |
|---|---|---|
| Resul | Part I iki sayfalık rapor taslağı | Part II kapsamlı deney kodları ve grafikler |
| Eray | Part III veri setlerini ve solver seçeneklerini araştırmak; veri formatı ve LP modelini hazırlamak | Part III solver uygulaması ve deneyleri |
| İkisi birlikte | Part I notlarını okumak; Part II ön deneylerini orijinal NIST dosyalarıyla doğrulamak | Karşılıklı kod/rapor kontrolü ve demo hazırlığı |

Bu paylaşım henüz kesin görev ataması değil. İki kişinin de tüm bölümlere hâkim olması gerekiyor. Eray için ilk somut adım Part III verilerini bulup erişilebilirlik ve dosya biçimini kontrol etmek; ardından hangi iki solver'ın kurulup çalıştırılabileceğini belirlemek. Part III'e başlanırken Part II'nin genişletilmesi paralel yürüyebilir.

## 6. Nihai teslim kontrolü

- [x] Part I maksimum iki sayfa.
- [ ] Part II ve III deney raporları; yapılan çalışmalar, gerekçeler, gözlemler ve ilgili yerlerde kaynaklar.
- [ ] Kodlar anlaşılır isimlendirilmiş ve açıklanmış.
- [ ] İki grup üyesi de tüm modelleri ve sonuçları anlatabiliyor.
- [ ] Raporlar ve kodlar ZIP halinde, ham veri dosyaları hariç.
- [ ] Son teslim tarihi ders duyurusundan teyit edildi (yönergede tarih belirtilmemiş).
- [ ] Kısa sunum / demo hazır.

## 7. Çalışma düzeni

Yeni çalışma için ayrı branch açılması, anlamlı commit mesajları kullanılması ve ortak dosyalar değiştirilmeden önce haberleşilmesi önerilir. Deney sonuçları tekrar üretilebilir biçimde saklanmalı. Bu belge, tamamlanan adımlarla birlikte güncellenecek bir kontrol listesi olarak kullanılabilir.
