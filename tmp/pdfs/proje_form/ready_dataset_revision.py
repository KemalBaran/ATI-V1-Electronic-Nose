from pathlib import Path
from docx import Document
import shutil

root = Path(__file__).resolve().parents[3]
path = root/'output/pdf/ATI_Proje_Oneri_Formu.docx'
backup = root/'tmp/pdfs/proje_form/before_ready_dataset'
backup.mkdir(exist_ok=True)
for ext in ('docx', 'pdf'):
    f = path.with_suffix('.'+ext)
    shutil.copy2(f, backup/f.name)

replacements = {
'MQ3, MQ135 ve MQ137': 'MQ3, MQ4, MQ5, MQ135 ve MQ137',
'MQ3, MQ135, MQ137': 'MQ3, MQ4, MQ5, MQ135, MQ137',
'Üç MQ kanalı': 'Beş MQ kanalı',
'Dana eti ve muzdan gaz sensörü ve ortam verilerinin toplanması.': 'Dana eti ve muz için hazır veri setlerinin temin edilmesi ve incelenmesi.',
'Numune kimliği, koşulları ve etiketleri kayıtlı iki veri seti.': 'Kaynakları, sensörleri ve etiketleri incelenmiş hazır veri setleri.',
'Kasım ayında veri toplamaya': 'Kasım ayında hazır veri setlerini incelemeye',
'Kasım ayında veri toplamayı': 'Kasım ayında hazır veri setlerini hazırlamayı',
'Dana eti ve muz için ayrı veri setleri hazırlamayı düşünüyorum.': 'Dana eti ve muz için hazır veri setlerini ayrı ayrı kullanmayı planlıyorum.',
'Dana eti ve muz için ayrı etiketli veri setleri oluşturmak.': 'Dana eti ve muz için hazır etiketli veri setlerini hazırlamak.',
'Her kayıtta gıda, numune/parti kimliği, ölçüm koşulları ve etiket dayanağının bulunması; bağımsız test numunelerinin ayrılması.': 'Veri kaynaklarının, sensörlerin ve etiketlerin incelenmesi; mevcut numune/parti bilgilerine göre eğitim/test ayrımı.',
'Veri toplama: Farklı dana eti ve muz numunelerinden ölçüm alacağım. Gaz sensörü ve ortam kayıtlarını numune kimliği ve ölçüm zamanıyla saklayacağım.': 'Veri temini: Model eğitimi ve testlerinde dana eti ve muz için hazır veri setlerini kullanacağım. Kaynakları, sensör kanallarını, etiketleri ve mevcut ortam bilgilerini inceleyerek verileri ayrı ayrı hazırlayacağım.',
'Hazır dana eti verilerini yöntem denemeleri için inceleyeceğim.': 'Hazır dana eti verilerini model eğitimi ve testlerinde kullanacağım.',
'Kendi cihaz verisiyle eğitim/doğrulama; literatür verisiyle yöntem karşılaştırması.': 'Hazır veri setleriyle model eğitimi, test ve yöntem karşılaştırması.',
'Ayrı dana eti ve muz kayıtları; uygun açık kaynaklar': 'Dana eti ve muz için ayrı hazır veri setleri',
'Amacım, dana eti ve muzdan aldığım ölçümleri kullanarak çalışan bir prototip hazırlamak.': 'Amacım, hazır dana eti ve muz veri setleriyle modeller geliştirerek çalışan bir prototip hazırlamak.',
'Gaz sensörlerinden aldığım ölçümleri bilgisayarda değerlendirerek gıdaların durumunu sınıflandırmayı planlıyorum.': 'Hazır veri setlerindeki gaz sensörü ölçümleriyle modeller eğiterek gıdaların durumunu sınıflandırmayı planlıyorum.',
'Kendi projemde dana eti ve muz için ayrı modeller kurmayı planlıyorum. Numune miktarını, saklama şeklini ve ölçüm süresini önceden belirleyeceğim. Sıcaklık ve nemi de her ölçümde kaydedeceğim. Sensörleri veya koşulları uyuşmayan verileri doğrudan birleştirmeyeceğim. Aynı numuneden aldığım benzer kayıtları eğitim ve test arasında dağıtmak yerine bir arada tutacağım.': 'Kendi projemde hazır dana eti ve muz veri setleriyle ayrı modeller kurmayı planlıyorum. Veri setlerinin sensörlerini, ölçüm koşullarını ve etiketlerini inceleyeceğim. Sensörleri veya koşulları uyuşmayan verileri doğrudan birleştirmeyeceğim. Numune bilgisi varsa aynı numuneye ait kayıtları eğitim ve test arasında dağıtmayacağım.',
'Aynı numuneden aldığım kayıtları aynı veri grubunda tutacağım. Modeli farklı numunelerle test ederek yeni ölçümlerde nasıl çalıştığına bakacağım.': 'Hazır veri setlerinde numune/parti bilgisi varsa kayıtları bu gruplara göre ayıracağım. Modeli eğitimde kullanılmayan test verileriyle değerlendireceğim. Grup bilgisi yoksa bu sınırlılığı raporlayacağım.',
'Kendi sonuçlarımı farklı numunelerle yapacağım testlerden sonra değerlendireceğim.': 'Kendi sonuçlarımı hazır veri setlerinde ayırdığım test verileri üzerinden değerlendireceğim.',
'Proje sonunda çalışan bir sensör düzeneği, dana eti ve muz için ayrı veri setleri ve bilgisayarda çalışan bir sınıflandırma arayüzü hazırlamayı hedefliyorum. RF ve SVM sonuçlarını karşılaştırıp deney koşullarıyla birlikte raporlayacağım.': 'Proje sonunda çalışan bir sensör düzeneği, işlenmiş hazır veri setleri ve bilgisayarda çalışan bir sınıflandırma arayüzü hazırlamayı hedefliyorum. RF ve SVM sonuçlarını veri kaynakları ve test koşullarıyla birlikte raporlayacağım.',
'Etiket kriterlerinin danışmanla tanımlanması; uygun referans analizleri, belirsiz örneklerin ayrı tutulması.': 'Hazır veri setlerinin etiket tanımlarının ve referans ölçütlerinin incelenmesi; belirsiz örneklerin ayrı tutulması.',
'Ölçüm protokolünü, sensör tepkilerini ve özellikleri gözden geçirmek; gerekirse yeni numunelerle veri toplamak.': 'Veri setinin sensör kanallarını, etiketlerini ve özelliklerini gözden geçirmek; gerekirse uygun başka hazır veri setlerini değerlendirmek.',
'Sensör, birim ve koşulları kontrol etmek; kendi cihazımla toplanan verilerle modeli değerlendirmek.': 'Sensör, birim ve koşulları karşılaştırmak; uyumsuz kanalları doğrudan kullanmamak. Hazır verideki başarıyı cihaz başarısı olarak sunmamak.',
}

doc = Document(path)
paragraphs = list(doc.paragraphs)
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            paragraphs.extend(cell.paragraphs)
count = 0
for p in paragraphs:
    old = p.text
    new = old
    for a,b in replacements.items():
        new = new.replace(a,b)
    if new != old:
        p.runs[0].text = new
        for run in p.runs[1:]: run.text = ''
        count += 1
doc.save(path)
source = Path(__file__).with_name('build_form.py')
text = source.read_text(encoding='utf-8')
for a,b in replacements.items(): text = text.replace(a,b)
source.write_text(text, encoding='utf-8')
print('Updated paragraphs:',count)
