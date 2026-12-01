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
function slide(title,notes='',dark=false){const s=p.slides.add();s.background.fill=dark?C.ink:C.bg;txt(s,title.replace(/^\d+\.\s*/, ''),64,48,1152,100,43,dark?'#FFFFFF':C.ink,true);txt(s,String(p.slides.items.length).padStart(2,'0'),1165,665,55,30,17,dark?'#B5CDC9':C.muted);s.speakerNotes.text=notes;return s;}
function para(s,heading,body,y,x=64,w=1100){txt(s,heading,x,y,w,42,29,C.teal,true);txt(s,body,x,y+49,w,90,25);}
function table(s,values,widths,y=200,h=260){const t=s.tables.add({rows:values.length,columns:values[0].length,left:64,top:y,width:1152,height:h,columnWidths:widths,values});t.borders.assign({fill:'#D5E0DF',width:1});for(let r=0;r<values.length;r++){t.rows[r].height=h/values.length;for(let c=0;c<values[0].length;c++){const v=t.getCell(r,c);v.fill=r===0?C.ink:r%2?'#FFFFFF':'#EAF1EF';v.text.style={fontFamily:'Arial',fontSize:23,color:r===0?'#FFFFFF':C.ink,bold:r===0};}}return t;}
const local='Kaynak: ATI_PROJE_DEVIR_NOTU.md ve hazırverisetleri/dana_eti_taze_riskli.py. ';
const results='Kaynak: Kullanıcının paylaştığı 12 katlı Leave-One-Cut-Out terminal çıktısı. Sonuçlar burada yeniden eğitim çalıştırılarak üretilmedi. ';
const history='Kaynak: kullanıcının hocasına gönderdiğini belirttiği 12 Kasım 22:15 tarihli proje ilerleme mesajı. '+local;
let s=slide('ATİ',history,true);
txt(s,'Akıllı Tazelik İzleme',64,195,1120,90,63,'#FFFFFF',true);
txt(s,'Projenin başlangıcından bugüne\nYaptığımız çalışmalar ve sonraki adımlar',68,325,1110,125,34,'#C5DEDA');
txt(s,'Dana eti ve muz üzerine mühendislik tasarımı çalışması',68,570,1110,55,25,'#C5DEDA');

s=slide('1. Projeye hangi amaçla başladık?',history);
para(s,'Çıkış noktamız','Yiyeceklerin tazelik durumunu sensör verileriyle değerlendirebilen bir sistem geliştirmek istedik.',175);
para(s,'Başlangıç fikrimiz','Gaz sensörlerinden alınan ölçümleri yapay zekâ modelleriyle yorumlayarak yiyeceğin durumunu sınıflandırmayı hedefledik.',330);
para(s,'İlk kapsamımız','Başlangıçta 4–5 farklı yiyecek üzerinde çalışmayı planladık.',490);

s=slide('2. Ön araştırma ve kapsamın belirlenmesi',history+'Literatür tarama ve proje öneri raporları output/pdf klasöründe bulunuyor.');
para(s,'Elektronik burun yaklaşımını araştırdık','Gaz sensörleriyle tazelik sınıflandırması yapan çalışmaları, kullanılan veri setlerini ve makine öğrenmesi yöntemlerini inceledik.',175);
para(s,'Çalışmayı iki yiyeceğe indirdik','Her yiyeceği daha ayrıntılı inceleyebilmek için dana eti ve muz üzerinde ilerlemeye karar verdik.',335);
para(s,'Araştırmayı raporladık','Proje önerisi, literatür taraması ve veri seti incelemelerini çalışma dosyalarımızda topladık.',495);

