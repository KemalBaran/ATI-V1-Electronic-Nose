from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'output' / 'pdf'
OUT.mkdir(parents=True, exist_ok=True)
doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.top_margin, s.bottom_margin = Cm(1.7), Cm(1.7)
s.left_margin, s.right_margin = Cm(1.8), Cm(1.8)
s.footer_distance = Cm(.8)
for name in ['Normal', 'Title', 'Heading 1', 'Heading 2', 'Heading 3']:
 st = doc.styles[name]
 st.font.name = 'Times New Roman'
 st.font.color.rgb = RGBColor(0,0,0)
 st.font.size = Pt(11)
 st.paragraph_format.space_after = Pt(6)
 st.paragraph_format.line_spacing = 1.08
doc.styles['Title'].font.size = Pt(23)
doc.styles['Heading 1'].font.size = Pt(15)
doc.styles['Heading 2'].font.size = Pt(12)
doc.styles['Heading 3'].font.size = Pt(11)
for name in ['Heading 1','Heading 2','Heading 3']:
 doc.styles[name].font.bold = True
 doc.styles[name].paragraph_format.space_before = Pt(9)
 doc.styles[name].paragraph_format.keep_with_next = True
foot=s.footer.paragraphs[0]
foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT
foot.add_run('Proje Öneri Formu  |  ').font.size=Pt(9)
f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); foot._p.append(f)
doc.core_properties.title='ATİ V1 Proje Öneri Formu'
doc.core_properties.author='Kemal Baran'

def p(text, bold=False, size=None):
 a=doc.add_paragraph()
 r=a.add_run(text); r.bold=bold
 if size: r.font.size=Pt(size)
 return a
def h(text, level=1): doc.add_heading(text,level=level)
def page(): doc.add_page_break()
def table(headers, rows, widths, size=10):
 t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER
 t.autofit=False
 for c,w in zip(t.columns,widths): c.width=Cm(w)
 for c,w,tx in zip(t.rows[0].cells,widths,headers): c.width=Cm(w); c.text=tx
 trpr=t.rows[0]._tr.get_or_add_trPr(); rep=OxmlElement('w:tblHeader'); trpr.append(rep)
 for row in rows:
  cells=t.add_row().cells
  for c,w,tx in zip(cells,widths,row): c.width=Cm(w); c.text=str(tx)
 for ir,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr(); ns=OxmlElement('w:cantSplit'); pr.append(ns)
  for c in row.cells:
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   cp=c._tc.get_or_add_tcPr()
   borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    b=OxmlElement('w:'+edge); b.set(qn('w:val'),'single'); b.set(qn('w:sz'),'4'); b.set(qn('w:color'),'BFC5CB'); borders.append(b)
   cp.append(borders)
   margins=OxmlElement('w:tcMar')
   for edge in ['top','left','bottom','right']:
    el=OxmlElement('w:'+edge); el.set(qn('w:w'),'85'); el.set(qn('w:type'),'dxa'); margins.append(el)
   cp.append(margins)
   if ir==0:
    sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),'E7ECF0'); cp.append(sh)
   for par in c.paragraphs:
    par.paragraph_format.space_after=Pt(2)
    par.paragraph_format.line_spacing=1.03
    for r in par.runs: r.font.size=Pt(size); r.bold=(ir==0)
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
 return t

