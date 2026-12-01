import fs from 'node:fs/promises';
import {constants} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const skill='C:/Users/kemal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
process.env.RUNTIME_NODE_MODULES=rt+'/node/node_modules';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const {finalizePresentation}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const root=process.cwd();
const out=path.join(root,'output/sunum');
const work=path.join(root,'tmp/ati_v1_green_sections');
const source=path.join(out,'ATI_V1_Guncellenmis.pptx');
const deck=await PresentationFile.importPptx(await FileBlob.load(source));
const c={dark:'#173D37',green:'#257966',cream:'#F5F3ED',mint:'#B5DDC4',gray:'#51655F'};
const src='Kaynak: ATI_V1_Guncellenmis.pptx.';

function t(s,value,x,y,w,h,px,color=c.dark,bold=false) {
  const box=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  box.text=value;
  box.text.style={fontFamily:'Aptos',fontSize:px,color,bold};
}
function slide(title,note=src) {
  const s=deck.slides.add();
  s.background.fill=c.cream;
  t(s,title,72,54,1135,78,43,c.dark,true);
  t(s,String(deck.slides.items.length).padStart(2,'0'),1160,671,47,25,17,c.gray);
  s.speakerNotes.text=note;
  return s;
}
function row(s,label,body,y,w=790) {
  t(s,label,72,y,275,82,27,c.green,true);
  t(s,body,380,y,w,113,28);
}
function paragraph(s,label,body,x,y,w) {
  t(s,label,x,y,w,42,27,c.green,true);
  t(s,body,x,y+45,w,100,27);
}
async function evidence(s,filename,alt,x,y,w,h){
  const blob=await fs.readFile(path.join('C:/Users/kemal/AppData/Local/Temp',filename));
  s.images.add({blob,contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
async function png(s){
  return new Uint8Array(await (await s.export({format:'png',scale:1})).arrayBuffer());
}
function hash(bytes){return createHash('sha256').update(bytes).digest('hex');}

const opening=[];
for(const [i,s] of deck.slides.items.slice(0,2).entries()){
  const bytes=await png(s);
  opening.push(hash(bytes));
  await fs.writeFile(path.join(work,`before-${i+1}.png`),bytes);
}
deck.slides.delete(deck.slides.items.slice(2).map((_,i)=>i+2));

function section(title){
  const s=deck.slides.add();
  s.background.fill=c.dark;
  t(s,title,72,235,1135,205,65,'#FFFFFF',true);
}

section('Bugüne Kadar Yapılan\nÇalışmalar');
let s;

s=slide('Literatür taraması yaptık',src+' Özellikle slayt 3 ve 4. Çalışmalar için DOI: 10.1186/s13104-022-06126-9, 10.3390/agriculture13020496, 10.3390/s18103256.');
row(s,'İncelediğimiz çalışmalar','Dana eti, tavuk ve muz üzerine yapılan elektronik burun çalışmalarını inceledik.',199);
row(s,'Projemize katkısı','Bu çalışmalar, sensör seçimine ve eğitim ile test verilerinin nasıl ayrılacağına yön verdi.',381);

s=slide('Veri setini bulduk ve inceledik',src+' Veri kaynağı: DOI 10.7910/DVN/XNFVTS.');
row(s,'Veri kaynağı','Dana eti için 12 farklı kesime ait, 11 MQ gaz sensörüyle toplanmış hazır bir veri seti kullandık.',179);
row(s,'Kayıt sayısı','Her kesimde 2.220 zaman adımı, toplamda 26.640 ölçüm kaydı bulunuyor.',330);
row(s,'Dört kalite sınıfı','Veri setinde “çok iyi”, “iyi”, “kabul edilebilir” ve “bozulmuş” sınıfları var.',481);

s=slide('Dört sınıflı modelleri eğittik',src+' Sensör karşılaştırmaları: output/dana_eti_80_20/sonuc_ozeti.csv ve output/dana_eti_5_sensor_karsilastirma/sonuc_ozeti.csv.');
t(s,'Aynı 10 eğitim ve 2 test kesimini kullanarak 3, 5 ve 11 sensörlü modelleri karşılaştırdık.',72,153,1112,72,28);
t(s,'Lojistik Regresyon test sonuçları',72,251,1112,50,30,c.green,true);
const data=[['Sensör sayısı','Doğruluk','Macro-F1'],['3','%49,86','0,430'],['5','%71,64','0,586'],['11','%72,00','0,520']];
const table=s.tables.add({rows:4,columns:3,left:79,top:316,width:1108,height:246,columnWidths:[440,353,315],values:data});
table.borders.assign({fill:'#D0DCD2',width:1});
for(const [ri,values] of data.entries()){
  table.rows[ri].height=61.5;
  for(const [ci] of values.entries()){
    const cell=table.getCell(ri,ci);
    cell.fill=ri===0?c.dark:ri===2?'#E2EBDF':'#FCFBF8';
    cell.text.style={fontFamily:'Aptos',fontSize:27,color:ri===0?'#FFFFFF':c.dark,bold:ri===0};
  }
}

s=slide('Taze ve riskli sınıflandırmasını denedik',src+' Model terminal çıktısı kullanıcı tarafından paylaşıldı.');
t(s,'Beş sensörlü modelleri, 12 et kesimini sırayla testte tutarak değerlendirdik.',72,171,526,105,28);
paragraph(s,'Random Forest','%92,9 doğruluk\nRiskli kayıtların %95,6’sını yakaladı.',72,300,526);
paragraph(s,'Lojistik Regresyon','%91,3 doğruluk\nRiskli kayıtların %96,0’ını yakaladı.',72,449,526);
t(s,'Sonuçlar hazır dana eti veri setine aittir.',72,603,555,41,22,c.gray);
await evidence(s,'codex-clipboard-11a4fbe2-c379-4d13-93a2-af6b0c8d3855.png','On iki katlı model değerlendirmesinin terminal çıktısı',645,147,540,441);

s=slide('STM32 üzerinden sensör verilerini okuduk',src+' Hercules ekran görüntüsü kullanıcı tarafından paylaşıldı.');
t(s,'MQ3, MQ4, MQ5, MQ135 ve MQ137’den gelen ölçümleri, BME280’in sıcaklık ve nem verileriyle birlikte UART üzerinden bilgisayara aktardık.',72,237,475,204,29);
t(s,'Hercules seri port ekranı\n115200 baud',72,471,470,90,26,c.green,true);
await evidence(s,'codex-clipboard-cd7f53ed-2beb-4c00-91f3-da0feec41459.png','Hercules ekranında beş MQ sensörünün değerleri ve BME280 sıcaklık ve nem okumaları',593,147,592,530);

section('Projenin mevcut durumu');
s=slide('Projenin mevcut durumu');
row(s,'Model eğitimi','Hazır dana eti veri setiyle model eğitimini ve karşılaştırmalarını tamamladık.',174);
row(s,'Sensör okumaları','STM32, beş MQ sensöründen ve BME280’den ölçüm alabiliyor. Ölçümleri bilgisayarda seri port üzerinden takip edebiliyoruz.',327);
row(s,'Prototip doğrulaması','Prototipin kendi dana eti ve muz ölçümleriyle sınıflandırma performansını belirlemek için numune testleri yapacağız.',486);

section('Karşılaşılan sorunlar ve\nçözüm önerileri');
s=slide('Karşılaşılan sorunlar ve çözüm önerileri','Kaynak: Kullanıcının belirttiği proje kararları ve hazır veri deney sonuçları.');
row(s,'Birden fazla numunenin birlikte ölçülmesi','Başlangıçta 4–5 numuneyi birlikte ölçmeyi düşündük. Gazlar ortak ölçüm ortamında karışabileceği için her okumayı ilgili numuneyle eşleştirmek zorlaşır. Bu nedenle her ölçüm oturumunda tek numune kullanmaya karar verdik.',182);
row(s,'Üç sensörle düşük sınıflandırma doğruluğu','MQ3, MQ135 ve MQ137 ile dört sınıflı Lojistik Regresyon doğruluğu %49,86’da kaldı. MQ4 ve MQ5’i ekleyince aynı test kesimlerinde doğruluk %71,64’e yükseldi. Bu sonuç, beş sensör kullanma kararımızı destekledi.',409);

s=slide('Karşılaşılan sorunlar ve çözüm önerileri','Kaynak: Kullanıcının aktardığı breadboard denemesi ve donanım planı.');
row(s,'MQ sensörlerinin güç ihtiyacı','Sensörlerin içindeki ısıtıcılar akım çekiyor. Beş sensör birlikte çalıştığında beslemenin kararlı kalması için ısıtıcıları ayrı bir besleme hattından çalıştırmayı planlıyoruz.',185);
row(s,'Breadboard üzerinde kararsız okumalar','İlk kurulumda tutarlı ölçümler alamadık. Bağlantıları sabitlemek için devreyi PCB’ye taşıyıp ölçümlerin tekrarlanabilirliğini kontrol edeceğiz.',411);

section('Sonraki aşamada\nyapılacak çalışmalar');
s=slide('Sonraki aşamada yapılacak çalışmalar','Kaynak: Kullanıcının belirttiği çalışma planı.');
row(s,'1. PCB’ye geçiş','Beş MQ sensörünü ve BME280’i içeren devreyi PCB’ye aktaracağız. Kart üzerinde beslemeyi, sensör okumalarını ve UART aktarımını kontrol edeceğiz.',163);
row(s,'2. Numune ölçümleri','Dana eti ve muz numunelerini ayrı ayrı ölçeceğiz. Her kaydı numune kimliği, ölçüm zamanı, sıcaklık ve nem bilgisiyle eşleştireceğiz.',326);
row(s,'3. Test sonuçları','Farklı numunelerde dana eti tazeliğini ve muz olgunluğunu test edeceğiz. Prototipin doğruluğunu ve hangi sınıfları karıştırdığını raporlayacağız.',489);

for(const [i,s] of deck.slides.items.entries()){
  const bytes=await png(s);
  if(i<2 && hash(bytes)!==opening[i]) throw new Error('Opening slide changed: '+(i+1));
  await fs.writeFile(path.join(work,`slide-${i+1}.png`),bytes);
}

const candidatePath=path.join(work,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
const reimport=await PresentationFile.importPptx(await FileBlob.load(candidatePath));
for(const [i,s] of reimport.slides.items.entries()){
  const bytes=await png(s);
  await fs.writeFile(path.join(work,`reopened-${i+1}.png`),bytes);
  if(i<2) console.log('Opening render identical after export',i+1,hash(bytes)===opening[i]);
}
const finalPath=path.join(out,'ATI_V1_Ilerleme_Sunumu_Yesil_Bolumler.pptx');
const link=fs.link;
fs.link=async (from,to)=>{
  try{await link(from,to);}
  catch(e){if(e.code!=='EPERM'||to!==finalPath) throw e; await fs.copyFile(from,to,constants.COPYFILE_EXCL);}
};
const result=await finalizePresentation({
  workspaceDir:root,candidatePath,finalPath,pythonExecutable:rt+'/python/python.exe',
  integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
  layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','6'],
  explicitTotalSlideCount:15,requiredNativeTableOwnerSlides:[6],
  fontPolicy:{basis:'reference',families:['Aptos'],referencePath:source,referenceSha256:hash(await fs.readFile(source))},
  verifyArtifactToolImport:true,receiptPath:path.join(work,'validation.json')
});
console.log(JSON.stringify({path:result.finalPath,slides:result.firstPartyImport.slideCount,findings:result.presentationLayout.findingCount}));

