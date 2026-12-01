from pathlib import Path
import ast
path=Path(__file__).with_name('build_report.py')
s=path.read_text(encoding='utf-8')
mapping={
'Hocamızın ortam':'Hazır veriyle eğittiğim modele sensörden yeni ölçüm vereceğim için ortam koşullarının uyumu önemli. Veri setinde kullanılan numune miktarını, kabı, bekleme süresini, sıcaklığı ve nemi inceleyeceğim. Canlı ölçüm düzenimi bu koşullara mümkün olduğunca uygun kuracağım. Yeni bir eğitim veri seti toplamayacağım; sensörleri modelin kullanacağı anlık ölçümleri almak için çalıştıracağım. Ortam farklıysa hazır verideki başarının kendi cihazımda aynı olacağını varsaymayacağım.',
'Dana eti için kullanacağım sınıfların':'Dana eti ve muz için hazır veri setindeki sınıfların nasıl belirlendiğini inceleyeceğim. Modelin çıktısını bu etiketlere göre yorumlayacağım; kendi başıma yeni bir etiketleme deneyi yapmayacağım. Etiketler yalnız süre veya gözleme dayanıyorsa bu sınırı belirteceğim. Dana etinde tazelik ile muzda olgunluk farklı hedefler olduğu için aynı sınıfları iki gıdaya uygulamayacağım.',
'İki veri setinde sütun':'Hazır veri setindeki özelliklerle canlı sensör ölçümleri aynı anlama gelmeli. Ham ADC, direnç oranı ve gaz konsantrasyonu birbirinin yerine kullanılamaz. Sensör kanallarını, birimleri ve gerekli kalibrasyonu kontrol edeceğim. Python’da canlı ölçümlere eğitimdeki ön işleme adımlarını uygulayacağım. Özelliklerin adı ve sırası da aynı olacak. Yalnız sütun adlarını değiştirerek uyum sağlandığını kabul etmeyeceğim.',
'Literatürden çıkardığım':'ATİ V1’de dana eti tazeliği ve muz olgunluğu için uygun hazır veri setleriyle ayrı modeller kullanmayı planlıyorum. Kullanıcı hangi gıdayı seçerse ilgili model çalışacak. Dana eti için açık gaz sensörü verileri bulunuyor. Muz için bulduğumuz hazır görüntü verileri gaz modeli eğitiminde kullanılamaz; uygun muz gaz veri seti henüz doğrulanmadı. Muzun V1’e eklenmesi bu veri uyumunun sağlanmasına bağlı.',
'STM32 NUCLEO-F302R8 ile':'Yeni bir eğitim veri seti toplamayacağım. Modeli hazır veri setiyle Python’da eğiteceğim. STM32 NUCLEO-F302R8 ile MQ3, MQ135 ve MQ137’den canlı ölçümler alıp BME280 ortam bilgileriyle bilgisayara aktaracağım. Python bu ölçümleri hazırlayıp eğitilmiş modele verecek. Model de seçilen gıdanın durumunu tahmin edecek. Sensörden alınan canlı ölçüm, hazır veriyle yapılan eğitimden ayrı bir aşama olacak.',
'İlk olarak RF':'RF ve SVM modellerini hazır verinin eğitim bölümünde karşılaştıracağım. Ölçekleme ve özellik seçimini burada yapıp canlı kullanımda aynı dönüşümleri uygulayacağım. Modelin beklediği bir sensör veya özellik cihazda yoksa rastgele değerle doldurmayacağım. Ortak ve uygun özelliklerle yeniden eğitim yapacağım ya da donanım ve veri seçimini gözden geçireceğim.',
'Görüntü işleme için alternatifim':'ATİ V2 için alternatifim ESP32-CAM ile görüntü işleme. Chen ve arkadaşlarının muz çalışması bu fikir için örnek oluşturuyor. V2’de uygun hazır görüntü verisiyle ayrı bir model eğitip kameradan gelen görüntüleri Python ve OpenCV üzerinden değerlendirebilirim. Bu aşama, gaz sensörleriyle çalışacak V1’in ana kapsamına dâhil değil.',
'Kamera kullanırsam':'V2’de kamera ölçümlerinde ışığı, açıyı ve mesafeyi mümkün olduğunca sabit tutacağım. Hazır görüntü verisindeki koşulların kendi kameramla farklı olabileceğini dikkate alacağım. Birbirinden bağımsız görüntü ve gaz veri setlerini aynı numuneye aitmiş gibi birleştirmeyeceğim.',
'Bu tarama sonunda,':'Bu taramadan sonra planımı hazır veriyle eğitim ve sensörlerden canlı tahmin olarak netleştirdim. ATİ V1’de önceliğim, seçtiğim veri setinin sensörleriyle cihazımın ölçümlerini uyumlu hâle getirmek. RF ve SVM’yi hazır veride karşılaştırıp uygun modeli Python’da kullanacağım. Veri setindeki test başarısını cihazımın gerçek kullanım başarısıyla aynı kabul etmeyeceğim. Görüntü işlemeyi ise ATİ V2 için alternatif olarak değerlendireceğim.'
}
out=[]
for line in s.splitlines():
 if line.startswith('p('):
  node=ast.parse(line).body[0].value;txt=ast.literal_eval(node.args[0])
  for key,value in mapping.items():
   if txt.startswith(key):txt=value;break
  txt=txt.replace('veriyi nasıl toplayacağımı','hazır veriyi nasıl kullanacağımı')
  txt=txt.replace('Kendi veri setimde farklı numunelerden kayıt almam gerekiyor.','Hazır veri setini değerlendirirken farklı numunelerin eğitim ve testte ayrılmasına dikkat etmem gerekiyor.')
  txt=txt.replace('hazır dana verisini kendi ölçümlerime eklemeden önce','hazır dana verisiyle canlı tahmine geçmeden önce')
  extra=''.join(','+kw.arg+'='+repr(ast.literal_eval(kw.value)) for kw in node.keywords)
  line='p('+repr(txt)+extra+')'
 out.append(line)
s='\n'.join(out)+'\n'
s=s.replace('6 2 Veri toplama ve modelleme planı','6 2 Hazır veriyle eğitim ve canlı sensör ölçümleri')
s=s.replace('6 3 ESP32 CAM ile görüntü işleme alternatifi','6 3 ATİ V2 için görüntü işleme alternatifi')
start=s.index("h('Yapay Zekâ Kullanım Beyanı'")
end=s.index('d.save(',start)
block=s[start:end]
s=s[:start]+s[end:]
idx=s.index("page();h('Kaynakça')")
s=s[:idx]+block+'\n'+s[idx:]
path.write_text(s,encoding='utf-8')