# 1 - General information and summary, keeping the teacher's section order.
doc.add_paragraph('ATİ V1 Proje Öneri Formu',style='Title')
h('1 Genel bilgiler')
p('Proje adı: ATİ V1 - Akıllı Tazelik İndeksi: Elektronik Burun Tabanlı Dana Eti Tazeliği ve Muz Olgunluğu Analizi',True)
p('Üniversite ve bölüm: Malatya Turgut Özal Üniversitesi / Elektrik ve Elektronik Mühendisliği')
p('Ders adı ve dönem: Mühendislik Tasarımı / 2026-2027 Güz Dönemi')
p('Başvuru tarihi: 26.10.2026')
h('Başvuru sahibi bilgileri',2)
table(['Adı ve soyadı','Öğrenci numarası','E-posta'],[['Kemal BARAN','02230204007','kemalbaran421@gmail.com']],[4.4,4,9])
h('Danışman bilgileri',2)
p('Unvanı adı ve soyadı: Dr. Öğr. Üyesi Yağmur ÖLMEZ')
p('Bölümü ve kurumu: Elektrik ve Elektronik Mühendisliği / Malatya Turgut Özal Üniversitesi')
p('E-posta: yagmur.olmez@ozal.edu.tr')
h('2 Proje özeti')
p('Bu projede, dana etinin tazeliğini ve muzun olgunluğunu inceleyebileceğim düşük maliyetli bir sistem geliştirmeyi amaçlıyorum. Hazır veri setlerindeki gaz sensörü ölçümleriyle modeller eğiterek gıdaların durumunu sınıflandırmayı planlıyorum. ATİ V1’de gaz sensörleri ve ortam ölçümleriyle çalışacağım.')
p('Sensörleri STM32 Nucleo-F302R8 kartıyla okuyacağım. MQ3, MQ4, MQ5, MQ135 ve MQ137 gaz sensörlerini, BME280’i ise ortam bilgilerini kaydetmek için kullanacağım. Verileri bilgisayara aktarıp Python ortamında işleyeceğim. Random Forest ve SVM modellerini karşılaştıracağım. Kullanıcı dana eti veya muz seçtiğinde, seçilen gıdaya ait model çalışacak.')
p('Dana eti ve muz için hazır veri setlerini ayrı ayrı kullanmayı planlıyorum. Çünkü ette tazelik, muzda ise olgunluk durumunu inceleyeceğim. Ekim ayında düzenek kurulumuna, Kasım ayında hazır veri setlerini incelemeye, Aralık ayında model geliştirmeye ve Ocak ayında testlerle raporlamaya odaklanmayı planlıyorum.')
p('Anahtar kelimeler: Elektronik burun, STM32 Nucleo-F302R8, gıda tazeliği, Random Forest, SVM.',size=10)

# 2 - Literature narrative.
page(); h('3 Literatür araştırması')
p('Literatürü incelerken gaz sensörleriyle et, meyve ve deniz ürünlerinin durumunu araştıran çalışmalar gördüm. Araştırmacılar, farklı sensörlerden gelen ölçümleri makine öğrenmesiyle değerlendirmiş. Ben de bu çalışmaların hangi verileri kullandığına, nasıl test edildiğine ve kendi projemde nelerden yararlanabileceğime baktım.')
p('Anwar ve Anwar, tavukta MQ serisi gaz sensörleriyle Random Forest ve SVM modellerini denemiş. Veriyi eğitim ve teste ayırma şekli değişince başarılarının da belirgin şekilde değiştiğini görmüşler. Xiong ve arkadaşları ise tavuk sensör verilerini görüntü biçiminde temsil ederek AlexNet kullanmış. Kendi projemde dana eti kullanacağım; bu çalışmaların özellikle veri toplama ve test yöntemlerinden yararlanabilirim.')
p('Chen ve arkadaşları muzda gaz sensörlerini kamerayla birlikte kullanmış. KNN modeliyle yaptıkları değerlendirmede, görüntünün sensör verisine katkı sağladığını göstermişler. Trebar ve arkadaşları da elma olgunluğunu MQ sensörleri ve KNN ile incelemiş. Bu örneklerden muzun olgunluk evrelerini tanımlama konusunda yararlanıyorum. Kendi ilk sürümümde gaz sensörü verileriyle ilerleyeceğim.')
p('Dana eti tarafında Feyzioğlu ve Taşpınar, açık veri kullanarak yapay sinir ağları ve farklı modelleri karşılaştırmış. Ancak yüksek başarı bildirdikleri modelde mikroorganizma sayısı da girdi olarak bulunuyor. Özkat ise aynı veri ailesini daha bağımsız bir test düzeniyle değerlendirmiş ve sonucun değiştiğini göstermiş. Buradan, yalnız başarı yüzdesine bakmamam gerektiğini anladım. Modelin hangi bilgileri kullandığına ve yeni numunelerle test edilip edilmediğine de dikkat edeceğim.')
h('Önerilen projenin literatürle ilişkisi',2)
p('Kendi projemde hazır dana eti ve muz veri setleriyle ayrı modeller kurmayı planlıyorum. Veri setlerinin sensörlerini, ölçüm koşullarını ve etiketlerini inceleyeceğim. Sensörleri veya koşulları uyuşmayan verileri doğrudan birleştirmeyeceğim. Numune bilgisi varsa aynı numuneye ait kayıtları eğitim ve test arasında dağıtmayacağım.')

