from pathlib import Path
base=Path(__file__).resolve().parents[1]/'literatur/build_report.py'
prefix=base.read_text(encoding='utf-8').split("d.add_paragraph('Gıda tazeliğinin")[0]
exec(compile(prefix,str(base),'exec'))
from docx.opc.constants import RELATIONSHIP_TYPE as RT
d.core_properties.title='ATİ projesindeki güncellemeler ve veri seti planı'
def link(label,url):
 a=d.add_paragraph();a.paragraph_format.space_after=Pt(6)
 r=a.add_run(label+' ');r.font.size=Pt(10)
 hyp=OxmlElement('w:hyperlink');hyp.set(qn('r:id'),a.part.relate_to(url,RT.HYPERLINK,is_external=True))
 run=OxmlElement('w:r');pr=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'20');pr.append(sz)
 run.append(pr);t=OxmlElement('w:t');t.text=url;run.append(t);hyp.append(run);a._p.append(hyp)

d.add_paragraph('ATİ projesindeki güncellemeler ve veri seti planı',style='Title')
p('Hazırlayan: Kemal BARAN | 02230204007\nElektrik ve Elektronik Mühendisliği\nDanışman: Dr. Öğr. Üyesi Yağmur ÖLMEZ\n29 Ekim 2026',size=10)
h('Projede neleri değiştirdim')
p('Bu raporda, proje önerisi ve literatür taramasından sonra verdiğim son kararları bir araya getirdim. İlk planda tavuk ve muz üzerinde çalışmayı düşünüyordum. Güncel planda tavuk yerine dana eti kullanacağım. Muz ise projede kalacak. Dana etinde tazelik durumunu, muzda olgunluk durumunu inceleyeceğim. Henüz deney sonucu elde etmedim; burada anlattıklarım uygulama ve veri hazırlama planımdır.')
p('Tavukla yapılmış araştırmaları literatürden çıkarmadım. Bu çalışmalar veri toplama ve test düzenini anlamama yardımcı oluyor. Ancak tavuk verisini dana eti verisi olarak kullanmayacağım. Dana eti için kendi gıdama uygun açık verileri inceleyip daha sonra kendi cihazımla kayıt almayı planlıyorum.')
table(['Konu','Güncel karar'],[
('İncelenecek gıdalar','Dana eti ve muz'),
('Tahmin edilecek durum','Dana etinde tazelik; muzda olgunluk'),
('Veri ve model düzeni','Her gıda için ayrı veri seti ve ayrı model'),
('Gaz ve ortam ölçümü','MQ3, MQ135, MQ137 ve BME280'),
('Veri okuma','STM32 NUCLEO-F302R8'),
('Modelin çalışacağı yer','Bilgisayar; Python ile RF ve SVM karşılaştırması'),
('Görüntü işleme alternatifi','ESP32-CAM ile görüntü alıp bilgisayarda işleme')
],[5.2,12.6])
h('Sistem nasıl çalışacak',2)
p('STM32 sensörleri okuyacak ve verileri UART ile USB-TTL bağlantısı üzerinden bilgisayara aktaracak. Python tarafında veriyi hazırlayıp sınıflandıracağım. Kullanıcı dana eti veya muz seçtiğinde ilgili model çalışacak. Veri setini ya da modeli STM32 içine gömmeyi bu aşamada planlamıyorum. BME280 ile ortamı kaydedeceğim; bu sensör ortam sıcaklığını veya nemini sabit tutmuyor.')

