import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const dir='tmp/ati_v2_gelistirme/short_revision';await fs.mkdir(dir,{recursive:true});
const p=await PresentationFile.importPptx(await FileBlob.load('output/sunum/ATI_V1_Guncellenmis.pptx'));
const targets=['Literatür: tavuk tazeliği nasıl incelenmiş?','Literatür: muzda gaz ve renk birlikte'];
const deletions=['Literatür: dana verisi ve doğru test yöntemi','Literatürden aldığımız tasarım kararları','Yazılım dilleri ve görev paylaşımı','Kaynaklar: deney kayıtları ve donanım'];
const old=p.slides.items.map(s=>s.shapes.items.map(sh=>sh.text?.toString?.()??''));
const selected=targets.map(t=>p.slides.items[old.findIndex(a=>a.includes(t))]);
if(selected.some(s=>!s))throw Error('Literatür sayfaları bulunamadı');
function text(s,t,x,y,w,h,size=26,color='#173D37',bold=false){let sh=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});sh.text=t;sh.text.style={fontFamily:'Aptos',fontSize:size,color,bold};}
function rebuild(s,title,rows,note){for(const sh of [...s.shapes.items])sh.delete();text(s,title,72,50,1136,90,44,'#173D37',true);rows.forEach(([label,body],i)=>{text(s,label,72,160+i*150,290,95,27,'#257966',true);text(s,body,390,160+i*150,810,140);});s.speakerNotes.text=note;}
for(let i=0;i<2;i++){const b=await selected[i].export({format:'png',scale:1});await fs.writeFile(`${dir}/before-${i}.png`,new Uint8Array(await b.arrayBuffer()));}
rebuild(selected[0],'Literatür özeti: tavuk ve muz',[
['Anwar ve Anwar\nTavuk, 2025','Düşük maliyetli kalite analizi için 15 günlük gaz kaydı.\nMQ2, MQ3, MQ6, MQ7, MQ9, MQ135 + DHT22.\nRF doğruluğu: rastgele ayrımda %100, grup ayrımında %69.'],
['Xiong ve ark.\nTavuk, 2023','Gaz sinyallerini görüntüye dönüştürüp transfer öğrenmesi uyguladılar. MQ135, MQ136, MQ137, MQ138 + TGS2602.\nResNet %99,70, SVM %94,33 doğruluk bildirdi.'],
['Chen ve ark.\nMuz, 2018','Olgunluğu gaz ve kabuk rengiyle değerlendirdiler.\n7 TGS sensörü + kamera, PCA ve KNN, 105 ölçüm.\nGaz %98,10, gaz + görüntü %100 doğruluk.']
],'Kaynaklar: https://doi.org/10.1016/j.sbsr.2025.100739 ; https://doi.org/10.3390/agriculture13020496 ; https://doi.org/10.3390/s18103256 . Sensör listeleri mevcut literatür raporundan. Chen sensörleri: TGS2600,2602,2603,2610,2611,2612,2620. Sonuçlar yayınların kendi koşullarına aittir, ATİ sonuçları değildir.');
text(selected[0],'Farklı veri ve test koşulları nedeniyle yayınların başarıları doğrudan karşılaştırılamaz.',72,631,1110,40,20,'#51655F');
rebuild(selected[1],'Literatür özeti: dana eti ve ATİ’ye katkısı',[
['Wijaya ve ark.\nDana eti, 2022','Kalite sınıfı ve mikrobiyal yük için 12 kesimden\n26.640 ardışık kayıt, 11 MQ sensörü.\nATİ’nin ana eğitim verisinin kaynağı.'],
['Özkat\nDana eti, 2026','11 sensörlü veri ailesinde kesim bazlı LOCO testi.\nGradient boosting: %81 ±10 yüzde puan doğruluk,\nmacro-F1 0,68 ±0,15.'],
['ATİ’ye katkısı','Aynı numunenin kayıtlarını eğitim ve teste karıştırmamak.\nTVC’yi sensör modeline girdi yapmamak.\nSensör seçimini sınıf bazlı başarıyla değerlendirmek.']
],'Kaynaklar: https://doi.org/10.1186/s13104-022-06126-9 ; https://doi.org/10.3390/foods15162798 . Ana veri sensörleri MQ135,MQ136,MQ137,MQ138,MQ2,MQ3,MQ4,MQ5,MQ6,MQ8,MQ9. Bu iki sayfa önceki dört literatür sayfasının özetidir.');
text(selected[1],'11 kanal: MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8, MQ9.',72,631,1110,40,20,'#51655F');
const indexes=old.map((a,i)=>a.some(t=>deletions.includes(t))?i:-1).filter(i=>i>=0);if(indexes.length!==4)throw Error('Dört silme hedefi bulunamadı');p.slides.delete(indexes);
for(let i=1;i<p.slides.items.length;i++){const s=p.slides.items[i];let found=false;for(const sh of s.shapes.items)if(/^\d{2}$/.test(sh.text?.toString?.()??'')){sh.text=String(i+1).padStart(2,'0');found=true;}if(!found)text(s,String(i+1).padStart(2,'0'),1160,675,60,30,18,'#51655F');}
for(let i=0;i<p.slides.items.length;i++){const b=await p.slides.items[i].export({format:'png',scale:1});await fs.writeFile(`${dir}/slide-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}
await (await PresentationFile.exportPptx(p)).save(`${dir}/candidate.pptx`);
console.log('Slides: '+p.slides.items.length);
