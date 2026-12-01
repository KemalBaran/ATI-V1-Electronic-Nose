import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const source='output/sunum/ATI_V1_Guncellenmis.pptx';
const p=await PresentationFile.importPptx(await FileBlob.load(source));
const dir=path.dirname(new URL(import.meta.url).pathname).split('/').at(-1);
const build=path.join('tmp',dir);
const [model, uart]=[p.slides.items[7],p.slides.items[9]];
const render=async(s,file)=>fs.writeFile(path.join(build,file),new Uint8Array(await (await s.export({format:'png',scale:1})).arrayBuffer()));
const msg=(s)=>s.text?.toString()??'';
const footers=[];
for (const slide of p.slides.items) {
  for (const shape of [...slide.shapes.items]) {
    const {left,top,width}=shape.position;
    if (left===72 && [619,631].includes(top) && width===1110) shape.delete();
  }
}
function removeTable(slide) {
  if (slide.tables.items.length!==1) throw Error('Expected one table on slide '+slide.slideNumber);
  slide.tables.deleteById(slide.tables.items[0].id);
  if (slide.tables.items.length!==0) throw Error('Table removal failed');
}
function addText(slide,text,position,fontSize,color,bold=false) {
  const shape=slide.shapes.add({geometry:'textbox',position,fill:'none',line:{fill:'none',width:0}});
  shape.text=text;
  shape.text.style={fontFamily:'Aptos',fontSize,color,bold};
  return shape;
}
async function addScreenshot(slide,file,alt,position) {
  const blob=await fs.readFile(path.join('C:/Users/kemal/AppData/Local/Temp',file));
  slide.images.add({blob,contentType:'image/png',alt,fit:'contain',position});
}
removeTable(model);
await addScreenshot(model,'codex-clipboard-3af989b5-cda2-4acd-be11-240f3fa5ad2f.png','12 katlı model değerlendirmesinin terminal çıktısı',{left:72,top:205,width:575,height:575*337/413});
const summary=model.shapes.items.find(sh=>msg(sh).startsWith('Her turda'));
summary.position={left:690,top:316,width:513,height:170};
summary.text='Her turda bir kesim tamamen testte tutuldu. Random Forest, riskli sınıfta en yüksek F1 skorunu (0,950) verdi.';

removeTable(uart);
const uartTitle=uart.shapes.items.find(sh=>msg(sh).startsWith('Muz denemeleri'));
for (const shape of [...uart.shapes.items]) {
  if (shape.id!==uartTitle.id && msg(shape)!=='10') shape.delete();
}
uartTitle.text='UART üzerinden sensör verisi';
await addScreenshot(uart,'codex-clipboard-dfa0d1f2-8730-43b1-b0b6-7e7f8b74e085.png','Hercules ekranında UART üzerinden alınan sensör ölçümleri',{left:72,top:146,width:562,height:562*560/625});
addText(uart,'Hercules ekranında beş MQ sensöründen gelen değerler ile BME280’in sıcaklık ve nem ölçümleri görüntülendi. Veriler UART üzerinden 115200 baud hızında alındı.',{left:682,top:294,width:500,height:180},26,'#173D37');
uart.speakerNotes.text='Hercules seri port ekranı, COM3 ve 115200 baud. Beş MQ kanalı ve BME280 ölçümleri görüntülendi.';

await (await PresentationFile.exportPptx(p)).save(path.join(build,'candidate.pptx'));
const reloaded=await PresentationFile.importPptx(await FileBlob.load(path.join(build,'candidate.pptx')));
if(reloaded.slides.items.length!==17) throw Error('Slide count mismatch');
for (const [index,slide] of reloaded.slides.items.entries()) await render(slide,'after-'+(index+1)+'.png');

