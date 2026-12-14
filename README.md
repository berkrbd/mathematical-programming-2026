# IE415 / IE515 — Mathematical Programming (Fall 2026)

Resul & Eray — ortak çalışma deposu. Bu sürüm nihai teslim değildir.

## Ortak çalışma planı

[**Proje durum özeti, kalan görevler ve önerilen iş bölümü**](PROJE_DURUMU.md) — çalışmaya başlamadan önce okuyun.

## Part I — Mathematical modelling

- [İki sayfalık İngilizce teslim raporu (PDF)](part1/Part_I_Report.pdf)

- [Detaylı çalışma notları (PDF)](part1/Math_Prog_Part_I_Detayli_Calisma_Notlari.pdf)
- [Konu önerileri (PDF)](part1/Math_Prog_Part_I_Konu_Onerileri.pdf)

Seçilen makale: Pichler & Farmer (2022), *Simultaneous supply and demand constraints in input–output networks: the case of Covid-19 in Germany, Italy, and Spain*. DOI: https://doi.org/10.1080/09535314.2021.1926934

Konu, matematiksel model analizi, detaylı çalışma notları ve iki sayfalık İngilizce teslim raporu hazır. Sunum öncesi ortak okuma ve isim/öğrenci numarası kontrolü yapılacak.

## Part II — Gauss-Newton

- [Nihai çalışma ve çalıştırma talimatları](part2/README.md)
- [İngilizce rapor metni](part2/REPORT.md)
- [153 deneyin özet sonuçları](part2/results_full/aggregate_summary.csv)
- [Veri ve sonuç doğrulama kaydı](part2/VERIFICATION.md)

- `part2/gauss_newton.py`: genel Gauss-Newton, sabit adım ve Armijo backtracking.
- `part2/problems.py`: NIST modelleri, analitik Jacobian ve veri okuyucu.
- `part2/run_tests.py`: 27 ön deney.
- `part2/results/`: önceki ön deney çıktıları ve türev kontrolleri.
- [Ayrıntılı uygulama notları](part2/README.txt)

### Çalıştırma

Python 3 ve NumPy gerekir. NIST'in özgün DanWood.dat, Gauss1.dat ve Hahn1.dat dosyalarını indirip `part2/data/` altına yerleştirin: https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml

```bash
cd part2
python -m pip install numpy
python run_tests.py --data data --out results
```

Ham veri dosyaları proje yönergesi uyarınca bu depoya eklenmemiştir. Ön deneylerde kullanılan veri aktarımı ve doğrulama ayrıntıları Part II README dosyasındadır. Yeniden üretmek için NIST dosyaları yerel olarak indirilmelidir. Kapsamlı 153 deney, grafikler ve teslim raporu hazır. 492 gözlemin sayısal içeriği yeniden doğrulandı. Tam CSV, PNG ve PDF dosyalarının GitHub aktarımı henüz tamamlanmadı; rapor metni, kodlar ve toplu özet depoda.

## Part III

[Part III model ve ilk sonuçlar](part3/README.md). Ek kodlar Part III pull request'inde inceleniyor.

## Çalışma durumu

- [x] Part I konu ve makale seçimi, matematiksel analiz, çalışma PDF'i
- [x] Part I iki sayfalık teslim raporu
- [x] Part II algoritma, modeller, Jacobian kontrolleri ve 27 ön deney
- [x] Part II kapsamlı deneyler, grafikler ve rapor (yerel dosyalar hazır)
- [ ] Part II PDF, PNG ve tam CSV dosyalarının GitHub aktarımı
- [ ] Part III minimum cost flow ve solver karşılaştırması

Bu depo grup içi çalışma içindir. Rapor ve kodlar daha sonra yönergeye uygun şekilde, ham veriler hariç, teslim edilecektir.
