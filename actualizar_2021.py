"""Sincroniza exclusivamente datos_2021.json; conserva metadatos del sitio."""
import json,os,tempfile
from pathlib import Path
from probar_2021 import read
p=Path('datos_2021.json')
if not p.is_file():raise SystemExit('ERROR: Falta datos_2021.json en la raiz del repositorio')
original=json.loads(p.read_text(encoding='utf-8'))
new,report=read()
if not isinstance(original.get('teams'),dict):raise SystemExit('ERROR: JSON actual sin configuracion teams')
updated=dict(original)
updated.update(new)
updated['temporada']=2021
if updated==original:
 print('SIN CAMBIOS: datos_2021.json');raise SystemExit(0)
fd,tmp=tempfile.mkstemp(prefix='.datos_2021_',suffix='.json',dir='.')
try:
 with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(updated,f,ensure_ascii=False,indent=2);f.write('\n')
 os.replace(tmp,p)
finally:
 if os.path.exists(tmp):os.unlink(tmp)
print('PUBLICACION PREPARADA: datos_2021.json',report)