page();h('Dana eti için inceleyeceğim veri setleri')
h('Farklı dana eti kesimlerinden oluşan sensör verisi',2)
p('Wijaya ve arkadaşlarının yayımladığı veri ailesi, dana eti tarafında ilk inceleyeceğim kaynak olacak. Harvard Dataverse bağlantısı, araştırmanın veri makalesinde açık veri deposu olarak verilmiş. Depoda sensör ölçümlerini içeren Excel dosyası, deney bileşenleri ve düzenekle ilgili dosyalar bulunuyor. Bu kaynak, farklı et kesimlerini ve deney ayrıntılarını birlikte incelemek açısından yararlı.')
link('Veri deposu:', 'https://doi.org/10.7910/DVN/XNFVTS')
link('Veriyi açıklayan makale:', 'https://doi.org/10.1186/s13104-022-06126-9')
p('Aynı başlıktaki on iki kesimli veri ailesiyle ilgili Mendeley kaydında da Excel dosyası ve hazır veri bölümleri bulunuyor. Depo açıklamasında on bir MOS sensörü, zaman bilgisi, TVC ve kalite etiketi yer alıyor. Bu iki depoyu bağımsız iki deney gibi saymayacağım; dosyaların aynı veya örtüşen kayıtları içerip içermediğini kontrol edeceğim.')
link('İlgili Mendeley veri kaydı:', 'https://data.mendeley.com/datasets/zm5yvskf5c/1')
h('Kontrol edilmeyen ortamda toplanan dana eti verisi',2)
p('Wijaya, Sarno ve Zulaika’nın diğer veri seti, değişen ortam koşullarında alınmış dana eti ölçümlerini içeriyor. Üçüncü sürümde farklı et kesimlerine ait beş zaman serisi CSV biçiminde paylaşılmış. Kayıtlarda zaman, kalite sınıfı, TVC, sensör dirençleri, sıcaklık ve nem bilgileri bulunuyor. Bunu, ortam değişiminin ölçüme etkisini incelemek için ayrı bir kaynak olarak değerlendirebilirim.')
link('Veri seti ve dosyalar:', 'https://data.mendeley.com/datasets/mwmhh766fc/3')
h('Bu verileri nasıl kullanacağım',2)
p('Önce dosyalardaki sensör kanallarına ve birimlere bakacağım. Kendi cihazımdaki kanallarla eşleşmeyen veriyi doğrudan kullanmayacağım. Hazır verideki direnç değerleriyle STM32’den okuyacağım ham ADC değerleri aynı şey değil. Gerekli dönüşüm ve kalibrasyon yapılmadan bunları tek tabloda birleştirmek doğru olmaz.')
p('Kaliteyi belirlemek için kullanılan TVC, toplam canlı mikroorganizma sayısını ifade ediyor. Yalnız gaz sensörleriyle tahmin yapacak modelime bu değeri girdi olarak eklemeyeceğim. Hazır kaynaktaki dört kalite sınıfını kendi deneyimdeki etiketlere otomatik çevirmeyeceğim; sınıfların anlamını danışmanımla belirleyeceğim. Eğitim ve testte farklı numune veya kesimleri kullanmaya dikkat edeceğim.')
p('Bağlantılar veri deposu ve yayın açıklamaları üzerinden kontrol edildi. Bu rapor hazırlanırken veri dosyaları indirilip satır bazında incelenmedi; kesin veri seçimini dosya kontrolünden sonra yapacağım.',size=10)

page();h('Muz için veri setleri ve görüntü işleme planı')
h('BananaID görüntü veri seti',2)
p('Muz için erişebildiğim seçeneklerden biri BananaID. Bu veri seti muz çeşitlerini ve olgunluk evrelerini gösteren JPG görüntülerden oluşuyor. Depo açıklamasında ham, yarı olgun, olgun ve aşırı olgun olmak üzere dört evre bulunuyor. Orijinal görüntüler ile çoğaltılmış görüntüler ayrı verilmiş. Benim için önemli olan kısmı, muz türünden çok olgunluk durumunu inceleyen görüntüler olacak.')
link('BananaID veri seti:', 'https://data.mendeley.com/datasets/h6n5srjjyw/1')
p('Bu görüntüleri, renk ve leke özelliklerini çıkarma denemelerinde kullanabilirim. Ancak farklı kamera, muz çeşidi ve ışık koşullarıyla toplanmış bir veri seti olduğu için kendi ESP32-CAM görüntülerimde aynı başarıyı beklememeliyim. Orijinal bir görüntüyle onun çoğaltılmış kopyalarını eğitim ve test arasında ayırmamaya dikkat edeceğim.')
h('Banana Ripeness Image görüntü veri seti',2)
p('Diğer seçenek, Arya Pangestu tarafından Telkom University Dataverse üzerinde yayımlanan Banana Ripeness Image veri seti. ZIP dosyası indirilebilir olarak sunuluyor. Açıklamada ham, yarı olgun, olgun ve aşırı olgun muz görüntüleri yer alıyor. Bazı evrelerde farklı muz çeşitleri kullanıldığı belirtilmiş. Bu nedenle modelin olgunluk yerine muz çeşidini öğrenip öğrenmediğini de kontrol etmek gerekir.')
link('Veri setinin kalıcı bağlantısı:', 'https://doi.org/10.34820/FK2/GJBZ0X')
link('ZIP dosyasının sayfası:', 'https://doi.org/10.34820/FK2/GJBZ0X/7GJYWP')
h('Muzun gaz sensörü verisini nasıl hazırlayacağım',2)
p('Bu iki kaynak fotoğraf içeriyor; MQ sensör ölçümleri içermiyor. Bu yüzden görüntü veri setlerini gaz sensörü modelini eğitmek için kullanamam. Kendi MQ3, MQ135 ve MQ137 düzenimle doğrudan uyumlu, indirilebilir bir muz gaz veri setini bu taramada doğrulayamadım. Muzun sensör modelini kendi ölçümlerimle hazırlamayı planlıyorum.')
p('Farklı muz numunelerini olgunlaşma boyunca takip edeceğim. Her kayıtta numune kimliği, ölçüm zamanı, gaz sensörleri, sıcaklık ve nem bulunacak. Aynı anda görüntü alırsam fotoğrafı da aynı kimlikle kaydedeceğim. Böylece gaz ve görüntü verisini gerçekten aynı numune üzerinden karşılaştırabilirim. Ayrı kaynaklardan gelen dana veya muz fotoğraflarını, ilgisiz sensör satırlarıyla eşleştirmeyeceğim.')
h('ESP32 CAM alternatifinin görevi',2)
p('Kamera modülü görüntü alıp bilgisayara aktaracak. Python ve OpenCV ile muzda sararma ve leke oranını inceleyeceğim. Dana eti görüntülerini de kendi numunelerimden toplayabilirim. Görüntüleri yalnız başına ve gaz ölçümleriyle birlikte değerlendirerek ek katkı sağlayıp sağlamadığını test edeceğim.')

