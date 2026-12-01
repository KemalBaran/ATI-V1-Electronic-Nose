import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1119-907-0_26.1119.907.0_x64__3k8sg7r9htsxt/dependencies';
const {PresentationFile,FileBlob}=await import(pathToFileURL(rt+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const p=await PresentationFile.importPptx(await FileBlob.load('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx'));
console.log(await p.inspect({kind:'slide,textbox,shape',maxChars:30000}));
for(let i=0;i<p.slides.items.length;i++){
const b=await p.slides.items[i].export({format:'png',scale:1});
await fs.writeFile(`tmp/ati_v2_gelistirme/source-${i+1}.png`,new Uint8Array(await b.arrayBuffer()));
}
console.log('SLIDES',p.slides.items.length);