# 3 - Comparison table, two pages.
page(); h('İlgili çalışmaların karşılaştırılması',2)
table(['Kaynak ve yıl','Yöntem veya yaklaşım','Temel bulgu ve sınırlılık','Projeyle ilişkisi'],[
('Anwar ve Anwar\n2025','Tavuk; 15 günlük kendi verileri, açık GitHub deposu. MQ2/3/6/7/9/135 + DHT22; RF ve SVM.','RF %100 rastgele, %69 rastgele olmayan ayrım; SVM+RFE %78,5. Etiketler süre ve duyusal değişim temelli.','Veri toplama ve numune bazlı test düzenine örnek.'),
('Xiong vd.\n2023','Tavuk; 300 ölçüm seti. MQ135/136/137/138 + TGS2602. AlexNet, GoogLeNet, ResNet, SVM/RF/KNN.','AlexNet %99,70; SVM %94,33. Yaklaşık 10 °C ölçüm odası; gaz hattında kurutma. MQ3 bulunmuyor.','Gaz eğrilerinden özellik çıkarma ve kontrollü ölçüm düzeni.'),
('Chen vd.\n2018','Muz; 7 gün, 105 ölçüm. TGS2600/2602/2603/2610/2611/2612/2620 + kamera; PCA/LDA + KNN/SVM.','Yalnız e-nose %98,10; kamera birleşimi %100. Leave-one-out; olgunluk sınıfları bozulma etiketiyle aynı değil.','Muz olgunluk evreleri ve gaz sensörü yaklaşımına örnek.'),
('Trebar vd.\n2024','Elma; 52 ölçüm + 9 yeni test. MQ3/135/136/138; PCA, K-means, KNN.','Birleşik veriyle testte %100; bazı tek deney modelleri %44,44-66,67. Küçük test seti; gün girdisi var.','Meyve verilerinde mevsim, nem ve sıcaklığın kaydedilmesi.'),
('Feyzioğlu ve Taşpınar\n2023','Dana; açık 12 kesim, 26.640 satır. 11 MQ kanalı; ANOVA, ANN, KNN, lojistik regresyon.','Azaltılmış girdiler TVC, MQ137, MQ5; ANN %100. TVC girdisi hedef bilgisi içeriyor.','Etiket belirleyen ölçümü sınıflandırma girdisi yapmama.'),
('Özkat\n2026','Aynı dana veri ailesi; gradient-boosted trees ve CNN; kesim dışarıda bırakılarak test.','Ağaç modeli doğruluk %81 ±10 yüzde puan; macro-F1 0,68. Yeni kesimlere genelleme daha zor.','Gerçekçi doğrulama ve yüksek yüzdeleri bağlamıyla yorumlama.')
],[2.5,5.4,5.6,3.9],size=10)
p('Tablodaki başarılar ilgili araştırmacıların sonuçlarıdır; benim sistemimin başarısını göstermiyor. Kendi sonuçlarımı hazır veri setlerinde ayırdığım test verileri üzerinden değerlendireceğim.',size=10)
p('Hazır dana eti verilerini model eğitimi ve testlerinde kullanacağım. Tavuk çalışmalarını da ölçüm ve test düzeni açısından örnek alabilirim; ancak tavuk verisini dana eti verisi gibi kullanmayacağım. Deniz ürünleri ve süt çalışmalarında farklı modeller denenmiş olması da her gıda için aynı yöntemin en iyi sonucu vermeyebileceğini gösteriyor.')

