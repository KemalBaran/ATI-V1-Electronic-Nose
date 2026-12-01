from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'output'/'pdf'; OUT.mkdir(parents=True,exist_ok=True)
d=Document(); sec=d.sections[0]
sec.page_width=Cm(21.59); sec.page_height=Cm(27.94)
sec.top_margin=sec.bottom_margin=Cm(1.65)
sec.left_margin=sec.right_margin=Cm(1.85)
for name in ['Normal','Title','Heading 1','Heading 2']:
 st=d.styles[name]; st.font.name='Times New Roman'; st.font.color.rgb=RGBColor(0,0,0)
 st.font.size=Pt(11); st.paragraph_format.space_after=Pt(7); st.paragraph_format.line_spacing=1.08
 for el in list(st.element.xpath('.//w:pBdr')): el.getparent().remove(el)
d.styles['Title'].font.size=Pt(21)
d.styles['Heading 1'].font.size=Pt(15)
d.styles['Heading 2'].font.size=Pt(12)
for name in ['Heading 1','Heading 2']:
 d.styles[name].font.bold=True; d.styles[name].paragraph_format.space_before=Pt(10)
foot=sec.footer.paragraphs[0]; foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT
field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); foot._p.append(field)
d.core_properties.title='Gıda tazeliğinin elektronik burun ve görüntü işleme ile değerlendirilmesi'
d.core_properties.author='Kemal Baran'
def p(t,size=None):
 a=d.add_paragraph(t)
 if size:
  for r in a.runs:r.font.size=Pt(size)
 return a
def h(t,level=1):d.add_heading(t,level)
def page():d.add_page_break()
def table(head,rows,widths):
 t=d.add_table(rows=1,cols=len(head));t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Cm(w)
 for c,w,tx in zip(t.rows[0].cells,widths,head):c.width=Cm(w);c.text=tx
 rep=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(rep)
 for row in rows:
  for c,w,tx in zip(t.add_row().cells,widths,row):c.width=Cm(w);c.text=tx
 for i,row in enumerate(t.rows):
  row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c in row.cells:
   cp=c._tc.get_or_add_tcPr();bd=OxmlElement('w:tcBorders')
   for edge in ['top','bottom','left','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');bd.append(e)
   cp.append(bd);mar=OxmlElement('w:tcMar')
   for edge in ['top','bottom','left','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');mar.append(e)
   cp.append(mar)
   if i==0:
    e=OxmlElement('w:shd');e.set(qn('w:fill'),'E8EDF2');cp.append(e)
   for a in c.paragraphs:
    a.paragraph_format.space_after=Pt(2);a.paragraph_format.line_spacing=1.03
    for r in a.runs:r.font.size=Pt(10);r.bold=(i==0)
 d.add_paragraph().paragraph_format.space_after=Pt(0)

