import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const source='output/sunum/ATI_V2_Gelistirilmis_Literatur_Model_Donanim.pptx';
const p=await PresentationFile.importPptx(await FileBlob.load(source));
const removed=new Set(['Önerilen devre: ölçümden tahmine','Analog giriş: 5 V sinyali ADC’ye uyarlama','Besleme ve elektrik aksamı','Hazır veriden gerçek ölçüme geçiş']);
const removeIndexes=[];
for(let i=0;i<p.slides.items.length;i++){
 const s=p.slides.items[i];
 const shapes=s.shapes.items;
 const text=shapes.map(a=>a.text?.toString?.()??'');
 if(text.some(t=>removed.has(t))){removeIndexes.push(i);continue;}
 for(const sh of shapes){
 const t=sh.text?.toString?.()??'';
 if(i===0&&t==='ATİ V2')sh.text='ATİ V1';
 if(t==='Neden Random Forest ile devam ediyoruz?'){
 sh.text='Random Forest ve Lojistik Regresyon birlikte';
 sh.text.style={fontFamily:'Aptos',fontSize:42,color:'#173D37',bold:true};
 }
 if(text.includes('Neden Random Forest ile devam ediyoruz?')){
 if(t==='Veriye uygunluk')sh.text='Birlikte kullanım';
 if(t.startsWith('Birden fazla sensörün doğrusal olmayan'))sh.text='Random Forest sensörler arasındaki doğrusal olmayan ilişkileri öğrenir. Lojistik Regresyon daha sade bir karşılaştırma sağlar. İki model birlikte kullanılacak.';
 if(t==='Seçim gerekçesi')sh.text='Tamamlayıcı sonuçlar';
 if(t.startsWith('LOCO’da %92,9 doğruluk'))sh.text='Random Forest: %92,9 doğruluk, riskli F1 0,950.\nLojistik Regresyon: %91,3 doğruluk, riskli recall %96,0. Her iki modelin çıktısı değerlendirilecek.';
 if(t.startsWith('Riskli kayıtların %4,4'))sh.text='Birlikte kullanımın karar kuralı ve başarısı henüz test edilmedi. Modellerin ayrıştığı ölçümler incelenecek ve yaklaşım yeni numunelerle doğrulanacak.';
 if(t.startsWith('Lojistik Regresyonun riskli recall'))sh.text='Tablodaki başarılar ayrı modellerin sonuçlarıdır. Birleşik bir modelin başarı oranı olarak sunulmaz.';
 s.speakerNotes.text='Kullanıcı düzeltmesi: Random Forest ve Lojistik Regresyon birlikte kullanılacak. Birleştirme/oylama kuralı henüz tanımlanmadı. Ayrı LOCO sonuçları tmp/ati_v2_gelistirme/loco_dogrulama.txt dosyasından alınmıştır.';
 }
 if(text.includes('Tamamlanan işler ve sıradaki çalışmalar')&&t.startsWith('Gerçek ölçüm doğrulaması ve hata analizi.'))sh.text='Gerçek ölçüm doğrulaması ve hata analizi.\nMuzda bağımsız gün / numune başarısını geliştirme.';
 }
}
if(removeIndexes.length!==4)throw new Error('Beklenen dört slayt bulunamadı');
p.slides.delete(removeIndexes);
for(let i=1;i<p.slides.items.length;i++)for(const sh of p.slides.items[i].shapes.items)if(/^\d{2}$/.test(sh.text?.toString?.()??''))sh.text=String(i+1).padStart(2,'0');
const dir='tmp/ati_v2_gelistirme/revision';await fs.mkdir(dir,{recursive:true});
for(let i=0;i<p.slides.items.length;i++){const b=await p.slides.items[i].export({format:'png',scale:1});await fs.writeFile(`${dir}/slide-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));}
await (await PresentationFile.exportPptx(p)).save(`${dir}/candidate.pptx`);
console.log(JSON.stringify({slides:p.slides.items.length,removed:removeIndexes,contents:(await p.inspect({kind:'slide',maxChars:12000})).records}));