s=slide('3. Hazır veri setlerini bulduk ve inceledik',history+'Dana eti verisinin özgün kaynak bilgisi: DOI 10.1186/s13104-022-06126-9 ve Dataverse DOI 10.7910/DVN/XNFVTS. Kaggle kullanıcının veri keşif kanalıdır. Muzun 23 °C bilgisi kullanıcının önceki incelemesine dayanmaktadır.');
para(s,'İlk model denemeleri için hazır veri kullandık','Kaggle üzerinden dana eti ve muz verileri bulduk. Sensör sütunlarını, etiketleri ve ölçüm koşullarını inceledik.',165);
para(s,'Dana eti verisi','12 et kesimine ait 26.640 ölçüm kaydı bulunuyor. Ölçümler yaklaşık 29 °C kontrollü sıcaklıkta alınmış.',325);
para(s,'Muz verisi','Farklı günlerde alınan sensör kayıtlarını inceledik. Önceki incelememizde ortam sıcaklığını ortalama 23 °C olarak belirledik.',490);

s=slide('4. Python ortamında ilk modelleri kurduk',history+'Önceki deney kayıtları: output/dana_eti_karsilastirma, output/dana_eti_farkli_modeller ve output/dana_eti_80_20.');
para(s,'Veriyi eğitim için hazırladık','Sensör ölçümlerini ve hedef sınıfları ayırdık. Et modelinin girdilerine zaman ve TVC bilgisini eklemedik.',175);
para(s,'İlk et denemelerinde dört sınıf kullandık','Çok iyi, iyi, kabul edilebilir ve bozulmuş sınıflarını tahmin eden farklı algoritmaları karşılaştırdık.',335);
para(s,'Değerlendirme yöntemini geliştirdik','Aynı et kesiminin benzer ölçümlerini eğitim ve teste karıştırmamak için kesim bazlı değerlendirmeye odaklandık.',495);

s=slide('5. Denemelere göre sensör seçimini geliştirdik',history+'Sayısal karşılaştırma: output/dana_eti_5_sensor_karsilastirma/sonuc_ozeti.csv. Dört sınıflı Lojistik Regresyon, aynı eğitim/test serileri.');
para(s,'Üç sensörle başladık','İlk giriş setimiz MQ3, MQ135 ve MQ137 sensörlerinden oluşuyordu.',175);
para(s,'MQ4 ve MQ5 kanallarını ekledik','Hazır veri üzerinde üç ve beş sensörlü modelleri aynı eğitim/test ayrımıyla karşılaştırdık.',335);
para(s,'Beş sensörle devam etmeye karar verdik','Dört sınıflı Lojistik Regresyon doğruluğu %49,9’dan %71,6’ya çıktı. Bu bulgu et çalışmalarındaki sensör seçimini destekledi.',495);

s=slide('6. Et tarafında taze / riskli hedefini tanımladık',history+'İkili hedef kodda Label >= 3 olarak tanımlanır. Riskli ifadesi çalışmaya ait sınıf adıdır.');
para(s,'Dört etiketi iki grupta topladık','Çok iyi ve iyi sınıflarını TAZE, kabul edilebilir ve bozulmuş sınıflarını RİSKLİ olarak değerlendirdik.',170);
para(s,'Üç algoritmayı yeniden karşılaştırdık','Lojistik Regresyon, Random Forest ve Hist. Gradient Boosting modellerini beş sensör verisiyle eğittik.',330);
para(s,'Her kesimi sırayla eğitim dışında tuttuk','12 katlı Leave-One-Cut-Out ile modelin eğitimde görmediği kesimdeki başarısını değerlendirdik. Riskli sınıfını yakalama oranını da izledik.',490);

s=slide('7. Et modellerinde geldiğimiz sonuç',results+'Bu değerler iki sınıflı LOCO geliştirme değerlendirmesidir. Önceki dört sınıflı deneylerle doğrudan başarı artışı olarak karşılaştırılamaz.');
table(s,[['Model','Doğruluk','Riskli sınıfını yakalama'],['Lojistik Regresyon','%91,3','%96,0'],['Random Forest','%92,9','%95,6'],['Hist. Gradient Boosting','%92,3','%95,5']],[540,245,367],190,280);
txt(s,'Random Forest modelini seçtik ve kaydettik.',64,510,1140,65,33,C.teal,true);
txt(s,'Bu sonuçlar hazır veri üzerinde elde edildi. Kendi düzeneğimizdeki başarıyı yeni ölçümlerle değerlendireceğiz.',64,590,1130,65,24,C.muted);

