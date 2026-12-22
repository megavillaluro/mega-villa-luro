"""Sincroniza exclusivamente datos_2020.json sin afectar otros anos."""
import json,os,tempfile
from pathlib import Path
from probar_2020 import read
p=Path('datos_2020.json')
original=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
if not isinstance(original,dict):raise SystemExit('ERROR: datos_2020.json debe ser un objeto')
new,report=read();updated=dict(original);updated.update(new);updated['temporada']=2020
updated.setdefault('fuente','Google Sheets 2020')
if not isinstance(updated.get('teams'),dict) or not updated['teams']:
 updated['teams']={
 'infantiles':{'name':'Mega Infantiles','color':'#F59E0B'},'blanco':{'name':'Mega Blanco','color':'#E5E7EB'},
 'negro':{'name':'Mega Negro','color':'#111827'},'rojo':{'name':'Mega Rojo','color':'#DC2626'},
 'violeta':{'name':'Mega Violeta','color':'#7C3AED'},'verde':{'name':'Mega Verde','color':'#16A34A'},
 'adultas':{'name':'Mega Adultas','color':'#EC4899'}}
if updated==original:print('SIN CAMBIOS: datos_2020.json');raise SystemExit(0)
fd,tmp=tempfile.mkstemp(prefix='.datos_2020_',suffix='.json',dir='.')
try:
 with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(updated,f,ensure_ascii=False,indent=2);f.write('\n')
 os.replace(tmp,p)
finally:
 if os.path.exists(tmp):os.unlink(tmp)
print('PUBLICACION PREPARADA: datos_2020.json',report)