# 6 - Aims and design.
page(); h('4 Amaç ve hedefler'); h('Projenin amacı',2)
p('Amacım, hazır dana eti ve muz veri setleriyle modeller geliştirerek çalışan bir prototip hazırlamak. Dana etinde tazelik durumunu, muzda olgunluğu ayrı ayrı değerlendireceğim. Sonuçları yalnız gözle yorumlamak yerine, ölçüm koşulları belli olan veriler üzerinden karşılaştırmak istiyorum.')
h('Ölçülebilir hedefler',2)
table(['No','Hedef','Başarı ölçütü'],[
('1','Sensör okuma ve bilgisayara aktarım altyapısını kurmak.','Beş MQ kanalı ve BME280 ölçümlerinin zaman damgasıyla kaydedilebilmesi; hata durumlarının işaretlenmesi.'),
('2','Dana eti ve muz için hazır etiketli veri setlerini hazırlamak.','Veri kaynaklarının, sensörlerin ve etiketlerin incelenmesi; mevcut numune/parti bilgilerine göre eğitim/test ayrımı.'),
('3','RF ve SVM modellerini karşılaştırmak.','Her gıda için en az iki model; doğruluk, kesinlik, duyarlılık, macro-F1 ve karışıklık matrisi raporu.'),
('4','Ölçüm düzeninin tekrarlanabilirliğini değerlendirmek.','Farklı numunelerde aynı ölçüm protokolünün uygulanması; sıcaklık ve nemin her kayıtta bulunması.'),
('5','Kullanılabilir bir prototip ve rapor hazırlamak.','Dana eti/muz seçimiyle ilgili modelin çalışması; veri, model ve deney sonuçlarının düzenli arşivlenmesi.')
],[.8,7,9.6])
h('5 Yöntem'); h('5.1 Tasarım ve uygulama adımları',2)
p('Deney tasarımı: Ön denemelerle numune miktarını, kabın hacmini ve bekleme süresini belirleyeceğim. Dana eti ve muz için sınıfları danışmanımla ayrı ayrı tanımlayacağım. Ölçüm ve temizleme adımlarını her deneyde aynı şekilde uygulayacağım.')
p('Donanım kurulumu: Gaz sensörlerinin analog çıkışlarını STM32’nin ADC girişlerinden okuyacağım. BME280’i I²C ile bağlayacağım. Ölçümleri UART ve USB-TTL üzerinden bilgisayara aktaracağım. Deneyden önce sensörlerin ısınmasını bekleyip boş kapla başlangıç ölçümü alacağım.')
p('Veri temini: Model eğitimi ve testlerinde dana eti ve muz için hazır veri setlerini kullanacağım. Kaynakları, sensör kanallarını, etiketleri ve mevcut ortam bilgilerini inceleyerek verileri ayrı ayrı hazırlayacağım.')
p('İşleme ve modelleme: Python ile veriyi hazırlayıp sensör eğrilerinden ortalama ve değişim gibi özellikler çıkaracağım. RF ve SVM modellerini her gıda için ayrı eğiteceğim.')
p('Bütünleştirme: Kullanıcının dana eti veya muz seçebileceği bir arayüz hazırlamayı planlıyorum. Seçime göre ilgili model açılacak. Sınıflandırma bilgisayarda yapılacak; STM32 sensörleri okuyup veriyi aktaracak.')

