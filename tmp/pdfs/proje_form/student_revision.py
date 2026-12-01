from pathlib import Path
import ast,re
path=Path(__file__).with_name('build_form.py')
s=path.read_text(encoding='utf-8')
texts={
'Bu projenin amacı,':'Bu projede, dana etinin tazeliğini ve muzun olgunluğunu inceleyebileceğim düşük maliyetli bir sistem geliştirmeyi amaçlıyorum. Gaz sensörlerinden aldığım ölçümleri bilgisayarda değerlendirerek gıdaların durumunu sınıflandırmayı planlıyorum. Görüntü işleme tarafında ise renk, leke ve yüzey değişimlerini inceleyip gaz ölçümlerine katkısını araştıracağım.',
'Donanım altyapısında':'Sensörleri STM32 Nucleo-F302R8 kartıyla okuyacağım. MQ3, MQ135 ve MQ137 gaz sensörlerini, BME280’i ise ortam bilgilerini kaydetmek için kullanacağım. Verileri bilgisayara aktarıp Python ortamında işleyeceğim. Random Forest ve SVM modellerini karşılaştıracağım. Kullanıcı dana eti veya muz seçtiğinde, seçilen gıdaya ait model çalışacak.',
'İlk uygulama kapsamı':'Dana eti ve muz için ayrı veri setleri hazırlamayı düşünüyorum. Çünkü ette tazelik, muzda ise olgunluk durumunu inceleyeceğim. Görüntü toplamak için ilk önerideki OV7670 seçeneğinin yanında ESP32-CAM’i alternatif olarak değerlendireceğim. Ekim ayında düzenek kurulumuna, Kasım ayında veri toplamaya, Aralık ayında model geliştirmeye ve Ocak ayında testlerle raporlamaya odaklanmayı planlıyorum.',
'Elektronik burun sistemleri,':'Literatürü incelerken gaz sensörleriyle et, meyve ve deniz ürünlerinin durumunu araştıran çalışmalar gördüm. Araştırmacılar, farklı sensörlerden gelen ölçümleri makine öğrenmesiyle değerlendirmiş. Ben de bu çalışmaların hangi verileri kullandığına, nasıl test edildiğine ve kendi projemde nelerden yararlanabileceğime baktım.',
'Tavukta Anwar':'Anwar ve Anwar, tavukta MQ serisi gaz sensörleriyle Random Forest ve SVM modellerini denemiş. Veriyi eğitim ve teste ayırma şekli değişince başarılarının da belirgin şekilde değiştiğini görmüşler. Xiong ve arkadaşları ise tavuk sensör verilerini görüntü biçiminde temsil ederek AlexNet kullanmış. Kendi projemde dana eti kullanacağım; bu çalışmaların özellikle veri toplama ve test yöntemlerinden yararlanabilirim.',
'Muzda Chen':'Chen ve arkadaşları muzda gaz sensörlerini kamerayla birlikte kullanmış. KNN modeliyle yaptıkları değerlendirmede, görüntünün sensör verisine katkı sağladığını göstermişler. Trebar ve arkadaşları da elma olgunluğunu MQ sensörleri ve KNN ile incelemiş. Bu örnekler, muzda renk ve leke değişimini gaz verisiyle birlikte değerlendirme fikrime destek oluyor.',
'Dana eti çalışmalarında':'Dana eti tarafında Feyzioğlu ve Taşpınar, açık veri kullanarak yapay sinir ağları ve farklı modelleri karşılaştırmış. Ancak yüksek başarı bildirdikleri modelde mikroorganizma sayısı da girdi olarak bulunuyor. Özkat ise aynı veri ailesini daha bağımsız bir test düzeniyle değerlendirmiş ve sonucun değiştiğini göstermiş. Buradan, yalnız başarı yüzdesine bakmamam gerektiğini anladım. Modelin hangi bilgileri kullandığına ve yeni numunelerle test edilip edilmediğine de dikkat edeceğim.',
'ATİ’de MQ3':'Kendi projemde dana eti ve muz için ayrı modeller kurmayı planlıyorum. Numune miktarını, saklama şeklini ve ölçüm süresini önceden belirleyeceğim. Sıcaklık ve nemi de her ölçümde kaydedeceğim. Sensörleri veya koşulları uyuşmayan verileri doğrudan birleştirmeyeceğim. Aynı numuneden aldığım benzer kayıtları eğitim ve test arasında dağıtmak yerine bir arada tutacağım.',
'Not: Buradaki':'Tablodaki başarılar ilgili araştırmacıların sonuçlarıdır; benim sistemimin başarısını göstermiyor. Kendi sonuçlarımı farklı numunelerle yapacağım testlerden sonra değerlendireceğim.',
'Açık tavuk verisi':'Hazır dana eti verilerini yöntem denemeleri için inceleyeceğim. Tavuk çalışmalarını da ölçüm ve test düzeni açısından örnek alabilirim; ancak tavuk verisini dana eti verisi gibi kullanmayacağım. Deniz ürünleri ve süt çalışmalarında farklı modeller denenmiş olması da her gıda için aynı yöntemin en iyi sonucu vermeyebileceğini gösteriyor.',
'Projenin temel amacı,':'Amacım, dana eti ve muzdan aldığım ölçümleri kullanarak çalışan bir prototip hazırlamak. Dana etinde tazelik durumunu, muzda olgunluğu ayrı ayrı değerlendireceğim. Sonuçları yalnız gözle yorumlamak yerine, ölçüm koşulları belli olan veriler üzerinden karşılaştırmak istiyorum.',
'1. Deney tasarımı:':'Deney tasarımı: Ön denemelerle numune miktarını, kabın hacmini ve bekleme süresini belirleyeceğim. Dana eti ve muz için sınıfları danışmanımla ayrı ayrı tanımlayacağım. Ölçüm ve temizleme adımlarını her deneyde aynı şekilde uygulayacağım.',
'2. Donanım kurulumu:':'Donanım kurulumu: Gaz sensörlerinin analog çıkışlarını STM32’nin ADC girişlerinden okuyacağım. BME280’i I²C ile bağlayacağım. Ölçümleri UART ve USB-TTL üzerinden bilgisayara aktaracağım. Deneyden önce sensörlerin ısınmasını bekleyip boş kapla başlangıç ölçümü alacağım.',
'3. Veri toplama:':'Veri toplama: Farklı dana eti ve muz numunelerinden ölçüm alacağım. Görüntü kullanırsam ışığı, açıyı ve mesafeyi sabit tutacağım. Fotoğrafları ve gaz kayıtlarını aynı numune kimliği ve ölçüm zamanıyla eşleştireceğim.',
'4. İşleme ve modelleme:':'İşleme ve modelleme: Python ile veriyi hazırlayıp sensör eğrilerinden ortalama ve değişim gibi özellikler çıkaracağım. Görüntülerde renk, leke ve doku özelliklerini inceleyeceğim. RF ve SVM modellerini her gıda için ayrı eğiteceğim.',
'5. Bütünleştirme:':'Bütünleştirme: Kullanıcının dana eti veya muz seçebileceği bir arayüz hazırlamayı planlıyorum. Seçime göre ilgili model açılacak. Sınıflandırma bilgisayarda yapılacak; STM32 sensörleri okuyup veriyi aktaracak.',
'Araştırma deneysel':'Deneylerde gıda türü ve bekleme süresiyle birlikte sensörlerin nasıl değiştiğini inceleyeceğim. Numune miktarını, kap hacmini ve ölçüm süresini aynı tutmaya çalışacağım. Gıdanın saklandığı koşulları ve ölçüm anındaki sıcaklık ile nemi ayrı kaydedeceğim. BME280’i gaz sensörlerinin ısıtıcısından doğrudan etkilenmeyecek şekilde yerleştireceğim.',
'Tavukta taze':'Dana eti için taze, orta tazelikte ve bozulmuş gibi sınıfların hangi ölçüte dayanacağını danışmanımla belirleyeceğim. Mikrobiyolojik analiz imkânı olmazsa etiketlerin bu sınırını açıklayacağım. Muzda ham, olgun ve aşırı olgun sınıfları üzerinden ilerlemeyi düşünüyorum. Yalnız geçen süreye veya tek fotoğrafa bakarak etin güvenle tüketilebileceğini söylemeyeceğim.',
'Aynı numunenin ardışık':'Aynı numuneden aldığım kayıtları aynı veri grubunda tutacağım. Modeli farklı numunelerle test ederek yeni ölçümlerde nasıl çalıştığına bakacağım. Veriyi ölçekleme ve özellik seçme işlemlerini eğitim verisiyle yapacağım. Sonuçlarda doğrulukla birlikte hangi sınıfların karıştırıldığını da göstereceğim.',
'Çalışan elektronik burun':'Proje sonunda çalışan bir sensör düzeneği, dana eti ve muz için ayrı veri setleri ve bilgisayarda çalışan bir sınıflandırma arayüzü hazırlamayı hedefliyorum. RF ve SVM sonuçlarını karşılaştırıp deney koşullarıyla birlikte raporlayacağım. Görüntü işleme kısmını tamamlayabilirsem yalnız sensör ve sensörle görüntünün birlikte kullanıldığı sonuçları da karşılaştıracağım.',
'Ekim ayında düzenek':'Ekim ayında düzenek ve deney planını hazırlamayı, Kasım ayında veri toplamayı, Aralık ayında modelleri geliştirmeyi ve Ocak ayında testlerle raporu tamamlamayı planlıyorum. Ön denemelerde karşılaştığım sorunlara göre ölçüm ayrıntılarını danışmanımla güncelleyeceğim.',
'Alternatif yaklaşımda':'Alternatif olarak OV2640 kameralı ESP32-CAM ile dana eti ve muz görüntülerini almayı planlıyorum. Fotoğrafları Wi-Fi üzerinden bilgisayara aktarıp Python ve OpenCV ile işleyeceğim. Kamerayı sabit bir konumda kullanarak ışık, arka plan ve mesafe farklarını azaltmaya çalışacağım.',
'Muzda renk dağılımı':'Muzda sararma ve kahverengi lekeleri, dana etinde yüzey rengi ve doku değişimini inceleyeceğim. Bu özellikleri RF veya SVM ile değerlendirebilirim. Aynı numuneden aldığım gaz ve görüntü kayıtlarını eşleştirerek kameranın sonuca katkısını ölçmek istiyorum. Chen ve arkadaşlarının muz çalışması bu yaklaşım için örnek oluşturuyor.',
'Bu alternatif,':'ESP32-CAM seçeneği, STM32 ile kurduğum gaz ölçüm düzenine görüntü eklememi kolaylaştırabilir. Ancak görüntüdeki değişimlerin, özellikle dana etinde, tek başına mikrobiyolojik güvenlik kanıtı olmadığını dikkate alacağım.',
'Bu proje öneri formunun hazırlanmasında':'Bu formu hazırlarken kaynak araştırması, fikir geliştirme ve metni düzenleme için ChatGPT’den destek aldım. Literatür sonuçlarını kaynakçada belirttim. Kendi projemle ilgili yazdıklarım uygulama planımdır; henüz deney sonucum bulunmuyor.'
}
lines=[]
for line in s.splitlines():
 if line.startswith('p('):
  node=ast.parse(line).body[0].value
  txt=ast.literal_eval(node.args[0]); found=[key for key in texts if txt.startswith(key)]
  if found:txt=texts[max(found,key=len)]
  txt=re.sub(r'\s*\[\d+(?:[,–-]\d+)*\]','',txt)
  extra=''
  if len(node.args)>1:extra+=','+repr(ast.literal_eval(node.args[1]))
  for kw in node.keywords:extra+=','+kw.arg+'='+repr(ast.literal_eval(kw.value))
  line='p('+repr(txt)+extra+')'
 lines.append(line)
s='\n'.join(lines)+'\n'
# Only project scope changes; literature study species stay as published.
start=s.index('# 6 - Aims and design.');end=s.index('# 5 - References')
scope=s[start:end]
scope=scope.replace('Tavuk ve muz','Dana eti ve muz').replace('tavuk ve muz','dana eti ve muz').replace('Tavuk/muz','Dana eti/muz')
scope=re.sub(r'\s*\[\d+(?:[,–-]\d+)*\]','',scope)
s=s[:start]+scope+s[end:]
s=s.replace('Tavuk modeli, açık veri incelemesi ve numune/grup temelli test tasarımı.','Veri toplama ve numune bazlı test düzenine örnek.')
for i in range(1,7):s=s.replace("('["+str(i)+'] ',"('")
path.write_text(s,encoding='utf-8')
