# ATİ Projesi — Devir ve çalışma notu

**Güncelleme:** 21 Kasım 2026  
**Amaç:** Başka bir yapay zekâ aracının proje bağlamını, dosyaları, yapılan analizleri ve güvenilir sonraki adımları tek dosyadan anlayıp çalışmaya devam etmesi.

## 1. Projenin amacı ve kapsamı

ATİ (Akıllı Tazelik İzleme) kapsamında elektronik burun/gaz sensörleri ve makine öğrenmesiyle dana eti tazelik sınıflandırması araştırılıyor. Ana çalışma hazır bir dana eti elektronik burun veri setiyle başlatılmış; ayrıca muz ve tavuk veri setleri aday/yan çalışma olarak klasörde bulunuyor. Donanım tarafında STM32 ve başlangıçta MQ3, MQ135, MQ137 olmak üzere üç sensörlü bir düzenek düşünülüyor.

Hazır veri setindeki `Label`: 1 = çok iyi, 2 = iyi, 3 = kabul edilebilir, 4 = bozulmuş. `TVC` mikrobiyal yükle ilişkili ölçüm, `Minute` zamandır. Ana sensör sınıflandırmasında ikisi girdi yapılmıyor: TVC etiketi türeten bilgi olduğundan hedef sızıntısı riski taşır; zaman da sınıf aralıklarıyla örtüşerek sensör yerine zamanı ezberletebilir.

## 2. Veri ve bilimsel sınırlamalar

