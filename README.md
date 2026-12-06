# ATİ V1 — Elektronik Burun

ATİ (Akıllı Tazelik İzleme), gaz sensörlerinden alınan ölçümlerle gıda tazeliğini sınıflandırmayı araştıran bir projedir. STM32 prototipi sensör ölçümlerini seri porta aktarır. Python betikleri, kayıtlı dana eti veri setiyle sınıflandırma modellerini değerlendirir.

## Proje yapısı

| Klasör | İçerik |
| --- | --- |
| [`F302R8_AtiV1/`](F302R8_AtiV1/) | STM32F302R8 için ana yazılım. MQ3, MQ4, MQ5, MQ135, MQ137 ve BME280 ölçümlerini okur. |
| [`ATI_Fan_Test/`](ATI_Fan_Test/) | NUCLEO-F302R8 için bağımsız 25 kHz PWM fan testi. |
| [`ATI_KiCad/`](ATI_KiCad/) | KiCad şeması, sembol kütüphanesi ve bağlantı notları. |
| [`ölçümdegerleri/`](%C3%B6l%C3%A7%C3%BCmdegerleri/) | 5 Aralık 2026 tarihinde kaydedilen üç iç ve dış ortam ölçüm oturumu. |
| [`denemeler/`](denemeler/) | Dana eti veri seti ve Python eğitim ve karşılaştırma betikleri. |
| [`hazırverisetleri/`](haz%C4%B1rverisetleri/) | Dana eti ve muz sınıflandırma denemeleri. |
| [`output/`](output/) | Daha önce kaydedilen model karşılaştırmaları, şema çıktıları ve aday veri setleri. |
| [`ati_v1/`](ati_v1/), [`BME280_F302R8/`](BME280_F302R8/), [`BME280_MQ_F302R8/`](BME280_MQ_F302R8/), [`I2C/`](I2C/) | Önceki STM32 çalışmaları ve çevre birimi denemeleri. |

## STM32 yazılımı

STM32CubeIDE içinden `F302R8_AtiV1` klasörünü mevcut proje olarak içe aktar ve derle. Donanım bağlantılarını [KiCad şemasında](ATI_KiCad/ATI_Elektrik.kicad_sch) inceleyebilirsin. Prototip, ölçümleri USART2 üzerinden 115200 baud hızında gönderir.

## Ölçüm kaydı

STM32 ölçümlerini bilgisayara kaydetmek için proje kökünde aşağıdaki komutları çalıştır. Bağlı cihazın seri portu farklıysa `COM12` değerini değiştir.

```powershell
python -m pip install pyserial
python mq_uart_kayit.py --port COM12
```

Yazılım her 10 saniyede bir sensörleri okur. Kayıt betiği altı geçerli okumanın ortalamasını yaklaşık dakikada bir `kayitlar/` klasöründeki CSV dosyasına yazar. Kaydı durdurmak için `Ctrl+C` kullan. Paylaşılan kayıtların dosya listesi, birimleri ve veri biçimi [ölçüm kılavuzunda](%C3%B6l%C3%A7%C3%BCmdegerleri/README.md) yer alır.

## Dana eti model deneyi

Proje kökünde şu komutları çalıştırabilirsin. Eğitim betiği, `denemeler/ATI_Dana_Eti_Veri_Seti.xlsx` dosyasını okur ve sonuçları `denemeler/output/dana_eti_80_20/` altına yazar.

```powershell
python -m pip install pandas openpyxl scikit-learn joblib
python denemeler/dana_eti_egitim_80_20.py
python denemeler/dana_eti_5_sensor_karsilastirma.py
```

İkinci betik, ilk betiğin oluşturduğu seri ayrımını kullanarak üç ve beş sensörlü modelleri karşılaştırır. Bu değerlendirme kayıtlı veri setine aittir. Prototipin gerçek ölçümlerindeki performansı ayrıca ölçülmelidir.
