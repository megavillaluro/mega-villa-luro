"""Sincronizacion 2021. Preserva metadatos existentes y acepta JSON sin 'teams'."""
import json,os,tempfile
from pathlib import Path
from probar_2021 import read
p=Path('datos_2021.json')
if not p.is_file():raise SystemExit('ERROR: Falta datos_2021.json en la raiz del repositorio')
original=json.loads(p.read_text(encoding='utf-8'))
if not isinstance(original,dict):raise SystemExit('ERROR: datos_2021.json no es un objeto JSON')
new,report=read()
updated=dict(original)
updated.update(new)
updated['temporada']=2021
# El Index necesita configuracion de equipos. Si falta, crearla sin tocar otros campos.
if not isinstance(updated.get('teams'),dict) or not updated['teams']:
 updated['teams']={
  'infantiles':{'name':'Mega Infantiles','color':'#F59E0B'},
  'blanco':{'name':'Mega Blanco','color':'#E5E7EB'},
  'negro':{'name':'Mega Negro','color':'#111827'},
  'rojo':{'name':'Mega Rojo','color':'#DC2626'},
  'violeta':{'name':'Mega Violeta','color':'#7C3AED'},
  'verde':{'name':'Mega Verde','color':'#16A34A'},
  'adultas':{'name':'Mega Adultas','color':'#EC4899'}
 }
 print('AVISO: se incorporo configuracion basica teams que faltaba en el JSON')
if updated==original:
 print('SIN CAMBIOS: datos_2021.json');raise SystemExit(0)
fd,tmp=tempfile.mkstemp(prefix='.datos_2021_',suffix='.json',dir='.')
try:
 with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(updated,f,ensure_ascii=False,indent=2);f.write('\n')
 os.replace(tmp,p)
finally:
 if os.path.exists(tmp):os.unlink(tmp)
print('PUBLICACION PREPARADA: datos_2021.json',report)
