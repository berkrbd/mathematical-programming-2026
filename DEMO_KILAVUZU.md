# IE415 / IE515 — kısa demo hazırlığı

İki grup üyesi de üç bölümü açıklayabilmeli. Bu dosya ders teslimi değil, prova planıdır. Süreyi hocanın duyurusuna göre ayarlayın.

## Akış

1. **Part I:** Makalenin problemi, Leontief ilişkisi, iki LP'nin amaç ve kısıtları; neden toplam üretim ve nihai tüketim farklı sonuçlar verebilir? Dışsal arz/talep şoklarının ve varsayımların rolü.
2. **Part II:** Residual vektörü, Jacobian, Gauss–Newton adımı ve Armijo backtracking türetimi; üç NIST problemi ve 153 deney. Referans doğruluğu ile algoritmik durma başarısını ayırın (144 ve 134). Armijo + scaled stopping 9/9.
3. **Part III:** Ortak LP ve düğüm dengesi; HiGHS ve CLP, simplex ve IPM/barrier. 3 instance, 18+180+216 deney, 3 tekrar. Runtime, objective, feasibility, iterations ve status karşılaştırması; 414 koşuluk bağımsız Colab tekrarı.

## Teknik prova

- Part II: NIST .dat girdileri yerel `part2/data/` altında; `python run_experiments.py --data data --out results_demo` (önce `--help` ile seçenekleri doğrulayın). Arşivlenmiş sonuçları silmeyin.
- Part III: `part3/experiments/` içinde `python analyze.py --no-plots` ile orijinal CSV arşivinin bütünlüğünü gösterin. `python reproduce.py --suite baseline --dry-run` ile planı açıklayın; gerçek çözüm için üç yerel girdi ve solver kurulumu gerekir.
- Colab defteri: [replay_colab.ipynb](part3/experiments/replay_colab.ipynb); [karşılaştırma](part3/experiments/REPLAY_VERIFICATION.md). İki ortamda 405/414 optimal ve dokuz status 4 tekrarlandı. Objective farkı en çok 1.49e-8; süre farklarını donanım/ortamdan bağımsız kesin sıralama gibi sunmayın.

## Sorulabilecek sorular

- Gauss–Newton Hessian'da hangi terimleri ihmal ediyor? Residual'lar küçükken neden makul?
- Normal equations neden kötü koşullanabilir? Durdurma ölçütü ile referans doğruluk neden aynı şey değil?
- Modelde neden continuous variables kullanıldı? Düğüm–yay incidence matrisi nasıl oluşur?
- Simplex ve IPM iterasyonları neden doğrudan karşılaştırılamaz? Presolve/tolerans, scaling ve pricing neyi etkiler?
- Crossover-off status 4 neden infeasibility sertifikası değildir?
- CLP dual simplex referans ayarlarda üç instance'ta da hızlı çıktı; bunu neden tüm LP'lere genelleyemeyiz?

## Son kontrol

PDF'leri açın, grup isim/numaralarını kontrol edin, kendi ifadelerinizle yorumları savunun, teslim tarihini teyit edin; ham benchmark verilerini ZIP'e eklemeyin.