d.add_paragraph('Gıda tazeliğinin elektronik burun ve görüntü işleme ile değerlendirilmesi',style='Title')
p('ATİ projesi için literatür tarama raporu',size=13)
p('Hazırlayan: Kemal BARAN | Öğrenci numarası: 02230204007\nMalatya Turgut Özal Üniversitesi\nElektrik ve Elektronik Mühendisliği\nDanışman: Dr. Öğr. Üyesi Yağmur ÖLMEZ\nTarih: 29 Ekim 2026',size=10)
h('1 Araştırmanın amacı ve kapsamı')
p('Bu raporda, gıdaların tazeliğini gaz sensörleri ve makine öğrenmesiyle inceleyen çalışmaları araştırdım. Kendi projemde dana eti ve muz kullanmayı planlıyorum. Bu yüzden özellikle et ve meyve çalışmalarına baktım. Benzer sistemlerin tavuk, balık ve süt gibi ürünlerde nasıl kullanıldığını da inceledim. Amacım, daha önce yapılan çalışmalardan yararlanarak hangi sensörleri kullanabileceğimi, hazır veriyi nasıl kullanacağımı ve sonuçları nasıl değerlendireceğimi belirlemekti.')
h('1 1 Araştırmacılar neden bu konuyu seçmiştir',2)
p('İncelediğim çalışmalarda araştırmacılar, gıdaların durumunu daha hızlı ve daha kolay ölçmek istemiş. Örneğin Anwar ve Anwar, tavukta kalite kontrolünün uzmanlık ve laboratuvar imkânı gerektirmesinden yola çıkmış. Grassi ve arkadaşları ise et ve balıkta kullanılabilecek taşınabilir ve daha az sensörlü bir cihaz geliştirmiş. Benim projemin amacı da düşük maliyetli bir düzenek kurup gıdadan alınan ölçümleri bilgisayarda değerlendirmek. Ancak böyle bir cihazın laboratuvar analizinin yerini tamamen aldığını söylemek doğru olmaz.')
p('Meyve çalışmalarında biraz farklı bir amaç var. Araştırmacılar meyveyi kesmeden veya zarar vermeden olgunluğunu anlamaya çalışmış. Chen ve arkadaşları muzun kokusunu ve kabuk rengini birlikte kullanmış. Trebar ve arkadaşları da elmanın olgunlaşmasını gaz sensörleriyle takip etmiş. Buradan, dana etinde tazelik durumuna, muzda ise olgunluk durumuna bakmam gerektiğini anladım. İkisi için aynı etiketleri kullanmayı düşünmüyorum.')
h('1 2 Taramanın sınırları',2)
p('Bu raporu hazırlarken daha önce taradığım on bir araştırma ve bir veri seti yayını üzerinden ilerledim. Bunlara kamera seçeneği için bir teknik kaynak da ekledim. Bütün literatürü taradığımı söylemiyorum; projemle bağlantılı örnekleri bir araya getirdim. Bazı yayınlarda sensör kodlarına veya indirilebilir veri bağlantısına ulaşamadım. Bu bilgileri tahmin ederek doldurmadım. Raporda geçen başarı oranları araştırmacıların sonuçlarıdır; henüz kendi sistemimin deney sonucu yok.')

page();h('2 İncelenen gıdalar ve kullanılan veri setleri')
h('2 1 Et ve meyve verileri',2)
p('Tavukla yapılan iki çalışma, verinin nasıl toplandığını anlamam açısından faydalı oldu. Anwar ve Anwar on beş günlük ölçüm yapmış ve verisini GitHub üzerinden paylaşmış. Xiong ve arkadaşları ise üç yüz ölçüm seti kullanmış. Ben artık dana etiyle çalışacak olsam da bu araştırmaların veri toplama ve test yöntemlerinden yararlanabilirim. Yine de tavuk verisini dana eti verisi olarak kullanamam; ölçülen gıda ve çıkan gaz örüntüsü farklı olabilir.')
p('Muz çalışmasında Chen ve arkadaşları, yedi gün boyunca toplam yüz beş ölçüm almış. Muzları ham, yarı olgun, tam olgun ve aşırı olgun olarak ayırmış. Trebar ve arkadaşlarının elma çalışmasında ise elli iki ölçüm ve dokuz yeni test ölçümü bulunuyor. Burada dikkat ettiğim nokta şu: aynı meyveden tekrar tekrar ölçüm almak, o kadar farklı meyve kullanıldığı anlamına gelmiyor. Hazır veri setini değerlendirirken farklı numunelerin eğitim ve testte ayrılmasına dikkat etmem gerekiyor.')
table(['Kaynak','Gıda ve veri kaynağı','Boyut ve hedef'],[
('Anwar ve Anwar','Tavuk; araştırmacıların ölçümleri; açık depo','15 günlük kayıt; taze, yarı taze ve bozulmuş sınıfları'),
('Xiong vd.','Tavuk; deneysel sensör verileri','300 ölçüm seti; tazelik sınıflandırması'),
('Chen vd.','Muz; eşleşmiş gaz ve kamera ölçümleri','105 ölçüm, 7 gün; dört olgunluk evresi'),
('Trebar vd.','Golden Delicious elma; deneysel kayıtlar','52 ölçüm ve 9 yeni test; olgunlaşma evreleri'),
('Dana veri ailesi','Dana eti; ortak açık veri ailesinin farklı analizleri','12 kesim, 26.640 satır kullanılan çalışma; kalite sınıfları ve mikrobiyal yük'),
('Setyagraha vd.','Ton balığı, somon, morina, karides ve yengeç; ESF','336.997 veri noktası; deniz ürünü tazeliği'),
('Grassi vd. 2019','Dana, tavuk, somon ve pisi balığı; kendi deneyleri','Sırasıyla 80, 88, 72 ve 63 örnek; referans analizle sınıflar')
],[3.1,7,7.7])
h('2 2 Diğer ürünler ve açık veri durumu',2)
p('Diğer çalışmalarda Grassi ve arkadaşları dil balığı, barbun ve mürekkep balığını; Yang ve Wei sütteki toplam bakteri sayısını; Wei ve arkadaşları da istiridye tazeliğini incelemiş. Bu çalışmaların ham verilerinin indirilebildiği bir depoyu bu taramada doğrulayamadım. Bu nedenle makalede anlatılan yöntemi inceleyebilirim ama verisinin elimde olduğunu söyleyemem.')
p('Dana eti için özellikle Wijaya ve arkadaşlarının veri seti yayınına ve aynı veri ailesini kullanan araştırmalara odaklanmayı planlıyorum. Tavuk çalışmasının açık deposu da github.com/talhaanwarch/chicken_assessment_e-nose adresinde bulunuyor. Bu depoyu yöntem örneği olarak inceleyebilirim. Hazır dana verisini kullanmadan önce de içindeki sensörlerin, ölçüm birimlerinin ve etiketlerin kendi sistemimle uyumunu kontrol etmem gerekiyor.')

