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
const work=path.join(root,'tmp/ati_v1_literatur_kaynagi');
const file=path.join(root,'output/sunum/ATI_V1_Ilerleme_Sunumu_Yesil_Bolumler.pptx');
const bytes=await fs.readFile(file);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
await fs.writeFile(path.join(work,'original.pptx'),bytes,{flag:'wx'});
const deck=await PresentationFile.importPptx(await FileBlob.load(file));
const literature=deck.slides.items[3];
if(!literature.shapes.items.some(shape=>shape.text?.toString()==='Literatür taraması yaptık')) throw new Error('Expected literature slide');
function addText(value,left,width,height,size,color,bold){
  const box=literature.shapes.add({geometry:'textbox',position:{left,top:522,width,height},fill:'none',line:{fill:'none',width:0}});
  box.text=value;
  box.text.style={fontFamily:'Aptos',fontSize:size,color,bold};
}
addText('Dana eti veri setinin kaynağı',72,275,82,27,'#257966',true);
addText('Veri setini Dedy Rahman Wijaya yayımladı. Wijaya ve arkadaşları, veri setini 2022 tarihli makalelerinde tanıttı.',380,790,105,28,'#173D37',false);
literature.speakerNotes.text += '\nDana eti veri seti: Dedy Rahman Wijaya, Harvard Dataverse, https://doi.org/10.7910/DVN/XNFVTS. Veri setini tanıtan makale: Dedy Rahman Wijaya, Riyanarto Sarno, Enny Zulaika ve Farah Afianti (2022), https://doi.org/10.1186/s13104-022-06126-9.';
const candidatePath=path.join(work,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
const reopened=await PresentationFile.importPptx(await FileBlob.load(candidatePath));
for (const i of [3]){
  const s=reopened.slides.items[i];
  const image=await s.export({format:'png',scale:1});
  await fs.writeFile(path.join(work,`slide-${i+1}.png`),new Uint8Array(await image.arrayBuffer()));
}
const finalPath=path.join(work,'validated','ATI_V1_Ilerleme_Sunumu_Yesil_Bolumler.pptx');
await fs.mkdir(path.dirname(finalPath),{recursive:true});
const link=fs.link;
fs.link=async (from,to)=>{
  try{await link(from,to);}
  catch(e){if(e.code!=='EPERM'||to!==finalPath) throw e;await fs.copyFile(from,to,constants.COPYFILE_EXCL);}
};
const receipt=await finalizePresentation({
 workspaceDir:root,candidatePath,finalPath,pythonExecutable:rt+'/python/python.exe',
 integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit','--require-native-table-slide','6'],
 explicitTotalSlideCount:15,requiredNativeTableOwnerSlides:[6],
 fontPolicy:{basis:'reference',families:['Aptos'],referencePath:file,referenceSha256:hash(bytes)},
 verifyArtifactToolImport:true,receiptPath:path.join(work,'validation.json')
});
console.log(JSON.stringify({path:receipt.finalPath,slides:receipt.firstPartyImport.slideCount,findings:receipt.presentationLayout.findingCount}));


