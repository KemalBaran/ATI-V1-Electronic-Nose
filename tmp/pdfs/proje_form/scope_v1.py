from pathlib import Path
p=Path(__file__).with_name('build_form.py')
s=p.read_text(encoding='utf-8')
changes={
"doc.core_properties.title='ATİ Proje Öneri Formu'":"doc.core_properties.title='ATİ V1 Proje Öneri Formu'",
"doc.add_paragraph('Proje Öneri Formu',style='Title')":"doc.add_paragraph('ATİ V1 Proje Öneri Formu',style='Title')",
'Proje adı: ATİ - Akıllı Tazelik İndeksi: Elektronik Burun ve Görüntü İşleme Tabanlı Gıda Tazelik Analizi':'Proje adı: ATİ V1 - Akıllı Tazelik İndeksi: Elektronik Burun Tabanlı Dana Eti Tazeliği ve Muz Olgunluğu Analizi',
' Görüntü işleme tarafında ise renk, leke ve yüzey değişimlerini inceleyip gaz ölçümlerine katkısını araştıracağım.':' ATİ V1’de gaz sensörleri ve ortam ölçümleriyle çalışacağım.',
' Görüntü toplamak için ilk önerideki OV7670 seçeneğinin yanında ESP32-CAM’i alternatif olarak değerlendireceğim.':'',
'gıda tazeliği, OpenCV, Random Forest':'gıda tazeliği, Random Forest',
'Bu örnekler, muzda renk ve leke değişimini gaz verisiyle birlikte değerlendirme fikrime destek oluyor.':'Bu örneklerden muzun olgunluk evrelerini tanımlama konusunda yararlanıyorum. Kendi ilk sürümümde gaz sensörü verileriyle ilerleyeceğim.',
'Muz olgunluğu ve ESP32-CAM alternatifinin bilimsel dayanağı.':'Muz olgunluk evreleri ve gaz sensörü yaklaşımına örnek.',
"('4','Görüntü ve sensör bilgilerinin katkısını değerlendirmek.','Eşleşmiş numunelerde sensör, görüntü ve birleşik yaklaşım sonuçlarının aynı test planıyla karşılaştırılması.'),":"('4','Ölçüm düzeninin tekrarlanabilirliğini değerlendirmek.','Farklı numunelerde aynı ölçüm protokolünün uygulanması; sıcaklık ve nemin her kayıtta bulunması.'),",
' Görüntü kullanırsam ışığı, açıyı ve mesafeyi sabit tutacağım. Fotoğrafları ve gaz kayıtlarını aynı numune kimliği ve ölçüm zamanıyla eşleştireceğim.':' Gaz sensörü ve ortam kayıtlarını numune kimliği ve ölçüm zamanıyla saklayacağım.',
' Görüntülerde renk, leke ve doku özelliklerini inceleyeceğim.':'',
'scikit-learn, OpenCV, pySerial':'scikit-learn, pySerial',
' Görüntü işleme kısmını tamamlayabilirsem yalnız sensör ve sensörle görüntünün birlikte kullanıldığı sonuçları da karşılaştıracağım.':'',
'Dana eti ve muzdan sensör ve görüntü verilerinin toplanması.':'Dana eti ve muzdan gaz sensörü ve ortam verilerinin toplanması.',
'RF/SVM eğitimi, görüntü analizi ve kullanıcı seçimiyle bütünleştirme.':'RF/SVM eğitimi ve kullanıcı seçimiyle bütünleştirme.',
'Gıda türüne özel modeller; sensör/görüntü/birleşik yaklaşım karşılaştırması.':'Gıda türüne özel modeller ve RF/SVM sonuçlarının karşılaştırılması.',
"('OV7670 entegrasyonu veya görüntü aktarımında güçlük','Görüntü kolunun ve birleşik analizin gecikmesi.','OV2640 kameralı ESP32-CAM ile görüntü alıp bilgisayara aktarmak; Python/OpenCV analizini sürdürmek.'),":"('Seri bağlantıda veri kaybı','Eksik veya hatalı ölçüm kayıtları.','Bağlantıyı kontrol etmek; zaman damgası ve eksik kayıt denetimi kullanmak.'),",
'Ölçüm protokolü ve özellikleri gözden geçirmek; ESP32-CAM görüntü özelliklerini tamamlayıcı olarak değerlendirmek.':'Ölçüm protokolünü, sensör tepkilerini ve özellikleri gözden geçirmek; gerekirse yeni numunelerle veri toplamak.',
"('Aydınlatma, açı veya yüzey görünümü farkları','Görüntü modelinin ortamı öğrenmesi.','Sabit ışık, arka plan ve kamera mesafesi; görüntüleri numune bazında ayırmak; görsel sonucun sınırını raporlamak.')":"('Hazır veri ile cihaz ölçümlerinin uyuşmaması','Modelin kendi cihazımda düşük başarı vermesi.','Sensör, birim ve koşulları kontrol etmek; kendi cihazımla toplanan verilerle modeli değerlendirmek.')",
"h('Alternatif fikir ESP32-CAM ile görüntü işleme',2)":"h('ATİ V2 Alternatif plan olarak görüntü işleme',2)",
'Alternatif olarak OV2640 kameralı ESP32-CAM ile dana eti ve muz görüntülerini almayı planlıyorum.':'ATİ V1 tamamlandıktan sonra, alternatif bir geliştirme aşaması olarak ATİ V2’yi değerlendirmeyi planlıyorum. Görüntü işleme bu ikinci sürümün konusu olacak. V2’de OV2640 kameralı ESP32-CAM ile dana eti ve muz görüntülerini alabilirim.',
'Fotoğrafları Wi-Fi üzerinden bilgisayara aktarıp Python ve OpenCV ile işleyeceğim.':'Fotoğrafları Wi-Fi üzerinden bilgisayara aktarıp Python ve OpenCV ile işleyebilirim.',
'ESP32-CAM seçeneği, STM32 ile kurduğum gaz ölçüm düzenine görüntü eklememi kolaylaştırabilir.':'ATİ V2, V1’de kurduğum STM32 tabanlı gaz ölçüm düzenine kamera eklenmesiyle geliştirilebilir. V1’in tamamlanması için kamera veya görüntü modeli gerekmiyor.'
}
for a,b in changes.items():
 assert a in s,a
 s=s.replace(a,b)
s='\n'.join(line for line in s.splitlines() if not line.startswith("('OV7670 / alternatif ESP32-CAM'"))+'\n'
p.write_text(s,encoding='utf-8')