page();h('Uygulamada izleyeceğim sıra')
p('Önce açık dana eti dosyalarını indirip sensör kanallarını, etiketleri ve ölçüm koşullarını kontrol edeceğim. Ardından kendi düzeneğimle ön ölçümler alacağım. Numune miktarı, kap hacmi, bekleme ve temizleme sürelerini bu denemelerden sonra sabitleyeceğim. Dana eti ve muzun saklama koşullarını da ölçüm anındaki ortam bilgilerinden ayrı kaydedeceğim.')
p('Daha sonra farklı numunelerle veri toplayıp dana eti ve muz için ayrı modeller hazırlayacağım. İlk karşılaştırmam RF ve SVM olacak. Aynı numuneden gelen kayıtları tek grupta tutarak eğitim ve testi ayıracağım. Veriyi ölçekleme ve özellik seçimini yalnız eğitim verisinde yapacağım. Sonuçlarda doğrulukla birlikte hangi sınıfların karıştırıldığını da göstereceğim.')
p('Son aşamada kullanıcı seçim ekranını ve canlı veri akışını birleştireceğim. Görüntü kısmı tamamlanırsa sensör, kamera ve birleşik yaklaşımı aynı test numunelerinde karşılaştıracağım. Dana etinin etiketlerini hangi referansa göre verdiğimi raporda açıklayacağım. Sonucu tek başına kesin bir tüketim güvenliği kararı olarak sunmayacağım.')
h('Kaynaklar ve bağlantıların durumu')
p('Bağlantılar 29 Ekim 2026 tarihinde kontrol edildi. Veri seti sayfaları önceki bölümlerde tıklanabilir olarak verildi. Aşağıda bu kaynakların kısa künyeleri yer alıyor. Kaynakların paylaşım koşullarına uyup kullandığım sürümü raporlayacağım.',size=10)
p('Wijaya, D. R., Sarno, R., Zulaika, E. ve Afianti, F. (2022). Electronic nose homogeneous data sets for beef quality classification and microbial population prediction. BMC Research Notes, 15, 237. Makale ve bağlantılı Harvard Dataverse deposu.',size=10)
p('Wijaya, D., Sarno, R. ve Zulaika, E. (2020). Data for: Noise-resistant long short-term memory for electronic nose signal processing in beef quality monitoring. Mendeley Data, V1. Lisans: CC BY-NC 3.0.',size=10)
p('Wijaya, D. R., Sarno, R. ve Zulaika, E. (2018). Electronic nose dataset for beef quality monitoring under an uncontrolled environment. Mendeley Data, V3. Lisans: CC BY 4.0.',size=10)
p('Mutrofin, S., Fatichah, C., Yuniarti, A. ve Setiawan, E. (2025). BananaID: An image dataset of banana varieties and ripeness stages in Indonesia designed for classification. Mendeley Data, V1. Lisans: CC BY 4.0.',size=10)
p('Pangestu, A. (2023). Banana Ripeness Image. Telkom University Dataverse, V1. Veri sayfasında CC0 paylaşım notu bulunuyor.',size=10)
h('Yapay Zekâ Kullanım Beyanı',2)
p('Bu raporda yapay zekâ aracı, metin düzenleme, fikir üretme ve kaynak araştırması amacıyla destekleyici olarak kullanılmıştır. Tüm teknik kararlar, hesaplamalar ve nihai değerlendirmeler benim tarafımdan yapılmıştır.',size=10)
d.save(OUT/'ATI_Guncelleme_ve_Veri_Seti_Raporu.docx')
print(OUT/'ATI_Guncelleme_ve_Veri_Seti_Raporu.docx')
