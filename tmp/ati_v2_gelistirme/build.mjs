import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies';
process.env.RUNTIME_NODE_MODULES=rt+'/node/node_modules';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const skill='C:/Users/kemal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1119.11507/skills/presentations';
const {finalizePresentation}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const p=await PresentationFile.importPptx(await FileBlob.load('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx'));
const original=[...p.slides.items];
const C={ink:'#173D37',green:'#257966',bg:'#F5F3ED',muted:'#51655F',light:'#E1EADF'};
function txt(s,t,x,y,w,h,size=27,color=C.ink,bold=false){const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});a.text=t;a.text.style={fontFamily:'Aptos',fontSize:size,color,bold};return a;}
function reset(s,title,notes=''){for(const a of [...s.shapes.items])a.delete();s.background.fill=C.bg;txt(s,title,72,50,1136,90,44,C.ink,true);s.speakerNotes.text=notes;return s;}
let after=original[1];
function add(title,notes=''){const s=p.slides.insert({after}).slide;after=s;return reset(s,title,notes);}
function rows(s,arr,y=166,gap=145){arr.forEach(([h,b],i)=>{txt(s,h,72,y+i*gap,290,70,29,C.green,true);txt(s,b,390,y+i*gap,810,gap-14,28);});}
function foot(s,t){txt(s,t,72,619,1110,54,20,C.muted);}
function table(s,values,widths,y=173,h=340,size=25){const t=s.tables.add({rows:values.length,columns:values[0].length,left:72,top:y,width:1136,height:h,columnWidths:widths,values});t.borders.assign({fill:'#CCD8D0',width:1});for(let r=0;r<values.length;r++){t.rows[r].height=h/values.length;for(let c=0;c<values[0].length;c++){const cell=t.getCell(r,c);cell.fill=r===0?C.ink:r%2?'#FFFFFF':C.light;cell.text.style={fontFamily:'Aptos',fontSize:size,color:r===0?'#FFFFFF':C.ink,bold:r===0};}}return t;}
const sources={anwar:'https://doi.org/10.1016/j.sbsr.2025.100739',xiong:'https://www.mdpi.com/2077-0472/13/2/496',chen:'https://www.mdpi.com/1424-8220/18/10/3256',wijaya:'https://doi.org/10.1186/s13104-022-06126-9',ozkat:'https://www.mdpi.com/2304-8158/15/16/2798',st:'https://www.st.com/resource/en/user_manual/um1724-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf',bme:'https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bme280-ds002.pdf',mq4:'https://www.winsen-sensor.com/product/mq-4.html',mq5:'https://www.winsen-sensor.com/d/files/manual/mq-5.pdf'};
const lit='Yerel kaynak: output/pdf/ATI_Literatur_Tarama_Raporu.docx. ';
// Güncel kapsam, kaynak yerleşimini korur.
p.resolve('sh/q5wjelsz').text='Dana eti tazeliği ve muz olgunluğu.\nGaz sensörleri ana çalışma, görüntü analizi V2 geliştirmesidir.';
let s=add('Literatür: tavuk tazeliği nasıl incelenmiş?',lit+sources.anwar+'\n'+sources.xiong+'\nXiong makalesinin özeti %99,70 sonucunu ResNet olarak bildirir. Eski literatür raporundaki AlexNet ifadesi bu sunumda düzeltildi. Sensör listeleri yerel literatür tablosundan alınmıştır.');
rows(s,[['Anwar ve Anwar\n2025','Amaç: düşük maliyetli tavuk kalite değerlendirmesi.\n15 günlük kayıt, RF ve SVM karşılaştırması.\nMQ2, MQ3, MQ6, MQ7, MQ9, MQ135 + DHT22.'],['Xiong ve ark.\n2023','Amaç: tavuğa zarar vermeden tazelik sınıflandırması.\n4 °C’de saklanan örneklerin gaz sinyalini görüntüye dönüştürüp transfer öğrenmesi uyguladılar.\nMQ135, MQ136, MQ137, MQ138 + TGS2602.']],165,210);
foot(s,'Gaz sinyalinden üretilen görüntü, kamerayla çekilmiş gıda fotoğrafından farklı bir veri türüdür.');
s=add('Literatür: muzda gaz ve renk birlikte',lit+sources.chen);
rows(s,[['Chen ve ark.\n2018','Amaç: muzu kesmeden dört olgunluk evresini ayırmak.\n7 günde 105 ölçüm, gaz tepkileri ve kabuk rengi.'],['Kullanılan düzenek','TGS2600, 2602, 2603, 2610, 2611, 2612 ve 2620.\nKamera ile RGB özellikleri, PCA ve KNN ile sınıflandırma.'],['ATİ’ye katkısı','Gaz verisiyle %98,10, gaz + görüntüyle %100.\nV2’de kameranın tamamlayıcı rolüne örnek oluşturuyor.']],160,145);
foot(s,'Çalışmanın kendi veri ve doğrulama koşullarıdır. ATİ prototipinin başarısını göstermez. [Chen, 2018]');
s=add('Literatür: dana verisi ve doğru test yöntemi',lit+sources.wijaya+'\n'+sources.ozkat);
rows(s,[['Wijaya ve ark.\n2022','12 dana eti kesiminden 26.640 ardışık kayıt.\n11 MQ sensörü ile kalite sınıfı ve mikrobiyal yük incelemesi.\nAna eğitim verimizin kaynağı.'],['Özkat\n2026','Aynı veri ailesinde kesim bazlı LOCO değerlendirmesi.\nGradient boosting: doğruluk %81 ±10 yüzde puan, macro-F1 0,68 ±0,15.'],['Çıkardığımız ders','TVC’yi girdi yapmak ve ardışık satırları rastgele bölmek sonucu yapay yükseltebilir. Model seçimini bağımsız kesimlerle değerlendirmeliyiz.']],155,147);
foot(s,'11 kanal: MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8, MQ9.');
s=add('Literatürden aldığımız tasarım kararları',lit+sources.anwar+'\n'+sources.xiong+'\n'+sources.chen);
table(s,[['Çalışma','Bildirilen sonuç','ATİ için anlamı'],['Anwar, tavuk','RF: %100 rastgele / %69 grup ayrımı','Aynı numuneyi eğitim ve teste karıştırmamak'],['Xiong, tavuk','ResNet %99,70 / SVM %94,33','Veri temsili ve test düzeni birlikte incelenmeli'],['Chen, muz','Gaz %98,10 / gaz + kamera %100','V2’de renk bilgisi gazı tamamlayabilir']],[240,405,491],170,330,24);
txt(s,'Yayınların başarı oranları farklı gıda, örnek ve test koşullarına aittir.\nBizim modellerimiz için tek bir başarı sıralaması oluşturmaz.',72,535,1120,85,27,C.green,true);
s=add('Eğitim verisini nasıl hazırladık?','Kaynak: denemeler/ATI_Dana_Eti_Veri_Seti_Aciklama.txt; output/dana_eti_80_20/ACIKLAMA.txt; hazırverisetleri/dana_eti_taze_riskli.py; '+sources.wijaya);
rows(s,[['Dana eti','12 kesim × 2.220 zaman adımı = 26.640 satır.\nYaklaşık 29 °C deney ortamı. Satırlar bağımsız et numuneleri değildir.'],['Girdiler ve hedef','Gaz sensörü kanalları girdi olarak kullanıldı.\nMinute ve TVC girdi dışında tutuldu.\nÖnce dört kalite sınıfı, ardından taze/riskli hedefi denendi.'],['Eğitim / test','İlk karşılaştırma: 10 kesim eğitim, 2 kesim test.\n22.200 / 4.440 satır, gerçek oran %83,3 / %16,7.\nSon aşama: 12 katlı Leave-One-Cut-Out.']],155,147);
foot(s,'İlk test kesimleri: Rib_eye ve Skirt_meat. Aynı testin yeniden kullanıldığı sonuçlar keşifsel karşılaştırmadır.');
s=add('Dört sınıflı et deneyleri: sensör karşılaştırması','Kaynak: output/dana_eti_80_20/sonuc_ozeti.csv; output/dana_eti_5_sensor_karsilastirma/sonuclar.json. Aynı 10/2 kesim ayrımı.');
table(s,[['Model / sensör sayısı','Doğruluk','Macro-F1'],['Lojistik Regresyon / 3','%49,86','0,430'],['Lojistik Regresyon / 5','%71,64','0,586'],['Lojistik Regresyon / 11','%72,00','0,520'],['Extra Trees / 5','%66,98','0,451']],[620,258,258],165,335,26);
txt(s,'Beş sensörlü Lojistik Regresyon, bu karşılaştırmada\nsınıflar arasındaki dengeyi en iyi sağlayan seçenek oldu.',72,532,1120,80,29,C.green,true);
foot(s,'Macro-F1 her sınıfa eşit ağırlık verir. İki test kesimi üzerindeki bu sonuç, bağımsız donanım testi değildir.');
s=add('Eğitimden sonra neden MQ4 ve MQ5 ekledik?','Kaynak: output/dana_eti_5_sensor_karsilastirma/sonuclar.json; '+sources.mq4+'\n'+sources.mq5+'\nİlave öncelikle hazır veride özellik/sensör seçimine ilişkindir. Fiziksel montajın tamamlandığına dair kayıt bulunmadı.');
rows(s,[['Başlangıç','MQ3, MQ135 ve MQ137 ile üç kanallı model kurduk.\nMQ4 ve MQ5’i ekleyerek aynı veri ayrımında beş kanalı denedik.'],['Neden bu kanallar?','MQ4 metana, MQ5 metan ve yanıcı gazlara duyarlıdır.\nEk kanalların ortak gaz örüntüsünü ayırmaya katkısını test ettik. Tek gazdan tazelik sonucu çıkarmadık.'],['Ölçülen katkı','Lojistik Regresyon: %49,86’dan %71,64 doğruluğa.\nMacro-F1: 0,430’dan 0,586’ya.\nBu bulgu beş sensörlü donanım seçimini destekledi.']],150,150);
foot(s,'MQ136 eski V2 tasarımında yer alıyordu. Güncel beş kanallı et modelinin girdilerinde bulunmuyor.');
s=add('Taze / riskli et modelinin doğrulanmış sonuçları','Kaynak: tmp/ati_v2_gelistirme/loco_dogrulama.txt. 22 Kasım 2026 tarihinde hazırverisetleri/dana_eti_taze_riskli.py betiğinin kopyasıyla yeniden çalıştırıldı. 5 sensör, 12 kat LOCO, eşik 0,5. Model seçimi aynı LOCO sonuçlarına dayanır, iç içe doğrulama değildir.');
txt(s,'Label 1–2: TAZE     Label 3–4: RİSKLİ     5 sensör, 12 kat LOCO',72,150,1120,55,26,C.green,true);
table(s,[['Model','Doğruluk','Riskli recall','Riskli F1'],['Lojistik Regresyon','%91,3','%96,0','0,940'],['Random Forest','%92,9','%95,6','0,950'],['Hist. Gradient Boosting','%92,3','%95,5','0,946']],[480,220,236,200],225,280,25);
txt(s,'Her turda bir kesim tamamen testte tutuldu.\nRandom Forest bu değerlendirmede en yüksek riskli sınıf F1’ini verdi.',72,535,1130,80,27,C.green,true);
foot(s,'İki sınıflı bu görev, önceki dört sınıflı deneylerle doğrudan başarı artışı olarak karşılaştırılamaz.');
s=add('Neden Random Forest ile devam ediyoruz?','Kaynak: hazırverisetleri/dana_eti_taze_riskli.py ve tmp/ati_v2_gelistirme/loco_dogrulama.txt. RF 100 ağaç, min_samples_leaf=3. 837/18960 riskli kayıt kaçtı. Eşik seçimi yeni bağımsız testle doğrulanmalı.');
rows(s,[['Veriye uygunluk','Birden fazla sensörün doğrusal olmayan ilişkilerini öğrenebilir. Küçük sayıdaki tablosal gaz kanalları için uygun bir başlangıçtır.'],['Seçim gerekçesi','LOCO’da %92,9 doğruluk ve riskli sınıfta 0,950 F1.\nPython’da eğitim ve bilgisayarda canlı tahmin akışına kolayca eklenebilir.'],['Sınırı ve sonraki adım','Riskli kayıtların %4,4’ünü kaçırdı. Kesim doğruluğu %79,0–98,2 arasında değişti.\nYeni numunelerde doğrulama ve eşik değerlendirmesi gerekli.']],160,148);
foot(s,'Lojistik Regresyonun riskli recall’ı biraz daha yüksek. Seçim yalnız doğrulukla değil, F1 ve hata türleriyle yapıldı.');
s=add('Muz denemeleri: iki test, iki farklı sonuç','Kaynak: output/muz_ham_olgun_kotu/egitim_sonuclari.txt; output/muz_ham_olgun_kotu/muz_ham_olgun_kotu.py. D1-D2 HAM, D3-D4 OLGUN, D5 KÖTÜ varsayımı. Test 1 D1-D4 dışarıda gün ortalaması, D5 tek kötü gün olduğundan dışlanmış.');
txt(s,'5 günlük kayıttan 725 pencere. Ham / olgun / kötü etiketleri günlere göre varsayıldı.',72,148,1120,78,26);
table(s,[['Model','Aynı günün yeni bloğu','Yeni gün testi*'],['Lojistik Regresyon','%89,0','%26,1'],['Random Forest','%90,1','%0,0'],['Hist. Gradient Boosting','%82,6','%0,0']],[480,340,316],240,270,25);
txt(s,'Random Forest ön deneme modeli olarak kaydedildi.\nYeni muz / yeni gün için güvenilir başarı henüz gösterilemedi.',72,535,1130,76,28,C.green,true);
foot(s,'* D1–D4 günlerini sırayla dışarıda tutan testin ortalaması. Gün etiketi gerçek olgunluk doğrulaması değildir.');
s=add('Yazılım dilleri ve görev paylaşımı','Kaynak: denemeler/*.py, hazırverisetleri/*.py; output/pdf/ATI_Literatur_Tarama_Raporu.docx; özgün ATİ V2 sunumu. C/C++ gömülü katmanı önerilen uygulama mimarisidir; tamamlanmış firmware iddiası değildir.');
rows(s,[['Python\nMevcut çalışmalar','pandas / NumPy: veri hazırlama. scikit-learn: eğitim ve ölçütler. joblib: modeli kaydetme.\nNeden: deneyleri hızlı karşılaştırma ve tekrar çalıştırma.'],['C / C++\nGömülü katman','STM32’de ADC, I²C ve seri haberleşme.\nESP32-CAM’de görüntü alma ve aktarım.\nNeden: donanım çevre birimleriyle doğrudan çalışma.'],['Python + OpenCV\nV2 geliştirmesi','Bilgisayarda kamera görüntüsünü işleme ve YOLO denemeleri. İlk mimaride model bilgisayarda, STM32 ölçüm ve aktarım tarafında çalışacak.']],155,150);
// Eski temsili görsel korunur, tarihsel konumu açıklanır.
p.resolve('sh/cza94vmx').text='İlk sistem tasarımı: temsili düzenek';
p.resolve('sh/3ah8rqlg').text='İlk tasarım görseli. Güncel et modeli beş MQ kanalı kullanır.';
// Güncel sensör envanteri aynı slayt üzerinde.
reset(original[3],'Güncel sensör seti ve görevleri','Kaynak: sonuclar.json; Winsen MQ4/MQ5/MQ137 teknik sayfaları; Bosch BME280 veri sayfası. Bu liste model girdisi ile yardımcı ortam ölçümünü ayırır.');
table(original[3],[['Bileşen','Görev','Modeldeki durumu'],['MQ3','Alkol duyarlılığı','Gaz girdisi'],['MQ135 + MQ137','Geniş gaz örüntüsü + amonyak','Gaz girdileri'],['MQ4 + MQ5','Metan / yanıcı gazlara duyarlılık','Sonradan eklenen gaz girdileri'],['BME280','Sıcaklık, nem ve basınç kaydı','Ortam takibi, mevcut et modeline girdi değil']],[280,480,376],170,350,24);
foot(original[3],'BME280 gaz ölçmez ve ortamı kontrol etmez. Yeni bir girdi eklemek, o girdiyi içeren verilerle yeniden eğitim gerektirir.');
after=original[3];
s=add('Önerilen devre: ölçümden tahmine',sources.st+'\n'+sources.bme+'\nMühendislik önerisi: uygulanmış PCB veya tamamlanmış devre olarak sunulmaz.');
function box(s,t,x,y,w,h=95){const b=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:C.light,line:{fill:C.green,width:1}});txt(s,t,x+14,y+15,w-28,h-20,25,C.ink,true);return b;}
function arrow(s,x,y,w=46){s.shapes.add({geometry:'rightArrow',position:{left:x,top:y,width:w,height:24},fill:C.green,line:{fill:'none',width:0}});}
box(s,'5 MQ sensörü\nAnalog çıkışlar',72,205,230);arrow(s,315,239);
box(s,'Seviye uyarlama\nFiltre / koruma',373,205,230);arrow(s,615,239);
box(s,'STM32 F302R8\nADC ölçümü',673,205,230);arrow(s,915,239);
box(s,'Bilgisayar\nPython modeli',973,205,235);
txt(s,'BME280',72,367,280,45,30,C.green,true);txt(s,'3,3 V I²C ile STM32’ye sıcaklık, nem ve basınç bilgisi.',390,367,810,80,28);
txt(s,'Veri aktarımı',72,465,280,45,30,C.green,true);txt(s,'STM32’den seri haberleşmeyle bilgisayara. Her kayıtta sensör adı, ölçüm değeri ve zaman damgası.',390,465,810,100,28);
foot(s,'STM32 ölçer ve aktarır. Gaz modelinin ilk uygulaması bilgisayarda çalışır. Kamera V2 dalı ayrı korunur.');
s=add('Analog giriş: 5 V sinyali ADC’ye uyarlama',sources.st+'\n'+sources.mq5+'\nÖrnek mühendislik hesabı: 12 kohm üst / 18 kohm alt bölücü ile 5 V -> 3 V. Direnç toleransı, kaynak yüklenmesi ve ADC acquisition süresi kurulacak donanımda kontrol edilmelidir.');
rows(s,[['Gerilim sınırı','MQ modülünün analog çıkışı besleme seviyesine yaklaşabilir. 5 V çıkış, 3,3 V ile çalışan ADC’ye doğrudan bağlanmamalı.'],['Örnek bölücü','Üst direnç 12 kΩ, alt direnç 18 kΩ.\nVADC = VAO × 18 / (12 + 18) = 0,60 × VAO\n5,0 V giriş için 3,0 V ADC seviyesi.'],['Ölçüm kalitesi','Ortak GND, kısa analog hatlar ve uygun RC filtre.\nBölücünün sensörü yüklemesi ve ADC örnekleme süresi kontrol edilir. Gerekirse tampon devre kullanılır.']],155,147);
foot(s,'Bu değerler örnek tasarımdır. Kesin bağlantı, seçilen modül ve kartın elektrik sınırlarıyla doğrulanacaktır.');
s=add('Besleme ve elektrik aksamı',sources.st+'\n'+sources.mq4+'\n'+sources.mq5+'\nhttps://www.winsen-sensor.com/product/mq137.html\n'+sources.bme+'\nYaklaşık akım bütçesi tasarım varsayımıdır. Beş sensör için 1 W/kanal üst tahmini kullanılır, modül üreticisinin gerçek değerleriyle güncellenecektir.');
rows(s,[['5 V güç hattı','MQ ısıtıcıları için regüle harici besleme.\nÖrnek bütçe: 5 × yaklaşık 1 W = yaklaşık 5 W, yani 5 V’ta yaklaşık 1 A. Diğer yükler ayrıca eklenir.'],['3,3 V sinyal hattı','BME280 ve I²C hatları 3,3 V seviyesinde.\nMQ ısıtıcı yükü STM32’nin 3,3 V çıkışından beslenmez. Tüm ölçüm birimlerinde ortak toprak kullanılır.'],['Koruma ve yardımcılar','USB / harici güç seçimi kart kılavuzuna göre yapılır.\nFan varsa MOSFET sürücü ve endüktif yük koruması gerekir. Besleme filtreleme ve sigorta düzeni eklenir.']],155,147);
foot(s,'Isıtıcılar ortamı etkileyebilir. BME280 yerleşimi ve sensör ısınma süresi ölçüm protokolünde sabitlenmelidir.');
s=add('Hazır veriden gerçek ölçüme geçiş','Kaynak: ATI_PROJE_DEVIR_NOTU.md; output/pdf/ATI_Literatur_Tarama_Raporu.docx. Henüz tamamlanmış donanım doğrulaması bulunmadı.');
rows(s,[['Ölçüm koşulları','Numune miktarı, hazne hacmi, bekleme süresi, sıcaklık ve nem kaydedilir. Isınma, temiz hava tabanı ve ölçümler arası temizlik aynı yöntemle yapılır.'],['Veri uyumu','Modelin beklediği kanal sırası ve birimler korunur.\nHam ADC, direnç oranı ve ppm birbirinin yerine kullanılmaz. Kalibrasyon ve ön işleme eşleştirilir.'],['Doğrulama','Hazır verideki başarıdan sonra gerçek düzeneğin ölçümleri ayrı değerlendirilir. Gıda sınıfı, fiziksel numune ve ölçüm oturumu kayıt altına alınır.']],155,150);
foot(s,'BME280 bilgisi önce ortam günlüğü olarak tutulur. Gaz + görüntü birleştirmesi eşleşmiş numune verisi gerektirir.');
// V2 görüntü analizi ve nesne algılama slaytlarının içeriği aynen korunur.
reset(original[6],'Yöntem ve başarı değerlendirmesi','Kaynak: mevcut eğitim betikleri ve kayıtlı sonuçlar. Gaz ve görüntü birleşimi gelecek V2 çalışmasıdır.');
rows(original[6],[['Tamamlanan eğitim','Hazır dana verisiyle 3 / 5 / 11 sensör denemeleri.\nBeş sensörlü taze/riskli model ve 12 kat LOCO.\nMuzda gün ve zaman bloğu testleri.'],['İzlenen ölçütler','Doğruluk, sınıf bazında precision / recall, F1 ve karışıklık matrisi. Riskli sınıfı kaçırma oranı ile taze numunedeki yanlış alarm birlikte değerlendirilir.'],['V2 değerlendirmesi','Gaz, görüntü ve birleşik model karşılaştırması planlanıyor. Aynı numuneye ait ölçümler eşleştirilmeden veri birleştirilmeyecek.']],155,150);
reset(original[7],'Tamamlanan işler ve sıradaki çalışmalar','Kaynak: çalışma klasörü, mevcut model çıktıları ve kaynak V2 sunumu. 22 Kasım 2026 durum özeti.');
rows(original[7],[['Tamamlanan','Literatür ve veri seti raporları.\nDana eti model karşılaştırmaları ve sensör seçimi.\nMuz ön denemeleri, model kaydı ve V2 nesne algılama örneği.'],['Donanım aşaması','Beş MQ kanalı + BME280 düzenini kurma.\nGüç, ADC seviye uyumu, seri veri aktarımı ve kalibrasyon kontrolleri.'],['Sonraki hedef','Gerçek ölçüm doğrulaması ve hata analizi.\nMuzda bağımsız gün / numune başarısını geliştirme.\nV2’de gıda görüntüleri ve eşleşmiş gaz–görüntü analizi.']],155,150);
after=original[7];
s=add('Kaynaklar: literatür','Kaynak bağlantıları bu slaytta ve ilgili slaytların konuşmacı notlarında verilmiştir.');
const refs=[['Anwar ve Anwar (2025)','Tavuk kalitesi, elektronik burun ve makine öğrenmesi\ndoi.org/10.1016/j.sbsr.2025.100739'],['Xiong ve ark. (2023)','Tavuk tazeliği ve transfer öğrenmesi\ndoi.org/10.3390/agriculture13020496'],['Chen ve ark. (2018)','Muz olgunluğunda elektronik burun + kamera\ndoi.org/10.3390/s18103256'],['Wijaya ve ark. (2022)','Dana eti elektronik burun veri seti\ndoi.org/10.1186/s13104-022-06126-9'],['Özkat (2026)','Veri sızıntısı olmadan dana eti değerlendirmesi\ndoi.org/10.3390/foods15162798']];
refs.forEach(([h,b],i)=>{txt(s,h,72,155+i*98,345,67,25,C.green,true);txt(s,b,440,155+i*98,768,87,24);});
s=add('Kaynaklar: deney kayıtları ve donanım',Object.values(sources).join('\n'));
rows(s,[['Deney kayıtları','dana_eti_80_20 ve dana_eti_5_sensor_karsilastirma\nsonuç CSV’leri ve sınıf raporları.\nMuz: egitim_sonuclari.txt. Et LOCO: yeniden çalıştırma günlüğü.'],['Teknik belgeler','STMicroelectronics: Nucleo-64 UM1724.\nWinsen: MQ4, MQ5, MQ137 teknik belgeleri.\nBosch Sensortec: BME280 veri sayfası.'],['Sunum temeli','21 Ekim 2026 tarihli ATİ V2 sunumu.\nV2 kamera ve YOLO slaytları korunmuştur.\nİlk tasarım görseli temsili ve tarihsel olarak işaretlenmiştir.']],155,150);
// Tüm sayfa numaralarını son sıraya uyarla.
for(let i=1;i<p.slides.items.length;i++){const sl=p.slides.items[i];let n=false;for(const sh of sl.shapes.items){if(/^\d{2}$/.test(sh.text?.toString?.()??'')){sh.text=String(i+1).padStart(2,'0');n=true;}}if(!n)txt(sl,String(i+1).padStart(2,'0'),1160,675,60,30,18,C.muted);}
const build=path.resolve('tmp/ati_v2_gelistirme');
await fs.writeFile(path.join(build,'contents.ndjson'),(await p.inspect({kind:'slide,textbox,table',maxChars:1000000})).ndjson);
for(let i=0;i<p.slides.items.length;i++){const b=await p.slides.items[i].export({format:'png',scale:1});await fs.writeFile(path.join(build,`final-${i+1}.png`),new Uint8Array(await b.arrayBuffer()));}
await (await PresentationFile.exportPptx(p)).save(path.join(build,'candidate.pptx'));
await fs.mkdir('output/sunum',{recursive:true});
const finalPath=path.resolve('output/sunum/ATI_V2_Gelistirilmis_Literatur_Model_Donanim.pptx');
const tables=p.slides.items.map((s,i)=>s.tables.items.length?i+1:null).filter(Boolean);
const result=await finalizePresentation({workspaceDir:process.cwd(),candidatePath:path.join(build,'candidate.pptx'),finalPath,pythonExecutable:rt+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:tables,fontPolicy:{basis:'reference',families:['Aptos'],referencePath:path.resolve('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx'),referenceSha256:createHash('sha256').update(await fs.readFile('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx')).digest('hex')},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
console.log(JSON.stringify({slides:p.slides.items.length,finalPath,result}));
