import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const rt='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies';
process.env.RUNTIME_NODE_MODULES=rt+'/node/node_modules';
const skill='C:/Users/kemal/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const {finalizePresentation}=await import(pathToFileURL(skill+'/container_tools/artifact_tool_utils.mjs'));
const build=path.resolve('tmp/ati_v2_gelistirme/short_revision');
const tables=[6,8,10,12];
const finalPath=path.resolve('tmp/ati_v2_gelistirme/short_revision/delivery/validated.pptx');
try {
const result=await finalizePresentation({workspaceDir:process.cwd(),candidatePath:path.join(build,'candidate.pptx'),finalPath,pythonExecutable:rt+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tables.flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:tables,fontPolicy:{basis:'reference',families:['Aptos'],referencePath:path.resolve('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx'),referenceSha256:createHash('sha256').update(await fs.readFile('bulunan_eski_sunumlar/ATI_V2_2026-10-21_B.pptx')).digest('hex')},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
console.log(JSON.stringify(result)); } catch(e) { console.error(e); await fs.writeFile(path.join(build,'error.json'),JSON.stringify(e,Object.getOwnPropertyNames(e),2)); }