s=slide('8. Muz tarafında ön denemeler yaptık',history+'Kaynak: output/muz_ham_olgun_kotu/egitim_sonuclari.txt ve ilgili Python betiği. Gün temelli etiketler gerçek olgunluk etiketleri olarak doğrulanmış değildir.');
para(s,'Üç gruplu sınıflandırma denedik','Muz için ham, olgun ve çürümeye yakın grupları üzerinde çalıştık.',175);
para(s,'Gün bilgisini başlangıç gruplaması olarak kullandık','Farklı günlerdeki kayıtlarla modelleri denedik. Yeni günlere genellemede başarı sorunu gördük.',335);
para(s,'Doğrulanması gereken noktayı belirledik','Farklı muz örneklerinden yeni ölçümler almalı ve etiketleri meyvenin gerçek durumuna göre doğrulamalıyız.',495);

s=slide('9. STM32 ile sensörlerden veri almaya başladık',history+'Kullanıcının beyanına göre sensörler aktif ve değer okuma başlamış. Düzenli kayıt, model entegrasyonu ve bağımsız doğrulama henüz planlanan aşamalar.');
para(s,'Donanım tarafında ilerledik','STM32 üzerinde sensörleri aktif hale getirdik ve sensörlerden değer okumaya başladık.',175);
para(s,'Bugünkü aşamamız','Hazır veriyle eğitilmiş modellerimiz ve sensör okuması yapan bir düzeneğimiz var.',335);
para(s,'Sıradaki bağlantı','Sensör değerlerini düzenli kayda dönüştürüp modelin beklediği ölçüm ölçeği ve giriş sırasıyla uyumlu hale getireceğiz.',495);

s=slide('10. Bundan sonra ne yapacağız?',history+'Bu slayt tamamlanmış işleri değil sonraki çalışma planını gösterir. Kesin tarih veya tamamlanma iddiası içermez.');
const steps=[
['01  Düzenli veri kaydı','Ölçüm süresini ve ortam koşullarını kaydederek sensör verilerini saklayacağız.'],
['02  Yeni yiyecek örnekleriyle ölçüm','Dana eti ve muz için farklı numunelerden veri toplayıp durumlarını etiketleyeceğiz.'],
['03  Model ile değerlendirme','Yeni ölçümleri uygun ön işlemden geçirip eğittiğimiz modellerde deneyeceğiz.'],
['04  Karşılaştırma ve iyileştirme','Hazır veri sonuçlarıyla kendi ölçümlerimizi karşılaştırıp doğruluk ve riskli yakalamayı inceleyeceğiz.']];
steps.forEach(([h,b],i)=>{txt(s,h,64,160+i*122,1140,40,28,C.teal,true);txt(s,b,64,204+i*122,1130,70,24);});

for(let i=0;i<p.slides.items.length;i++){const blob=await p.export({slide:p.slides.items[i],format:'png',scale:1});await fs.writeFile(path.join(build,`story-${i+1}.png`),new Uint8Array(await blob.arrayBuffer()));console.log('Rendered',i+1);}
await (await PresentationFile.exportPptx(p)).save(path.join(build,'story_candidate.pptx'));
const r=await finalizePresentation({workspaceDir:root,candidatePath:path.join(build,'story_candidate.pptx'),finalPath:path.join(out,'ATI_Baslangictan_Bugune.pptx'),pythonExecutable:runtime+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','8'],explicitTotalSlideCount:11,requiredNativeTableOwnerSlides:[8],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,'story_validation.json')});
console.log(JSON.stringify({finalPath:r.finalPath,slides:r.firstPartyImport.slideCount,layout:r.presentationLayout.findingCount}));