page();h('3 Kullanılan sensörler ve ölçüm düzenleri')
h('3 1 Gaz sensörü dizileri',2)
p('Çalışmalarda genellikle tek bir sensör yerine birkaç gaz sensörü birlikte kullanılmış. Amaç, sensörlerin birlikte verdiği tepkiye bakarak gıdanın durumunu ayırmak. MOS, metal oksit yarı iletken sensörlerin kısaltması. MQ, TGS ve GGS serileri farklı araştırmalarda karşıma çıktı. Aynı sayıda sensör kullanılması, iki cihazın aynı ölçümü yaptığı anlamına gelmiyor. Sensör modeli ve ölçüm düzeni de önemli.')
table(['Çalışma','Sensör ve yardımcı donanım','Ölçümün kullanım biçimi'],[
('Anwar ve Anwar — Tavuk','MQ2, MQ3, MQ6, MQ7, MQ9, MQ135; DHT22','Gaz örüntüsü; sıcaklık ve nem takibi'),
('Xiong vd. — Tavuk','MQ135, MQ136, MQ137, MQ138; TGS2602','Gaz tepkilerinden görüntü temsili üretimi'),
('Chen vd. — Muz','TGS2600, 2602, 2603, 2610, 2611, 2612, 2620; kamera','Sensör tepkileri ve RGB renk bilgisi'),
('Trebar vd. — Elma','MQ3, MQ135, MQ136, MQ138','Olgunlaşma ile değişen gaz örüntüsü'),
('Feyzioğlu ve Taşpınar — Dana','11 MQ kanalı; azaltılmış girdilerde MQ137 ve MQ5','TVC de azaltılmış model girdisidir'),
('Setyagraha vd. — Deniz ürünleri','Sekiz kanaldan MQ137, MQ2, MQ136 ve MQ9 seçimi','Özellik seçimiyle daha az kanallı model'),
('Grassi vd. 2019 — Et ve balık','GGS8530, GGS5430, GGS2530, GGS10530','Dört MOS sensörlü taşınabilir sistem'),
('Grassi vd. 2022 — Deniz ürünleri','4 MOS, 1 fotoiyonizasyon dedektörü, 2 elektrokimyasal hücre','Birden fazla algılama teknolojisi')
],[3,8.1,6.7])
h('3 2 Kamera ve çevre ölçümlerinin rolü',2)
p('Chen ve arkadaşlarının muz çalışmasında kamera kabuk rengini, gaz sensörleri ise koku değişimini takip etmiş. Bu yaklaşım benim için önemli çünkü muzun sararması ve lekelenmesi görüntüden incelenebilir. Dana etinde de yüzey rengi ve doku değişimine bakılabilir. Fakat yalnız fotoğrafa bakarak etin mikrobiyolojik açıdan güvenli olduğunu söyleyemem. Görüntüyü gaz ölçümünü destekleyen ek bir bilgi olarak düşünüyorum.')
p('Süt ve istiridye çalışmalarında kullanılan sensörlerin tam model kodlarını erişebildiğim bilgilerden doğrulayamadım. Bu yüzden tabloya tahmini sensör isimleri yazmadım. Bu yayınlar, kullanılan makine öğrenmesi yaklaşımını görmek açısından yararlı. Aynı donanımı kurmak için ise yöntem kısmındaki ayrıntılara ulaşmak gerekir.')
h('3 3 ATİ sensörlerinin literatürdeki yeri',2)
p('Kendi düzeneğimde MQ3, MQ135 ve MQ137 kullanmayı planlıyorum. Bu sensörler farklı yayınlarda yer alıyor; fakat bu üç sensörün birlikte dana eti ve muzda yeterli olduğunu şimdiden söyleyemem. BME280 ile de sıcaklık, nem ve basıncı kaydedeceğim. BME280 gaz ölçmüyor ve ortamı sabit tutmuyor. Ön denemelerde sınıfların sensör verilerinden ayrılıp ayrılmadığına bakarak bu düzeni değerlendireceğim.')

