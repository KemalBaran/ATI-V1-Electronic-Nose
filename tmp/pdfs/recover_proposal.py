import json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
rows=[json.loads(l) for l in Path('C:/Users/kemal/.codex/sessions/2026/10/26/rollout-2026-10-26T17-35-23-01a178a3-31b9-79d2-a31c-501884212590.jsonl').open(encoding='utf-8')]
dest=root/'tmp/pdfs/proje_form';dest.mkdir(parents=True,exist_ok=True)
for i,name in [(407,'build_form.py'),(485,'revise_form.py')]:
 text=rows[i]['payload']['input']
 start=text.index('tools.apply_patch(')+len('tools.apply_patch(')
 patch,_=json.JSONDecoder().raw_decode(text[start:])
 content='\n'.join(line[1:] for line in patch.splitlines() if line.startswith('+'))+'\n'
 (dest/name).write_text(content,encoding='utf-8')
print('Recovered source files')
