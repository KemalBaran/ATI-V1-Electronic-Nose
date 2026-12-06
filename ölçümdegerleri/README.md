# 5 Aralık 2026 ortam ölçümleri

ATİ V1 prototipine ait üç oturumda MQ sensörlerinin ADC değerleri ile BME280 sıcaklık ve bağıl nem değerleri kaydedildi. Ortam bilgisi özgün dosya adlarından alınmıştır. CSV'ler gıda numunesi veya tazelik etiketi içermiyor.

| CSV dosyası | Ortam | İlk ve son kayıt saati | Satır |
| --- | --- | --- | ---: |
| [`mq_20261205_disarıölcumler_152641_466772.csv`](mq_20261205_disar%C4%B1%C3%B6lcumler_152641_466772.csv) | Dış ortam | 15:27:32–17:47:35 | 128 |
| [`içerisesnsormq_20261205_175540_431074.csv`](i%C3%A7erisesnsormq_20261205_175540_431074.csv) | İç ortam | 17:56:31–18:57:19 | 62 |
| [`içersensor2mq_20261205_190056_988615.csv`](i%C3%A7ersensor2mq_20261205_190056_988615.csv) | İç ortam | 19:01:48–23:06:46 | 247 |

## Sütunlar

| Sütun | Açıklama |
| --- | --- |
| `tarih_saat` | Ortalama kaydedildiğinde bilgisayarın gösterdiği yerel tarih ve saat. CSV'de saat dilimi alanı yoktur. |
| `ornek_sayisi` | Satırdaki ortalamaya giren sensör okuması sayısı. Bu kayıtlarda her satır için 6. |
| `MQ3`, `MQ4`, `MQ5`, `MQ135`, `MQ137` | İlgili MQ sensörünün ortalama ADC sayımı. Gaz konsantrasyonu için bir kalibrasyon veya ppm dönüşümü kaydedilmemiştir. |
| `Sıcaklık (°C)` | BME280 ortalama sıcaklığı, santigrat derece. |
| `Nem (%)` | BME280 ortalama bağıl nemi, yüzde. |

Dosyalar özgün adları ve içerikleriyle paylaşılmıştır. CSV'de alan ayırıcı noktalı virgül, ondalık ayırıcı virgüldür. Dosyaları Excel'e aktarırken UTF-8 ve noktalı virgül seçilebilir. Süreye bağlı analizlerde ölçüm aralıklarını `tarih_saat` sütunundan hesapla.