page();h('4 Makine öğrenmesi modelleri ve başarı sonuçları')
h('4 1 Kullanılan yaklaşımlar',2)
p('Çalışmalarda en sık karşılaştığım yöntemler RF, SVM, KNN ve yapay sinir ağları oldu. RF birden fazla karar ağacının sonucunu kullanıyor. SVM sınıfları ayırmaya, KNN ise benzer ölçümlerin hangi sınıfta olduğuna bakıyor. CNN ve LSTM daha farklı veri yapıları için kullanılan sinir ağı yaklaşımları. PCA ve RFE ise veriyi sadeleştirmek veya özellik seçmek için kullanılıyor. Kendi projemde önce RF ve SVM ile başlayıp aynı test verisindeki sonuçlarını karşılaştırmayı düşünüyorum.')
table(['Kaynak ve model','Bildirilen sonuç','Sonucun yorumlanması'],[
('Anwar ve Anwar — RF; SVM ve RFE','RF %100 rastgele ayrım; %69 grup ayrımı. SVM ve RFE %78,5.','Aynı veri için test düzeni sonucu değiştiriyor.'),
('Xiong vd. — AlexNet; SVM','AlexNet %99,70; SVM %94,33 doğruluk.','Gaz verisinin görüntü temsiliyle transfer öğrenmesi; kamera görüntüsü değildir.'),
('Chen vd. — PCA ve KNN','Sensör %98,10; sensör ve kamera %100 doğruluk.','105 ölçüm; birini dışarıda bırakma doğrulaması.'),
('Trebar vd. — KNN','Birleşik deney verisiyle 9 yeni testte %100.','Küçük test kümesi; bütün koşullara genellenemez.'),
('Feyzioğlu ve Taşpınar — ANN','Azaltılmış girdilerle %100 doğruluk.','TVC girdisi içerir; yalnız gaz sensörü sonucu değildir.'),
('Özkat — Ağaç tabanlı model','%81 ±10 yüzde puan doğruluk; macro F1 0,68.','Kesim temelli dışarıda bırakılan veriyle değerlendirme.'),
('Setyagraha vd. — XGBoost','%100 doğruluk; %99,8 çapraz doğrulama.','Bağımsız numune ayrımı ayrıca incelenmelidir.'),
('Grassi vd. 2019 — KNN ve PLS DA','Global duyarlılık >%83,3; özgüllük >%84.','Bu ölçütler genel doğruluk olarak adlandırılmamalıdır.'),
('Grassi vd. 2022 — KNN','Duyarlılık, özgüllük ve kesinlik %100.','Her biri farklı performans ölçütüdür.'),
('Yang ve Wei — ANN','Bakteri yükü sınıflarında %100; sayısal tahminde R² >0,99.','Sınıflandırma ve regresyon sonuçları ayrıdır.'),
('Wei vd. — PriorBoost CNN LSTM','Bildirilen başarı %69,7’den %81,2’ye.','Ön bilgi eklenen modelle iyileşme; farklı sıcaklıklar.')
],[4.1,6.7,7])
p('Bu tablodan tek başına “en iyi model budur” sonucunu çıkaramıyorum. Çünkü her çalışma farklı gıda, veri ve test düzeni kullanmış. Çok yüksek başarı elde edilen bir model, benim cihazımdan gelen yeni ölçümlerde aynı sonucu vermeyebilir. Bu yüzden başarı oranının yanında nasıl test edildiğine de bakmak gerekiyor.',size=10)