# 7 - Materials and validation.
page(); h('5.2 Kullanılacak malzemeler ve araçlar',2)
table(['Malzeme veya araç','Özellik ve miktar','Kullanım amacı'],[
('STM32 Nucleo-F302R8','1 geliştirme kartı','Sensörlerin okunması ve bilgisayara aktarım.'),
('MQ3, MQ4, MQ5, MQ135, MQ137','Her modelden 1 adet','Gıdanın uçucu bileşiklerine ait çoklu tepki örüntüsünü ölçmek.'),
('BME280','1 adet','Sıcaklık, bağıl nem ve basıncı kaydetmek; ortamı aktif olarak kontrol etmez.'),
('USB-TTL, besleme ve bağlantı elemanları','1 adaptör; uygun güç kaynağı, dirençler ve kablolar','3,3 V lojik haberleşme, ADC giriş uyarlaması ve kararlı besleme.'),
('Numune ve ölçüm düzeneği','Dana eti ve muz; standart kaplar, terazi ve temizleme düzeni','Numune miktarı, hazne ve ölçüm koşullarını tekrarlanabilir tutmak.'),
('Bilgisayar ve Python araçları','1 bilgisayar; pandas, NumPy, scikit-learn, pySerial','Veri kaydı, ön işleme, eğitim, sınıflandırma ve sonuç gösterimi.'),
('Veri setleri','Dana eti ve muz için ayrı hazır veri setleri','Hazır veri setleriyle model eğitimi, test ve yöntem karşılaştırması.')
],[5,5,7.4])
h('5.3 Deney ve doğrulama planı',2)
p('Deneylerde gıda türü ve bekleme süresiyle birlikte sensörlerin nasıl değiştiğini inceleyeceğim. Numune miktarını, kap hacmini ve ölçüm süresini aynı tutmaya çalışacağım. Gıdanın saklandığı koşulları ve ölçüm anındaki sıcaklık ile nemi ayrı kaydedeceğim. BME280’i gaz sensörlerinin ısıtıcısından doğrudan etkilenmeyecek şekilde yerleştireceğim.')
p('Dana eti için taze, orta tazelikte ve bozulmuş gibi sınıfların hangi ölçüte dayanacağını danışmanımla belirleyeceğim. Mikrobiyolojik analiz imkânı olmazsa etiketlerin bu sınırını açıklayacağım. Muzda ham, olgun ve aşırı olgun sınıfları üzerinden ilerlemeyi düşünüyorum. Yalnız geçen süreye veya tek fotoğrafa bakarak etin güvenle tüketilebileceğini söylemeyeceğim.')
p('Hazır veri setlerinde numune/parti bilgisi varsa kayıtları bu gruplara göre ayıracağım. Modeli eğitimde kullanılmayan test verileriyle değerlendireceğim. Grup bilgisi yoksa bu sınırlılığı raporlayacağım. Veriyi ölçekleme ve özellik seçme işlemlerini eğitim verisiyle yapacağım. Sonuçlarda doğrulukla birlikte hangi sınıfların karıştırıldığını da göstereceğim.')
h('5.4 Beklenen çıktılar',2)
p('Proje sonunda çalışan bir sensör düzeneği, işlenmiş hazır veri setleri ve bilgisayarda çalışan bir sınıflandırma arayüzü hazırlamayı hedefliyorum. RF ve SVM sonuçlarını veri kaynakları ve test koşullarıyla birlikte raporlayacağım.')

# 8 - Management.
page(); h('6 Proje yönetimi ve iş zaman çizelgesi')
p('Planlanan başlangıç tarihi: Ekim 2026')
p('Planlanan bitiş tarihi: Ocak 2027')
h('6.1 İş paketleri ve görev dağılımı',2)
table(['No','İş paketi','Sorumlu kişi','Beklenen çıktı'],[
('İP 1','Deney planı ve donanım kurulumu; literatür bulgularının tasarıma aktarılması.','Kemal BARAN; danışman rehberliği: Dr. Öğr. Üyesi Yağmur ÖLMEZ','Standart ölçüm protokolü, bağlantıları doğrulanmış veri toplama sistemi.'),
('İP 2','Dana eti ve muz için hazır veri setlerinin temin edilmesi ve incelenmesi.','Kemal BARAN','Kaynakları, sensörleri ve etiketleri incelenmiş hazır veri setleri.'),
('İP 3','Ön işleme, özellik çıkarma ve veri bölümlerinin hazırlanması.','Kemal BARAN','Tekrarlanabilir işleme akışı; numune bazlı eğitim/test ayrımı.'),
('İP 4','RF/SVM eğitimi ve kullanıcı seçimiyle bütünleştirme.','Kemal BARAN','Gıda türüne özel modeller ve RF/SVM sonuçlarının karşılaştırılması.'),
('İP 5','Bağımsız doğrulama, sistem testleri ve raporlama.','Kemal BARAN; danışman değerlendirmesi','Sonuç tabloları, çalışan prototip ve nihai rapor.')
],[1.1,6,4.6,5.7])
h('6.2 İş zaman çizelgesi',2)
table(['İş paketi','Dönem 1','Dönem 2','Dönem 3','Dönem 4'],[
('Tarih veya hafta','Ekim 2026','Kasım 2026','Aralık 2026','Ocak 2027'),
('İP 1','X','','',''),('İP 2','','X','',''),('İP 3','','X','X',''),('İP 4','','','X',''),('İP 5','','','','X')
],[3.4,3.5,3.5,3.5,3.5])
p('Ekim ayında düzenek ve deney planını hazırlamayı, Kasım ayında hazır veri setlerini hazırlamayı, Aralık ayında modelleri geliştirmeyi ve Ocak ayında testlerle raporu tamamlamayı planlıyorum. Ön denemelerde karşılaştığım sorunlara göre ölçüm ayrıntılarını danışmanımla güncelleyeceğim.')