- Ana Excel: `denemeler/ATI_Dana_Eti_Veri_Seti.xlsx`; açıklaması: `denemeler/ATI_Dana_Eti_Veri_Seti_Aciklama.txt`.
- Kaynak çalışmanın 12 dana eti kesimi/sayfası, her birinde 2.220 zaman adımı ve toplam 26.640 kayıt vardır. Bunlar 26.640 bağımsız numune değildir; 12 ölçüm serisinin ardışık gözlemleridir.
- 11 gaz sensörü vardır: MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8, MQ9. Veri açıklamasında başlangıç donanımı için MQ3, MQ135, MQ137 seçilmiştir. 5 sensör deneyinde bunlara MQ4 ve MQ5 eklenmiştir.
- Kaynak makale: [DOI 10.1186/s13104-022-06126-9](https://doi.org/10.1186/s13104-022-06126-9). Veri deposu: [Harvard Dataverse DOI 10.7910/DVN/XNFVTS](https://doi.org/10.7910/DVN/XNFVTS).
- Veri açıklamasına göre makaledeki numuneler 125 g, kontrollü yaklaşık 29 °C koşulunda ölçülmüştür. Excel satırlarında sıcaklık/nem sütunu yoktur; deneyde nem kontrol edilmemiştir.
- Hazır veri sonuçları kendi sensör donanımının performans kanıtı değildir. Sensör modeli, birim/ölçek, devre, ısınma süresi ve ön işleme eşleştikten sonra bağımsız numunelerle doğrulama gerekir.
- Sınıflar dengesizdir. Örneğin 80/20 çalışmasının testindeki sınıf destekleri 600, 720, 480 ve 2.640'dır. Sadece doğrulukla model seçmek yanıltıcıdır; macro-F1 ve her sınıfın recall/karışıklık matrisi birlikte değerlendirilmelidir.

## 3. Klasör ve önemli dosyalar

- `denemeler/`: veri Excel'i, açıklama, eğitim/karşılaştırma betikleri, literatür tarama PDF'i ve eski model çıktıları.
- `hazırverisetleri/`: dana ve muz için küçük/başlangıç betikleri.
- `output/dana_eti_karsilastirma/`: ilk grup bazlı model karşılaştırması; özet CSV, sınıf raporları, ayarlar ve modeller.
- `output/dana_eti_farkli_modeller/`: çoklu algoritma ve 3/11 sensör karşılaştırması; sonuç özeti, doğrulama metrikleri, ayarlar, raporlar, matrisler ve joblib dosyaları.
- `output/dana_eti_80_20/`: 10 seri eğitim / 2 seri test olacak şekilde kaydedilmiş ana ayrım; `seri_ayrimi.csv`, `ACIKLAMA.txt`, log, özet CSV, raporlar, matrisler ve modeller.
- `output/dana_eti_5_sensor_karsilastirma/`: aynı kaydedilmiş ayrımla 3 ve 5 sensör deneyleri; `sonuclar.json`, CSV ve raporlar.
- `output/dana_eti_modelleri/`: eski Random Forest ve SVM modelleri.
- `output/veri_setleri/`: birleşik et CSV'si ve muz/tavuk aday veri setleri.
- `output/pdf/`: ATİ güncelleme/veri seti, literatür taraması ve proje öneri raporlarının DOCX/PDF çıktıları.
- `denemeler/claudedanaeti.py`: daha kapsamlı Leave-One-Cut-Out (LOCO) yaklaşımını açıklayan/uygulayan eski bir betik. Ana 80/20 çalışmasından ayrı değerlendirme protokolüdür.
- `denemeler/dana_eti_egitim.py`, `dana_eti_model_karsilastirma.py`: daha eski, yaklaşık %25 seri testi ve eğitim içinde GroupKFold doğrulaması kullanan deneyler.
- `denemeler/dana_eti_egitim_80_20.py`: `output/dana_eti_80_20/` sonuçlarının üretim betiği.
- `denemeler/dana_eti_5_sensor_karsilastirma.py`: 5 sensör sonuçlarını üretir; 3 sensör sonuçlarını önceki kayıtlı baz değerlerle eşleştirerek kontrol eder.
- `denemeler/dana_eti_taze_riskli.py`: 1–2'yi TAZE, 3–4'ü RİSKLİ birleştiren ikili sınıflandırma/LOCO betiği. Ayrı bir problem tanımıdır.
- `denemeler/merge_enose_datasets.py`: birleştirme betiği; dosyanın mevcut içeriği boş görünüyor.
- `denemeler/Untitled-1.py` ve `output/muz_ham_olgun_kotu/`: muz sınıflandırması denemesi. Betik, D1–D5 günlerini etiketlere eşleyen varsayımlar içeriyor; gerçek etiket varmış gibi sunulmamalı.

Kök klasörde çeşitli ZIP arşivleri, geçici Python bağımlılıkları (`tmp/`) ve çıktı dosyaları vardır. Git deposu olmadığı için sürüm geçmişi/önceki commit üzerinden çalışma izi bulunamadı.

## 4. Tamamlanan dana eti analizleri

### A. Daha eski grup bazlı model araması

`output/dana_eti_farkli_modeller/sonuc_ozeti.csv` içindeki sonuçlar, yaklaşık %25 seri ayrımlı eski bir deneydir. 3 sensörde en iyi kayıtlı test sonucu Lojistik Regresyon için doğruluk 0,577 / macro-F1 0,433; Extra Trees 0,675 / 0,458'dir. 11 sensörde Lojistik Regresyon 0,736 / 0,595; Naive Bayes 0,721 / 0,590; Karar Ağacı 0,682 / 0,581 olarak raporlanmıştır. 3 ve 11 sensör test metrikleri farklı denemelerde/ayrımlarda üretildiğinden bunları 80/20 sonuçlarıyla doğrudan kıyaslamayın. Ayrıntı CSV'sini esas alın.

### B. Kaydedilmiş yaklaşık 80/20 seri ayrımı

`denemeler/dana_eti_egitim_80_20.py`, 12 serinin yaklaşık %20'sine en yakın tam sayı olarak 2 seriyi testte tutar. Eşit uzunluklu seriler nedeniyle gerçek oran %83,33 eğitim (22.200 satır) / %16,67 test (4.440 satır) olur. Rastgele tohum 42 ile kaydedilen test serileri `7.Rib_eye`, `8.Skirt_meat`; eğitim serileri `1,2,3,4,5,6,9,10,11,12` numaralı kesimlerdir. Eksik/geçersiz satır çıkarılmamıştır. Seri ayrımı `output/dana_eti_80_20/seri_ayrimi.csv` dosyasındadır.

`output/dana_eti_80_20/sonuc_ozeti.csv`:

| Model | Sensör | Test doğruluk | Test macro-F1 |
|---|---:|---:|---:|
| 3_sensor_extra_trees | 3 | 0,6723 | 0,4553 |
| 3_sensor_lojistik_regresyon | 3 | 0,4986 | 0,4300 |
| 11_sensor_extra_trees | 11 | 0,6775 | 0,4447 |
| 11_sensor_lojistik_regresyon | 11 | 0,7200 | 0,5201 |

Bu testte dört sınıfın raporu `output/dana_eti_80_20/*_rapor.txt` altındadır. Özellikle 4 modeller de “Kabul edilebilir” sınıfında (480 örnek) recall/F1 = 0 raporlamıştır. Bu nedenle %72 doğruluk tek başına yeterli başarı değildir. 11 sensörlü model, 3 sensörlü donanımda uygulanamaz.

### C. 5 sensör deneyi

`denemeler/dana_eti_5_sensor_karsilastirma.py` aynı seri ayrımını kullanır; 3 sensör baz sonuçlarını doğrular ve MQ4+MQ5 ilavesini inceler. 5 sensör Lojistik Regresyon sonucu doğruluk 0,7164 / macro-F1 0,5863; 5 sensör Extra Trees 0,6698 / 0,4512'dir. Bu, aynı test kesimlerinde yapılmış keşifsel karşılaştırmadır; yeni bağımsız test değildir. 5 sensör Lojistik Regresyon macro-F1'i iyi görünse de 4 sınıf raporu incelenmeden sınıf bazında yorum yapılmamalıdır. Sonuçlar `output/dana_eti_5_sensor_karsilastirma/sonuc_ozeti.csv`, `sonuclar.json` ve model raporlarındadır.

## 5. Kritik metodoloji uyarıları

1. Zaman adımları ardışık ve benzer olabilir. Satırları rastgele train/test bölmek ciddi veri sızıntısına ve yapay yüksek skora yol açar. Gruplama birimi et kesimi/ölçüm serisi olmalıdır.
2. `dana_eti_egitim_80_20.py` içindeki 2 test serisi tek bir tohumla seçilmiş, yalnızca 2/12 kesimle temsil edilmiştir. Sonuç belirsizliği yüksektir. Aynı `7.Rib_eye` ve `8.Skirt_meat` serileri sonraki 5-sensör/model kıyaslarında yeniden kullanıldığından bu artık dokunulmamış nihai test seti değildir.
3. Model/özellik seçimi için daha sağlam bir sonraki çalışma: dış döngüde her seferinde bir kesimi test dışında tutan LOCO veya seri bazlı nested/group cross-validation; tüm ön işleme ve ayar seçimi yalnız eğitim kesimlerinde. Sonuçları kesim bazında ve ortalama/dağılım olarak raporla.
4. Makalenin Label tanımını kaynak makaleyle yeniden teyit et; veri dosyası ve makale açıklamaları esas alınmalı. Sınıf adları/et eşikleri doğrulanmadan iddia edilmemeli.
5. `joblib` model dosyaları Python/scikit-learn sürümüne duyarlıdır. Başka araca/veri yoluna aktarırken kaynak betik, bağımlılıklar ve sütun sırası da gerekir; model dosyasını tek başına taşımak yeterli değildir.

## 6. Devam için önerilen işler

1. Önce `output/dana_eti_80_20/ACIKLAMA.txt`, `output/dana_eti_5_sensor_karsilastirma/sonuclar.json` ve ilgili sınıf raporlarını oku; bu nottaki sonuçları kaynak çıktılarla eşleştir.
2. 3 ve 5 sensör düzenekleri için aynı LOCO/nested group-CV protokolünü kur; her bir kesimin sınıf dağılımını kontrol et. Test bilgisini özellik veya ayar seçimine katma.
3. Özellikle “kabul edilebilir” sınıfının neden hiç yakalanmadığını sınıf destekleri, karışıklık matrisi ve sensör dağılımlarıyla incele. Gerekirse sınıf birleştirme (ör. TAZE/RİSKLİ) ancak kullanım gereksinimiyle gerekçelendirilmeli.
4. Donanım ölçüm protokolünü sabitle: numune ağırlığı/konumu, kapalı kap hacmi, sıcaklık, sensör ısınma süresi, örnekleme hızı, ortam/baş boşluğu, kalibrasyon, temizlik ve tekrar sayısı. Modelin beklediği sensör sütun sırasını koru.
5. Bağımsız kendi ölçüm verisini topla ve veri setinde her fiziksel numuneyi/ölçüm oturumunu ayrı grup olarak işaretle. Eğitim/test ayrımı fiziksel numune veya gün/parti düzeyinde olsun.
6. Sonuçları rapora aktarırken veri kaynağını, kesim bazlı bölmeyi, sensör grubunu, tüm sınıf metriklerini, tekrar sayısını ve donanım doğrulamasının yapılıp yapılmadığını açıkça yaz.

## 7. Başka yapay zekâ aracına verilecek başlangıç talimatı

Bu çalışma klasöründe ATİ dana eti tazelik sınıflandırma projesini sürdür. İlk olarak `ATI_PROJE_DEVIR_NOTU.md` dosyasını ve burada işaret edilen kaynak betik/çıktıları oku. Mevcut sonuçları bağımsız doğrulanmış başarı gibi sunma: 26.640 satır, 12 ardışık et kesimi serisidir; 80/20 deneyinde test iki kesimden oluşur ve aynı test serileri sonraki denemelerde tekrar kullanılmıştır. TVC ve Minute sütunlarını sensör modeline özellik olarak ekleme. Her yeni değerlendirmede fiziksel seri/numune bazlı ayrım kullan, test verisine göre ayar seçme, sınıf bazında F1/recall ve karışıklık matrisi raporla. Kullanıcının STM32 ve gerçek sensör düzeneği için bağımsız ölçüm doğrulamasını ayrıca ele al. Değişiklik yaparken var olan sonuç dosyalarını sessizce üzerine yazma; yeni deney için ayrı ve açıklamalı çıktı klasörü oluştur.

---

Bu not, çalışma klasöründe görülen dosya ve çıktılardan derlenmiştir; kaynak kodların/raporların yerini almaz. Sayısal sonuçlarda ilgili `sonuc_ozeti.csv`, rapor ve günlük dosyalarını birincil kayıt kabul et.