page();h('5 Deney koşulları ve sonuçların güvenilirliği')
h('5 1 Saklama koşulu ile ölçüm koşulu farklıdır',2)
p('Ortam koşullarını incelediğimde çalışmaların aynı şekilde yapılmadığını gördüm. Anwar ve Anwar tavuk ölçümlerini aktif sıcaklık kontrolü olmadan yapmış ve sıcaklık ile nemi izlemiş. Chen ve arkadaşları muz için belirli sıcaklık ve nem aralıkları kullanmış. Mastersense çalışmasında et ve balık soğukta saklanmış, ölçümden önce oda sıcaklığında dengelenmesi beklenmiş. İstiridye çalışmasında ise birden fazla sıcaklık denenmiş. Sayısal sonuçları değerlendirirken bu farkları da dikkate almak gerekiyor.')
p('Hazır veriyle eğittiğim modele sensörden yeni ölçüm vereceğim için ortam koşullarının uyumu önemli. Veri setinde kullanılan numune miktarını, kabı, bekleme süresini, sıcaklığı ve nemi inceleyeceğim. Canlı ölçüm düzenimi bu koşullara mümkün olduğunca uygun kuracağım. Yeni bir eğitim veri seti toplamayacağım; sensörleri modelin kullanacağı anlık ölçümleri almak için çalıştıracağım. Ortam farklıysa hazır verideki başarının kendi cihazımda aynı olacağını varsaymayacağım.')
h('5 2 Tazelik etiketleri nasıl belirlenmiştir',2)
p('Çalışmalarda tazelik etiketleri de aynı şekilde belirlenmemiş. Anwar ve Anwar süre ve duyusal değişimleri kullanmış. Grassi ve arkadaşları toplam canlı mikroorganizma sayısını referans almış. Muz çalışmasında kabuk rengiyle olgunluk evreleri ilişkilendirilmiş. Süt çalışmasında ise bakteri yükü tahmin edilmiş. Bu nedenle bir yayındaki “olgun” etiketi ile başka bir yayındaki “taze” etiketi aynı şeyi anlatmıyor.')
p('Dana eti ve muz için hazır veri setindeki sınıfların nasıl belirlendiğini inceleyeceğim. Modelin çıktısını bu etiketlere göre yorumlayacağım; kendi başıma yeni bir etiketleme deneyi yapmayacağım. Etiketler yalnız süre veya gözleme dayanıyorsa bu sınırı belirteceğim. Dana etinde tazelik ile muzda olgunluk farklı hedefler olduğu için aynı sınıfları iki gıdaya uygulamayacağım.')
h('5 3 Veri sızıntısı ve bağımsız test',2)
p('Benim için en önemli noktalardan biri veri sızıntısı oldu. Aynı et parçasından kısa aralıklarla alınan ölçümler birbirine çok benzeyebilir. Bunların bir kısmı eğitimde, bir kısmı testte olursa model olduğundan başarılı görünebilir. Tavuk çalışmasında veri ayırma yöntemi değişince başarının düşmesi bunu gösteriyor. Dana çalışmalarında da etiketi belirleyen bilginin modele girdi olarak verilmesinin sonucu yükseltebildiği görülüyor.')
p('Bunu önlemek için aynı numuneye ait kayıtları aynı grupta tutmayı planlıyorum. Eğitim ve testte farklı numuneler veya farklı deney partileri bulunmalı. Veriyi ölçekleme ve özellik seçme işlemlerini de eğitim verisiyle yapmalıyım. Toplam canlı mikroorganizma sayısı etiketi belirlemek için kullanılıyorsa, yalnız gaz sensörleriyle çalışacak modele bu değeri girdi olarak eklememeliyim. Sonuçlarda doğruluğun yanında hangi sınıfların karıştırıldığını da göstermeyi düşünüyorum.')
h('5 4 Farklı veri setlerinin birleştirilmesi',2)
p('Hazır veri setindeki özelliklerle canlı sensör ölçümleri aynı anlama gelmeli. Ham ADC, direnç oranı ve gaz konsantrasyonu birbirinin yerine kullanılamaz. Sensör kanallarını, birimleri ve gerekli kalibrasyonu kontrol edeceğim. Python’da canlı ölçümlere eğitimdeki ön işleme adımlarını uygulayacağım. Özelliklerin adı ve sırası da aynı olacak. Yalnız sütun adlarını değiştirerek uyum sağlandığını kabul etmeyeceğim.')

