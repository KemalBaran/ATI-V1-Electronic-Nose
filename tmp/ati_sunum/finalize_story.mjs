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
const r=await finalizePresentation({workspaceDir:root,candidatePath:path.join(build,'story_candidate.pptx'),finalPath:path.join(out,'ATI_Proje_Sureci.pptx'),pythonExecutable:runtime+'/python/python.exe',integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','8'],explicitTotalSlideCount:11,requiredNativeTableOwnerSlides:[8],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:'design',families:['Arial']},verifyArtifactToolImport:true,receiptPath:path.join(build,'story_validation_final.json')});
console.log(JSON.stringify({finalPath:r.finalPath,slides:r.firstPartyImport.slideCount,layout:r.presentationLayout.findingCount}));



