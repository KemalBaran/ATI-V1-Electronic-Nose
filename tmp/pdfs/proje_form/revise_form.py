from pathlib import Path

path = Path(__file__).with_name('build_form.py')
s = path.read_text(encoding='utf-8')
s = s.replace('Malatya Turgut Özal Üniversitesi / ........................................', 'Malatya Turgut Özal Üniversitesi / Elektrik ve Elektronik Mühendisliği')
s = s.replace('Bölümü ve kurumu: ........................................ / Malatya Turgut Özal Üniversitesi', 'Bölümü ve kurumu: Elektrik ve Elektronik Mühendisliği / Malatya Turgut Özal Üniversitesi')
start = s.index('# 2 - Literature narrative.')
end = s.index('# 3 - Comparison table', start)
short = '''# 2 - Literature narrative.
page(); h('3 Literatür araştırması')
p('Elektronik burun sistemleri, gaz sensörlerinin tepkilerini makine öğrenmesiyle değerlendirerek gıda kalitesini sınıflandırmaktadır. Çalışmalardaki başarı oranları; gıda türü, veri seti, ortam koşulları ve test yöntemiyle birlikte yorumlanmalıdır.')
p('Tavukta Anwar ve Anwar [1], MQ2/3/6/7/9/135 ve DHT22 kullanmış; Random Forest ile rastgele ayrımda %100, rastgele olmayan ayrımda %69 doğruluk bildirmiştir. Xiong ve arkadaşları [2], MQ135/136/137/138 ve TGS2602 ile AlexNet modelinde %99,70, SVM ile %94,33 doğruluk elde etmiştir. Bu sonuçlar, sensör seçiminin yanında veri ayrımının da önemini göstermektedir.')
p('Muzda Chen ve arkadaşları [3], yedi TGS sensörü ve kamerayı PCA/KNN ile değerlendirmiş; yalnız sensörle %98,10, birleşik verilerle %100 doğruluk bildirmiştir. Çalışma 105 ölçümle sınırlıdır. Elmada Trebar ve arkadaşları [4], MQ3/135/136/138 ile KNN kullanmış ve dokuz yeni test ölçümünde %100 doğruluk elde etmiştir. Bu çalışmalar, görüntü ve gaz verilerinin birlikte değerlendirilmesini desteklemektedir.')
p('Dana eti çalışmalarında ANN için bildirilen %100 sonuçta mikroorganizma sayısı da model girdisidir [5]. Aynı veri ailesinde kesim temelli bağımsız test, ağaç tabanlı modelde %81 ±10 yüzde puan doğruluk vermiştir [6]. Deniz ürünlerinde XGBoost, KNN ve PLS-DA [7-9], sütte ANN [10], istiridyede CNN-LSTM [11] kullanılmıştır. Farklı görev ve deney koşullarındaki yüzdeler doğrudan karşılaştırılamaz.')
h('Önerilen projenin literatürle ilişkisi',2)
p('ATİ’de MQ3, MQ135 ve MQ137 ile gaz ölçümü, BME280 ile ortam takibi yapılacak; STM32 verileri bilgisayara aktaracaktır. Tavuk tazeliği ve muz olgunluğu için ayrı modeller kurulacaktır. Numune miktarı, sıcaklık, nem ve ölçüm süresi standartlaştırılacak; saklama ve ölçüm koşulları ayrı kaydedilecektir [8,12]. Sensörleri ve koşulları uyuşmayan veri setleri doğrudan birleştirilmeyecek; aynı numunenin kayıtları eğitim ve test arasında bölünmeyecektir. ESP32-CAM görüntüleriyle sensör verisinin katkısı karşılaştırılacaktır [3,13].')

'''
s = s[:start] + short + s[end:]
start = s.index("page(); h('İlgili çalışmaların karşılaştırılması devamı'")
end = s.index('# 5 - References', start)
s = s[:start] + "p('Açık tavuk verisi [1] ve dana veri ailesi [12], yöntem karşılaştırması için incelenecektir. Kendi verilerimizde sensör modeli, numune kimliği, etiket dayanağı, sıcaklık ve nem kaydedilecektir. Muz olgunluğu ve tavuk tazeliği ayrı hedeflerdir; görüntü sonucu tek başına mikrobiyolojik güvenlik kanıtı sayılmayacaktır.')\n\n" + s[end:]
start = s.index('# 5 - References')
end = s.index('# 6 - Aims and design.', start)
references = s[start:end]
s = s[:start] + s[end:]
insert = s.index("dest=OUT/")
s = s[:insert] + references + '\n' + s[insert:]
path.write_text(s, encoding='utf-8')