page();h('6 Bulguların ATİ projesine uygulanması')
h('6 1 Dana eti ve muz için ayrı hedefler',2)
p('ATİ V1’de dana eti tazeliği ve muz olgunluğu için uygun hazır veri setleriyle ayrı modeller kullanmayı planlıyorum. Kullanıcı hangi gıdayı seçerse ilgili model çalışacak. Dana eti için açık gaz sensörü verileri bulunuyor. Muz için bulduğumuz hazır görüntü verileri gaz modeli eğitiminde kullanılamaz; uygun muz gaz veri seti henüz doğrulanmadı. Muzun V1’e eklenmesi bu veri uyumunun sağlanmasına bağlı.')
h('6 2 Hazır veriyle eğitim ve canlı sensör ölçümleri',2)
p('Yeni bir eğitim veri seti toplamayacağım. Modeli hazır veri setiyle Python’da eğiteceğim. STM32 NUCLEO-F302R8 ile MQ3, MQ135 ve MQ137’den canlı ölçümler alıp BME280 ortam bilgileriyle bilgisayara aktaracağım. Python bu ölçümleri hazırlayıp eğitilmiş modele verecek. Model de seçilen gıdanın durumunu tahmin edecek. Sensörden alınan canlı ölçüm, hazır veriyle yapılan eğitimden ayrı bir aşama olacak.')
p('RF ve SVM modellerini hazır verinin eğitim bölümünde karşılaştıracağım. Ölçekleme ve özellik seçimini burada yapıp canlı kullanımda aynı dönüşümleri uygulayacağım. Modelin beklediği bir sensör veya özellik cihazda yoksa rastgele değerle doldurmayacağım. Ortak ve uygun özelliklerle yeniden eğitim yapacağım ya da donanım ve veri seçimini gözden geçireceğim.')
h('6 3 ATİ V2 için görüntü işleme alternatifi',2)
p('ATİ V2 için alternatifim ESP32-CAM ile görüntü işleme. Chen ve arkadaşlarının muz çalışması bu fikir için örnek oluşturuyor. V2’de uygun hazır görüntü verisiyle ayrı bir model eğitip kameradan gelen görüntüleri Python ve OpenCV üzerinden değerlendirebilirim. Bu aşama, gaz sensörleriyle çalışacak V1’in ana kapsamına dâhil değil.')
p('V2’de kamera ölçümlerinde ışığı, açıyı ve mesafeyi mümkün olduğunca sabit tutacağım. Hazır görüntü verisindeki koşulların kendi kameramla farklı olabileceğini dikkate alacağım. Birbirinden bağımsız görüntü ve gaz veri setlerini aynı numuneye aitmiş gibi birleştirmeyeceğim.')
h('6 4 Genel değerlendirme',2)
p('Bu taramadan sonra planımı hazır veriyle eğitim ve sensörlerden canlı tahmin olarak netleştirdim. ATİ V1’de önceliğim, seçtiğim veri setinin sensörleriyle cihazımın ölçümlerini uyumlu hâle getirmek. RF ve SVM’yi hazır veride karşılaştırıp uygun modeli Python’da kullanacağım. Veri setindeki test başarısını cihazımın gerçek kullanım başarısıyla aynı kabul etmeyeceğim. Görüntü işlemeyi ise ATİ V2 için alternatif olarak değerlendireceğim.')

h('Yapay Zekâ Kullanım Beyanı',2)
p('Bu raporda yapay zekâ aracı, metin düzenleme, fikir üretme ve kaynak araştırması amacıyla destekleyici olarak kullanılmıştır. Tüm teknik kararlar, hesaplamalar ve nihai değerlendirmeler benim tarafımdan yapılmıştır.')

