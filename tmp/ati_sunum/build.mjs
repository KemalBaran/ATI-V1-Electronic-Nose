import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const runtime='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies';
process.env.RUNTIME_NODE_MODULES=runtime+'/node/node_modules';
const {Presentation,PresentationFile}=await import(pathToFileURL(runtime+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const skill='C:/Users/kemal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1119.11507/skills/presentations';
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const root=process.cwd(), build=path.join(root,'tmp/ati_sunum'), out=path.join(root,'output/sunum');
await fs.mkdir(out,{recursive:true});
const p=Presentation.create({slideSize:{width:1280,height:720}});
const C={ink:'#142D3B',teal:'#007F7A',muted:'#536875',bg:'#F6F8F7',gold:'#BA692B'};
function txt(s,t,x,y,w,h,size=24,color=C.ink,bold=false){const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});a.text=t;a.text.style={fontFamily:'Arial',fontSize:size,color,bold};return a;}
function slide(title,notes='',dark=false){const s=p.slides.add();s.background.fill=dark?C.ink:C.bg;txt(s,title,64,48,1152,100,43,dark?'#FFFFFF':C.ink,true);txt(s,String(p.slides.items.length).padStart(2,'0'),1165,665,55,30,17,dark?'#B5CDC9':C.muted);s.speakerNotes.text=notes;return s;}
function para(s,heading,body,y,x=64,w=1100){txt(s,heading,x,y,w,42,29,C.teal,true);txt(s,body,x,y+49,w,90,25);}
function table(s,values,widths,y=200,h=260){const t=s.tables.add({rows:values.length,columns:values[0].length,left:64,top:y,width:1152,height:h,columnWidths:widths,values});t.borders.assign({fill:'#D5E0DF',width:1});for(let r=0;r<values.length;r++){t.rows[r].height=h/values.length;for(let c=0;c<values[0].length;c++){const v=t.getCell(r,c);v.fill=r===0?C.ink:r%2?'#FFFFFF':'#EAF1EF';v.text.style={fontFamily:'Arial',fontSize:23,color:r===0?'#FFFFFF':C.ink,bold:r===0};}}return t;}
const local='Kaynak: ATI_PROJE_DEVIR_NOTU.md ve hazırverisetleri/dana_eti_taze_riskli.py. ';
const results='Kaynak: Kullanıcının paylaştığı 12 katlı Leave-One-Cut-Out terminal çıktısı. Sonuçlar burada yeniden eğitim çalıştırılarak üretilmedi. ';
let s=slide('ATİ',local,true);
txt(s,'Akıllı Tazelik İzleme',64,195,1110,90,63,'#FFFFFF',true);
txt(s,'Gaz sensörleri ve makine öğrenmesiyle\ndana eti ve muz üzerine çalışmalar',68,320,1080,130,34,'#C5DEDA');
txt(s,'Proje ilerleme sunumu',68,570,900,45,25,'#C5DEDA');
s=slide('Projenin amacı ve bugünkü kapsamı',local);
para(s,'Kapsamı daralttık','Başlangıçtaki 4–5 yiyecek yerine dana eti ve muza odaklanarak çalışmayı daha ayrıntılı yürütmeye başladık.',180);
para(s,'Hazır veriyle model geliştirdik','Kaggle üzerinden bulduğumuz veri setleriyle Python ortamında eğitim ve model karşılaştırmaları yaptık.',330);
para(s,'Donanımda veri almaya başladık','STM32 üzerinde sensörleri aktif hale getirdik. Sonraki hedefimiz ölçümleri düzenli kaydetmek ve modellerle değerlendirmek.',480);
s.speakerNotes.text+=' Güncel kapsam ve donanım durumu: kullanıcının hocasına gönderdiğini belirttiği 12 Kasım 22:15 tarihli mesaj. Kaggle keşif kaynağıdır, dana eti verisinin özgün kaynağı Dataverse olarak kayıtlıdır.';
s=slide('Üç sensörden beş sensöre geçiş',local+'Kaynak: output/dana_eti_5_sensor_karsilastirma/sonuc_ozeti.csv ve kullanıcının 12 Kasım tarihli mesajı. Bu karşılaştırma dört sınıflı hedefte aynı eğitim/test ayrımını kullanır.');
para(s,'Başlangıç sensörleri','MQ3, MQ135 ve MQ137 ile ilk modelleri eğittik.',170);
para(s,'MQ4 ve MQ5 ilavesi','Aynı eğitim/test ayrımında dört sınıflı Lojistik Regresyon doğruluğu %49,9’dan %71,6’ya yükseldi.',320);
para(s,'Et çalışmalarında beş sensör','Bu bulgudan sonra beş sensörle taze / riskli sınıflandırması ve farklı algoritma denemeleri yaptık.',470);
s=slide('Veri seti ve beş sensörlü giriş',local+'Veri seti açıklaması: denemeler/ATI_Dana_Eti_Veri_Seti_Aciklama.txt. Kaynak çalışmanın DOI bilgisi: 10.1186/s13104-022-06126-9. Veri deposu: 10.7910/DVN/XNFVTS.');
txt(s,'26.640',64,190,500,100,72,C.teal,true);txt(s,'ölçüm kaydı',68,295,480,45,28);
txt(s,'12',680,190,480,100,72,C.teal,true);txt(s,'ayrı et kesimine ait ölçüm serisi',684,295,500,75,28);
para(s,'Model girdileri','MQ3, MQ4, MQ5, MQ135 ve MQ137',410);
txt(s,'Ölçümler yaklaşık 29 °C kontrollü sıcaklıkta alındı.\nHer seri 2.220 zaman adımı içeriyor. Kayıtlar bağımsız numuneler değildir.',64,555,1130,80,23,C.muted);
s=slide('Dört sınıftan taze / riskli hedefine',local+'İkili hedef y = (Label >= 3). Taze: 7.680 kayıt. Riskli: 18.960 kayıt. Önceki dört sınıflı deneyin yaklaşık %72 sonucu farklı hedef ve değerlendirme protokolüne aittir.');
table(s,[['Veri setindeki etiketler','Modelin hedefi','Kayıt oranı'],['1: Çok iyi, 2: İyi','TAZE','%28,8'],['3: Kabul edilebilir, 4: Bozulmuş','RİSKLİ','%71,2']],[610,270,272],190,245);
txt(s,'“Riskli”, bu çalışmada 3 ve 4 numaralı etiketlerin birleşimidir.',64,480,1140,70,27,C.teal,true);
txt(s,'İki sınıflı %92,9 ile dört sınıflı yaklaşık %72 sonucu doğrudan başarı artışı olarak karşılaştırılamaz.',64,565,1140,75,23,C.muted);
s=slide('Değerlendirme: Leave-One-Cut-Out',local+'Kod, her turda kalan 11 kesimin eğitim kayıtlarından her üçüncü satırı kullanır (CV_STRIDE=3). Test kesiminin tüm kayıtları değerlendirilir. StandardScaler Lojistik Regresyon pipeline içinde yalnız eğitim verisine uyar. TVC ve Minute özellik listesinde yoktur.');
txt(s,'11 kesim eğitimde',64,180,540,65,42,C.teal,true);txt(s,'1 kesim testte',690,180,510,65,42,C.teal,true);
para(s,'12 tur, her kesim için ayrı test','Her turda bir kesimin tamamını dışarıda tuttuk. Böylece aynı kesimin ardışık ölçümleri eğitim ve teste karışmadı.',290);
para(s,'Yalnız sensör verileri','TVC ve zaman bilgisini modele vermedik. Başarıyı tüm dışarıda tutulan tahminleri birleştirerek hesapladık.',450);
s=slide('Üç algoritmanın karşılaştırması',results+'Pozitif sınıf RİSKLİ. F1, riskli sınıfına ait ikili F1 değeridir, macro-F1 değildir. Random Forest en yüksek F1 ile seçildi.');
table(s,[['Model','Doğruluk','Recall¹','Precision²','F1'],['Lojistik Regresyon','%91,3','%96,0','%92,1','0,940'],['Random Forest','%92,9','%95,6','%94,5','0,950'],['Hist. Gradient Boosting','%92,3','%95,5','%93,8','0,946']],[432,180,180,180,180],185,280);
txt(s,'Random Forest, en yüksek doğruluk ve F1 değerini verdi.',64,495,1140,60,28,C.teal,true);
txt(s,'¹ Riskli sınıfını yakalama oranı     ² Riskli tahminlerinin doğruluğu\nLojistik Regresyon, riskli sınıfını yakalamada %96,0 ile önde.',64,575,1140,70,22,C.muted);
s=slide('Random Forest: doğru ve hatalı tahminler',results+'Matris toplamı 26.640. Doğruluk=(6620+18123)/26640. Recall=18123/18960. Precision=18123/19183. Eşik 0,5.');
table(s,[['Gerçek durum','Tahmin: TAZE','Tahmin: RİSKLİ'],['TAZE','6.620','1.060'],['RİSKLİ','837','18.123']],[432,360,360],185,250);
txt(s,'%92,9 doğruluk',64,475,555,65,42,C.teal,true);txt(s,'%95,6 riskli yakalama',650,475,560,65,39,C.teal,true);
txt(s,'837 riskli kaydı taze olarak tahmin etti. Taze kayıtların %13,8’inde yanlış riskli uyarısı verdi.',64,570,1140,75,25);
s=slide('Muz: üç gruplu ön denemeler','Kaynak: kullanıcının hocasına gönderdiği 12 Kasım 22:15 tarihli mesaj ve output/muz_ham_olgun_kotu/egitim_sonuclari.txt. Yaklaşık 23 °C bilgisi kullanıcının önceki incelemesine dayanır. Günler gerçek olgunluk etiketleri yerine vekil etiket olarak kullanılmıştır.');
para(s,'Ham, olgun ve çürümeye yakın','Gün bilgisine dayalı üç grup oluşturduk. Önceki veri incelememizde ölçüm ortamını ortalama 23 °C olarak belirledik.',165);
para(s,'İlk model sonuçları','Random Forest, bilinen günlerin görülmemiş zaman bloklarında %90,1 doğruluk verdi. Yeni gün testinde başarı çok düşük kaldı.',325);
para(s,'Doğrulama ihtiyacı','Farklı muz örneklerinden ölçüm alıp gerçek olgunluk durumuna göre etiketleme yapmamız gerekiyor.',490);
s=slide('Başarı et kesimine göre değişiyor',results+'Kesim bazlı değerler terminal çıktısında üç ondalığa yuvarlanmıştır. Grafikte yüzdeye çevrilmiştir.');
const chart=s.charts.add('bar',{position:{left:55,top:165,width:1150,height:390},categories:['Skirt','Brisket','Top Sirloin','Rib eye','Fat','Tenderloin','Inside/Out','Round','Flap','Shin','Clod Chuck','Striploin'],series:[{name:'Doğruluk',values:[.790,.857,.896,.918,.927,.950,.954,.956,.971,.971,.975,.982],fill:C.teal}],barOptions:{direction:'column',gapWidth:60},hasLegend:false,xAxis:{textStyle:{fontSize:15,typeface:'Arial'}},yAxis:{min:0,max:1.1,numberFormatCode:'0%',textStyle:{fontSize:17,typeface:'Arial'}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.0%',textStyle:{fontSize:15,typeface:'Arial'}}});applyPresentationChartFont(chart,{fontFamily:'Arial'});
txt(s,'En düşük Skirt meat: %79,0     En yüksek Striploin: %98,2',64,570,1150,50,27,C.teal,true);
txt(s,'Genel ortalama, kesimler arasındaki performans farkını tek başına göstermiyor.',64,625,1100,40,22,C.muted);
s=slide('STM32’de mevcut durum ve sonraki adımlar',local+results+'Donanım güncellemesi: kullanıcının 12 Kasım tarihli mesajı. Model seçimi ve eşik incelemesi aynı LOCO sonuçlarını kullanır. Yeni ölçümlerle bağımsız test gerekir. Kod, final modeli tüm veriyle eğitir. Örnek tahmin bağımsız bir test değildir.');
para(s,'Mevcut durum','STM32 tarafında sensörleri aktif hale getirdik ve sensörlerden değer almaya başladık.',175);
para(s,'Sıradaki çalışma','Değerleri düzenli kaydetmek, modelin beklediği girişlerle uyumunu kontrol etmek ve yeni ölçümleri eğitilen modellerle değerlendirmek.',330);
txt(s,'Hazır veri sonuçlarını kendi düzeneğimizle karşılaştıracağız.\nDoğruluğun yanında riskli etleri yakalama oranını da izleyeceğiz.',64,535,1145,100,27,C.teal,true);
for(let i=0;i<p.slides.items.length;i++){const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await blob.arrayBuffer()));console.log('Rendered',i+1);}
await (await PresentationFile.exportPptx(p)).save(path.join(build,'candidate.pptx'));
const r=await finalizePresentation({workspaceDir:root,candidatePath:path.join(build,'candidate.pptx'),finalPath:path.join(out,'ATI_Proje_Ilerleme_Sunumu.pptx'),pythonExecutable:runtime+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit',...[5,7,8].flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:11,requiredNativeTableOwnerSlides:[5,7,8],requiredNativeChartOwnerSlides:[10],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
console.log(JSON.stringify(r));



