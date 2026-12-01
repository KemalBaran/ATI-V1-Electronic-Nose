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
const work=path.join(root,'tmp/ati_v1_wording');
const file=path.join(root,'output/sunum/ATI_V1_Ilerleme_Sunumu_Yesil_Bolumler.pptx');
const bytes=await fs.readFile(file);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
await fs.writeFile(path.join(work,'original.pptx'),bytes,{flag:'wx'});
const deck=await PresentationFile.importPptx(await FileBlob.load(file));
function replace(index,before,after) {
  const matches=deck.slides.items[index].shapes.items.filter(shape=>shape.text?.toString().startsWith(before));
  if(matches.length!==1) throw new Error('Expected one matching text box: '+before);
  const box=matches[0];
  const full=box.text.toString();
  box.text.replace(before,after);
  if(box.text.toString()!==full.replace(before,after)) throw new Error('Text update failed: '+before);
}
replace(4,'Veri setini bulduk ve inceledik','Veri setini bulma ve inceleme');
replace(7,'STM32 üzerinden sensör verilerini okuduk','STM32 üzerinden sensör verilerini okuma');
replace(12,'Sensörlerin içindeki ısıtıcılar akım çekiyor. Beş sensör birlikte çalıştığında beslemenin kararlı kalması için ısıtıcıları','Sensörlerin içindeki ısıtıcı bobinler akım çekiyor. Beş sensör birlikte çalıştığında beslemenin kararlı kalması için bobinleri');
const candidatePath=path.join(work,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
const reopened=await PresentationFile.importPptx(await FileBlob.load(candidatePath));
for (const i of [4,7,12]){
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