# 9 - Risks and explicitly requested alternative.
page(); h('6.3 Riskler ve alternatif plan',2)
table(['Olası risk','Projeye etkisi','Önlem veya alternatif çözüm'],[
('Sıcaklık/nem değişimi ve sensör sürüklenmesi','Gıda değişimi yerine ortam farkının öğrenilmesi.','BME280 kaydı, kararlı besleme, ön ısıtma, başlangıç referansı ve aynı ölçüm protokolü; koşul dışı ölçümlerin işaretlenmesi.'),
('Yetersiz bağımsız numune veya sınıf dengesizliği','Yanıltıcı yüksek başarı, yeni numunelerde düşük performans.','Farklı numune/partilerden kayıt; grup temelli ayrım; sınıf bazlı metrikler. Satır çoğaltma bağımsız deney sayılmaz.'),
('Tazelik etiketlerinin belirsiz olması','Modelin yanlış hedefle eğitilmesi.','Hazır veri setlerinin etiket tanımlarının ve referans ölçütlerinin incelenmesi; belirsiz örneklerin ayrı tutulması.'),
('Seri bağlantıda veri kaybı','Eksik veya hatalı ölçüm kayıtları.','Bağlantıyı kontrol etmek; zaman damgası ve eksik kayıt denetimi kullanmak.'),
('Gaz sensörlerinin sınıfları yeterince ayıramaması','Beklenen sınıflandırma başarısına ulaşılamaması.','Veri setinin sensör kanallarını, etiketlerini ve özelliklerini gözden geçirmek; gerekirse uygun başka hazır veri setlerini değerlendirmek.'),
('Hazır veri ile cihaz ölçümlerinin uyuşmaması','Modelin kendi cihazımda düşük başarı vermesi.','Sensör, birim ve koşulları karşılaştırmak; uyumsuz kanalları doğrudan kullanmamak. Hazır verideki başarıyı cihaz başarısı olarak sunmamak.')
],[4,4.4,9])
h('ATİ V2 Alternatif plan olarak görüntü işleme',2)
p('ATİ V1 tamamlandıktan sonra, alternatif bir geliştirme aşaması olarak ATİ V2’yi değerlendirmeyi planlıyorum. Görüntü işleme bu ikinci sürümün konusu olacak. V2’de OV2640 kameralı ESP32-CAM ile dana eti ve muz görüntülerini alabilirim. Fotoğrafları Wi-Fi üzerinden bilgisayara aktarıp Python ve OpenCV ile işleyebilirim. Kamerayı sabit bir konumda kullanarak ışık, arka plan ve mesafe farklarını azaltmaya çalışacağım.')
p('Muzda sararma ve kahverengi lekeleri, dana etinde yüzey rengi ve doku değişimini inceleyeceğim. Bu özellikleri RF veya SVM ile değerlendirebilirim. Aynı numuneden aldığım gaz ve görüntü kayıtlarını eşleştirerek kameranın sonuca katkısını ölçmek istiyorum. Chen ve arkadaşlarının muz çalışması bu yaklaşım için örnek oluşturuyor.')
p('ATİ V2, V1’de kurduğum STM32 tabanlı gaz ölçüm düzenine kamera eklenmesiyle geliştirilebilir. V1’in tamamlanması için kamera veya görüntü modeli gerekmiyor. Ancak görüntüdeki değişimlerin, özellikle dana etinde, tek başına mikrobiyolojik güvenlik kanıtı olmadığını dikkate alacağım.')
p('Başvuru sahibi veya grup temsilcisi imzası: ................................................',size=11)
p('Danışman imzası: ...................................................................................',size=11)

h('Yapay zekâ kullanım açıklaması',2)
p('Bu formu hazırlarken kaynak araştırması, fikir geliştirme ve metni düzenleme için ChatGPT’den destek aldım. Literatür sonuçlarını kaynakçada belirttim. Kendi projemle ilgili yazdıklarım uygulama planımdır; henüz deney sonucum bulunmuyor.',size=10)

