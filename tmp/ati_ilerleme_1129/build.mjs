import fs from 'node:fs/promises';
import {constants} from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const runtime = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const skill = 'C:/Users/kemal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
process.env.RUNTIME_NODE_MODULES = runtime + '/node/node_modules';
const {Presentation, PresentationFile} = await import(pathToFileURL(runtime + '/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const {finalizePresentation} = await import(pathToFileURL(skill + '/container_tools/artifact_tool_utils.mjs'));
const root = process.cwd();
const build = path.join(root, 'tmp/ati_ilerleme_1129');
const out = path.join(root, 'output/sunum');
const deck = Presentation.create({slideSize:{width:1280,height:720}});
const c = {ink:'#172D32', accent:'#00695D', subtle:'#456168', paper:'#F4F7F4', white:'#FFFFFF', pale:'#BDDFD4'};
const v1 = 'Kaynak: ATI_V1_Guncellenmis.pptx';
const report = 'Kaynak: ATI_PROJE_DEVIR_NOTU.md ve output/dana_eti_80_20/sonuc_ozeti.csv.';
const sensorReport = 'Kaynak: output/dana_eti_5_sensor_karsilastirma/sonuc_ozeti.csv.';

function text(slide, value, left, top, width, height, size, {color=c.ink,bold=false}={}) {
  const box = slide.shapes.add({geometry:'textbox', position:{left,top,width,height}, fill:'none', line:{fill:'none',width:0}});
  box.text = value;
  box.text.style = {fontFamily:'Arial',fontSize:size,bold,color};
  return box;
}

function slide(title, notes) {
  const s = deck.slides.add();
  s.background.fill = c.paper;
  text(s,title,62,55,1156,80,46,{bold:true});
  text(s,String(deck.slides.items.length).padStart(2,'0'),1150,651,63,35,19,{color:c.subtle});
  s.speakerNotes.text = notes;
  return s;
}

function item(s, heading, body, y, width=1110) {
  text(s,heading,65,y,width,40,30,{color:c.accent,bold:true});
  text(s,body,65,y+46,width,72,25);
}

async function image(s,file,alt,left,top,width,height) {
  s.images.add({blob:await fs.readFile(path.join(out,file)),contentType:'image/png',alt,fit:'contain',position:{left,top,width,height}});
}

function table(s, values, widths, y, h) {
  const t=s.tables.add({rows:values.length, columns:values[0].length, left:72,top:y,width:1136,height:h,columnWidths:widths,values});
  t.borders.assign({fill:'#DAE4DE',width:1});
  for(let r=0;r<values.length;r++){
    t.rows[r].height=h/values.length;
    for(let col=0;col<values[0].length;col++){
      const cell=t.getCell(r,col);
      cell.fill=r===0?c.ink:r%2===0?'#E5F0E9':c.white;
      cell.text.style={fontFamily:'Arial',fontSize:25,color:r===0?c.white:c.ink,bold:r===0};
    }
  }
}

let s=deck.slides.add();
s.background.fill=c.ink;
s.speakerNotes.text=v1+', slayt 1.';
text(s,'ATİ V1',68,77,1110,63,40,{color:c.pale,bold:true});
text(s,'Akıllı Tazelik İndeksi',65,200,1140,95,70,{color:c.white,bold:true});
text(s,'Elektronik burun ve görüntü işleme tabanlı\ngıda tazelik analizi',68,316,1090,110,38,{color:c.white});
text(s,'Kemal Baran\nDanışman: Yağmur Ölmez\nMalatya Turgut Özal Üniversitesi',68,519,1000,130,25,{color:c.pale});

s=slide('Projenin amacı ve kapsamı',v1+', slayt 2.');
item(s,'Problem','Gıdanın tazeliğini hızlı, nesnel ve tekrarlanabilir biçimde değerlendirmek.',170);
item(s,'Amaç','Gaz ve görüntü verilerini makine öğrenmesiyle değerlendiren düşük maliyetli bir prototip geliştirmek.',306);
item(s,'Kapsam','Dana eti tazeliği ve muz olgunluğu. V1’de gaz sensörleri, V2’de görüntü analizi.',465);

s=slide('Literatür taraması',v1+', slayt 3–4. İncelenen çalışmalar: Wijaya ve ark. (2022), DOI 10.1186/s13104-022-06126-9; Xiong ve ark. (2023), DOI 10.3390/agriculture13020496; Chen ve ark. (2018), DOI 10.3390/s18103256.');
item(s,'İncelediğimiz çalışmalar','Dana eti, tavuk ve muz üzerine elektronik burun araştırmalarında kullanılan sensörleri ve sınıflandırma yöntemlerini inceledik.',175);
item(s,'Deney tasarımına katkısı','Dana eti için bir hazır veri seti seçtik. Aynı kesime ait ardışık ölçümleri bir arada tutarak eğitim ve test verilerini kesim düzeyinde ayırdık.',348);

s=slide('Dana eti veri seti',v1+', slayt 4–5. Veri deposu: DOI 10.7910/DVN/XNFVTS. '+report);
const stats=[['12','dana eti kesimi'],['26.640','ardışık ölçüm kaydı'],['11','MQ gaz sensörü']];
stats.forEach(([n,label],i)=>{
  const x=65+i*388;
  text(s,n,x,171,373,86,62,{color:c.accent,bold:true});
  text(s,label,x,259,373,48,25,{color:c.subtle});
});
item(s,'Ölçümlerin yapısı','Wijaya ve arkadaşlarının açık veri setinde her kesim için 2.220 zaman adımı bulunuyor. Ölçümler yaklaşık 29 °C’de alındı.',358);
item(s,'Kalite sınıfları','Çok iyi, iyi, kabul edilebilir ve bozulmuş.',495);

s=slide('Dört sınıflı model eğitimi',v1+', slayt 5–7. '+report+' '+sensorReport);
text(s,'Lojistik Regresyon karşılaştırması, 10 eğitim ve 2 test kesimi',65,138,1140,56,26);
table(s,[['Gaz sensörü sayısı','Test doğruluğu','Macro-F1'],['3','%49,86','0,430'],['5','%71,64','0,586'],['11','%72,00','0,520']],[465,355,316],210,235);
item(s,'MQ4 ve MQ5’in katkısı','İki kanal eklendiğinde doğruluk 21,78 yüzde puan arttı. Beş sensörlü model, bu karşılaştırmada en yüksek macro-F1 değerine ulaştı.',482);

s=slide('Taze ve riskli sınıflandırması',v1+', slayt 8–9. Görsel: slayt 8’deki 12 katlı Leave-One-Cut-Out sonuç ekranı.');
item(s,'Beş sensör, 12 test katı','Her katın testinde bir et kesimini ayrı tuttuk.',150,575);
item(s,'Random Forest','%92,9 doğruluk\n%95,6 riskli sınıfı yakalama oranı',284,574);
item(s,'Lojistik Regresyon','%91,3 doğruluk\n%96,0 riskli sınıfı yakalama oranı',423,574);
await image(s,'ATI_V1_Model_Egitim_Sonuclari.png','Hazır veri setindeki 12 katlı model karşılaştırmasının terminal çıktısı',660,155,534,438);
text(s,'Sonuçlar hazır dana eti veri setine aittir.',65,587,670,40,22,{color:c.subtle});

s=slide('STM32 ile MQ sensör okumaları',v1+', slayt 10. Hercules seri port ekran görüntüsü özgün haliyle kullanıldı.');
item(s,'Beş gaz kanalı','MQ3, MQ4, MQ5, MQ135 ve MQ137 ölçümlerini STM32’den okuduk.',175,514);
item(s,'Ortam ölçümleri','BME280 ile sıcaklık ve nem değerlerini görüntüledik.',316,514);
item(s,'Seri veri aktarımı','Ölçümleri UART üzerinden Hercules ekranında 115200 baud hızında izledik.',457,514);
await image(s,'ATI_V1_UART_Sensor_Okumalari.png','Hercules ekranında beş MQ sensörü ile BME280 sıcaklık ve nem okumaları',620,138,551,493);

s=slide('Projenin mevcut durumu',v1+', slayt 8–10 ve kullanıcının güncel durum bilgisi.');
item(s,'Model eğitimi tamamlandı','Hazır dana eti verisinde sensör gruplarını ve taze/riskli sınıflandırması için farklı modelleri karşılaştırdık.',170);
item(s,'STM32 sensör değerlerini okuyor','Beş MQ sensörünün ölçümlerini ve BME280 ortam verilerini bilgisayarda takip edebiliyoruz.',320);
item(s,'Prototip testleri sırada','Kendi düzeneğimizden alacağımız dana eti ve muz ölçümleriyle performansı değerlendireceğiz.',470);

s=slide('Karşılaşılan sorunlar ve çözümler','Kaynak: Proje ekibinin aktardığı kapsam ve breadboard denemesi. '+sensorReport);
const issues=[
  ['Tek numuneye geçiş','Oturum başına 4–5 numune yerine tek numune ölçmeye karar verdik. Böylece gazların karışmasını önleyip her kaydı ilgili numuneyle eşleştireceğiz.'],
  ['Üç sensörde düşük doğruluk','MQ4 ve MQ5’i ekleyerek aynı test kesimlerinde doğruluğu %49,86’dan %71,64’e çıkardık.'],
  ['MQ ısıtıcılarının akım ihtiyacı','Beş sensör birlikte çalışırken beslemenin kararlı kalması için ısıtıcılara ayrı bir besleme hattı planladık.'],
  ['Breadboard’da kararsız okumalar','Bağlantıları sabitlemek için devreyi PCB’ye taşıyıp okumaların tekrarlanabilirliğini kontrol edeceğiz.'],
];
issues.forEach(([h,b],i)=>item(s,h,b,125+i*130));

s=slide('Sonraki aşamalar','Kaynak: Proje ekibinin belirttiği çalışma planı.');
item(s,'1. Devreyi PCB’ye aktarma','Beslemeyi, sensör okumalarını ve UART aktarımını kart üzerinde kontrol edeceğiz.',155);
item(s,'2. Dana eti ve muz numunelerinden ölçüm alma','Numuneleri ayrı ayrı ölçüp gaz verilerini numune kimliği, zaman, sıcaklık ve nem bilgisiyle kaydedeceğiz.',308);
item(s,'3. Test sonuçlarını değerlendirme','Farklı numunelerde dana eti tazeliğini ve muz olgunluğunu test edip doğruluğu ve sınıflandırma hatalarını raporlayacağız.',461);

for(const [i,s] of deck.slides.items.entries()){
  const png=await deck.export({slide:s,format:'png',scale:1});
  await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const draft=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(draft);
const finalPath=path.join(out,'ATI_V1_Proje_Ilerleme_29_Kasim_2026.pptx');
const link=fs.link;
fs.link=async (source,target)=>{
  try { await link(source,target); }
  catch(error){
    if(error.code!=='EPERM' || target!==finalPath) throw error;
    await fs.copyFile(source,target,constants.COPYFILE_EXCL);
  }
};
const result=await finalizePresentation({
  workspaceDir:root,candidatePath:draft,finalPath,
  pythonExecutable:runtime+'/python/python.exe',
  integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
  layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','5'],
  explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[5],fontPolicy:{basis:'design',families:['Arial']},
  verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')
});
console.log(JSON.stringify({path:result.finalPath,slides:result.firstPartyImport.slideCount,findings:result.presentationLayout.findingCount}));