page();h('Kaynakça')
refs=[
'[1] Anwar, H. ve Anwar, T. (2025). Quality assessment of chicken using machine learning and electronic nose. Sensing and Bio-Sensing Research, 47, 100739. https://doi.org/10.1016/j.sbsr.2025.100739',
'[2] Xiong, Y., Li, Y., Wang, C., Shi, H., Wang, S., Yong, C., Gong, Y., Zhang, W. ve Zou, X. (2023). Non-Destructive Detection of Chicken Freshness Based on Electronic Nose Technology and Transfer Learning. Agriculture, 13(2), 496. https://doi.org/10.3390/agriculture13020496',
'[3] Chen, L.-Y., Wu, C.-C., Chou, T.-I., Chiu, S.-W. ve Tang, K.-T. (2018). Development of a Dual MOS Electronic Nose/Camera System for Improving Fruit Ripeness Classification. Sensors, 18(10), 3256. https://doi.org/10.3390/s18103256',
'[4] Trebar, M., Žalik, A. ve Vidrih, R. (2024). Assessment of ‘Golden Delicious’ Apples Using an Electronic Nose and Machine Learning to Determine Ripening Stages. Foods, 13(16), 2530. https://doi.org/10.3390/foods13162530',
'[5] Feyzioğlu, A. ve Taşpınar, Y. S. (2023). Beef Quality Classification with Reduced E-Nose Data Features According to Beef Cut Types. Sensors, 23(4), 2222. https://doi.org/10.3390/s23042222',
'[6] Özkat, E. C. (2026). Leakage-Free Benchmarking of Electronic Noses for Beef Freshness: A Signal-Richness Criterion for Model Selection. Foods, 15(16), 2798. https://doi.org/10.3390/foods15162798',
'[7] Setyagraha, M. R. M., Nurqamaradillah, H. A., Hermawan, L. M., Pratama, N. R., Novamizanti, L. ve Wijaya, D. R. (2025). A Portable Real-Time Electronic Nose for Evaluating Seafood Freshness Using Machine Learning. IEEE Access, 13, 99583–99602. https://doi.org/10.1109/ACCESS.2025.3577128',
'[8] Grassi, S., Benedetti, S., Opizzio, M., di Nardo, E. ve Buratti, S. (2019). Meat and Fish Freshness Assessment by a Portable and Simplified Electronic Nose System (Mastersense). Sensors, 19(14), 3225. https://doi.org/10.3390/s19143225',
'[9] Grassi, S., Benedetti, S., Magnani, L., Pianezzola, A. ve Buratti, S. (2022). Seafood freshness: e-nose data for classification purposes. Food Control, 138, 108994. https://doi.org/10.1016/j.foodcont.2022.108994',
'[10] Yang, Y. ve Wei, L. (2021). Application of E-nose technology combined with artificial neural network to predict total bacterial count in milk. Journal of Dairy Science, 104(10), 10558–10565. https://doi.org/10.3168/jds.2020-19987',
'[11] Wei, G. ve diğerleri (2025). A prior knowledge boosted CNN-LSTM prediction model for oyster freshness evaluation based on an electronic nose. Journal of Food Composition and Analysis, 148, 108397. https://doi.org/10.1016/j.jfca.2025.108397',
'[12] Wijaya, D. R., Sarno, R., Zulaika, E. ve Afianti, F. (2022). Electronic nose homogeneous data sets for beef quality classification and microbial population prediction. BMC Research Notes, 15, 237. https://doi.org/10.1186/s13104-022-06126-9',
'[13] Espressif Systems. ESP32 Camera Driver. Teknik dokümantasyon ve kamera sürücüsü. https://github.com/espressif/esp32-camera (Önceki taramada erişim: 26.10.2026).'
]
for ref in refs:
 a=p(ref,10);a.paragraph_format.line_spacing=1;a.paragraph_format.space_after=Pt(7)
d.save(OUT/'ATI_Literatur_Tarama_Raporu.docx')
print(OUT/'ATI_Literatur_Tarama_Raporu.docx')