# 5 - References, full metadata and DOI.
page(); h('Kaynakça',2)
refs=[
'[1] Anwar, H. ve Anwar, T. (2025). Quality assessment of chicken using machine learning and electronic nose. Sensing and Bio-Sensing Research, 47, 100739. https://doi.org/10.1016/j.sbsr.2025.100739',
'[2] Xiong, Y., Li, Y., Wang, C., Shi, H., Wang, S., Yong, C., Gong, Y., Zhang, W. ve Zou, X. (2023). Non-Destructive Detection of Chicken Freshness Based on Electronic Nose Technology and Transfer Learning. Agriculture, 13(2), 496. https://doi.org/10.3390/agriculture13020496',
'[3] Chen, L.-Y., Wu, C.-C., Chou, T.-I., Chiu, S.-W. ve Tang, K.-T. (2018). Development of a Dual MOS Electronic Nose/Camera System for Improving Fruit Ripeness Classification. Sensors, 18(10), 3256. https://doi.org/10.3390/s18103256',
'[4] Trebar, M., Žalik, A. ve Vidrih, R. (2024). Assessment of ‘Golden Delicious’ Apples Using an Electronic Nose and Machine Learning to Determine Ripening Stages. Foods, 13(16), 2530. https://doi.org/10.3390/foods13162530',
'[5] Feyzioğlu, A. ve Taşpınar, Y. S. (2023). Beef Quality Classification with Reduced E-Nose Data Features According to Beef Cut Types. Sensors, 23(4), 2222. https://doi.org/10.3390/s23042222',
'[6] Özkat, E. C. (2026). Leakage-Free Benchmarking of Electronic Noses for Beef Freshness: A Signal-Richness Criterion for Model Selection. Foods, 15(16), 2798. https://doi.org/10.3390/foods15162798',
'[7] Setyagraha, M. R. M., Nurqamaradillah, H. A., Hermawan, L. M., Pratama, N. R., Novamizanti, L. ve Wijaya, D. R. (2025). A Portable Real-Time Electronic Nose for Evaluating Seafood Freshness Using Machine Learning. IEEE Access, 13, 99583-99602. https://doi.org/10.1109/ACCESS.2025.3577128',
'[8] Grassi, S., Benedetti, S., Opizzio, M., di Nardo, E. ve Buratti, S. (2019). Meat and Fish Freshness Assessment by a Portable and Simplified Electronic Nose System (Mastersense). Sensors, 19(14), 3225. https://doi.org/10.3390/s19143225',
'[9] Grassi, S., Benedetti, S., Magnani, L., Pianezzola, A. ve Buratti, S. (2022). Seafood freshness: e-nose data for classification purposes. Food Control, 138, 108994. https://doi.org/10.1016/j.foodcont.2022.108994',
'[10] Yang, Y. ve Wei, L. (2021). Application of E-nose technology combined with artificial neural network to predict total bacterial count in milk. Journal of Dairy Science, 104(10), 10558-10565. https://doi.org/10.3168/jds.2020-19987',
'[11] Wei, G. ve diğerleri (2025). A prior knowledge boosted CNN-LSTM prediction model for oyster freshness evaluation based on an electronic nose. Journal of Food Composition and Analysis, 148, 108397. https://doi.org/10.1016/j.jfca.2025.108397',
'[12] Wijaya, D. R., Sarno, R., Zulaika, E. ve Afianti, F. (2022). Electronic nose homogeneous data sets for beef quality classification and microbial population prediction. BMC Research Notes, 15, 237. https://doi.org/10.1186/s13104-022-06126-9',
'[13] Espressif Systems. ESP32 Camera Driver (esp32-camera). Teknik dokümantasyon ve kamera sürücüsü. https://github.com/espressif/esp32-camera (Erişim: 26.10.2026).'
]
for ref in refs:
 a=p(ref,size=10); a.paragraph_format.space_after=Pt(7); a.paragraph_format.line_spacing=1.0


dest=OUT/'ATI_Proje_Oneri_Formu.docx'
doc.save(dest)
print(dest)
