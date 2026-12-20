#!/usr/bin/env python3
"""Actualiza solo nombres de 2024 cuando los totales y partidos permanecen iguales."""
import collections,json,os
from pathlib import Path
import probar_2024
ROOT=Path(__file__).resolve().parent
BASE=ROOT/'datos_2024.json'
if not BASE.is_file():raise SystemExit('ERROR: falta datos_2024.json')
old=json.loads(BASE.read_text(encoding='utf-8'))
if old.get('temporada') not in (None,2024):raise SystemExit('ERROR: temporada incorrecta')
os.environ['BASELINE']=str(BASE)
os.environ['OUTPUT_DIR']=str(ROOT/'salida_prueba_2024')
probar_2024.run()
new=json.loads((ROOT/'salida_prueba_2024'/'datos_2024_prueba.json').read_text(encoding='utf-8'))
def matches(d):
 def key(m):
  m=list(m)
  m[1]=str(m[1]).strip().casefold().removeprefix('liga ')
  return tuple(m)
 return {t:collections.Counter(key(m) for m in d['matches'].get(t,[])) for t in probar_2024.TEAMS}
def totals(d):return {t:(sum(int(p[1]) for rs in d['roster'].get(t,{}).values() for p in rs),sum(int(p[2]) for rs in d['roster'].get(t,{}).values() for p in rs)) for t in probar_2024.TEAMS}
if matches(old)!=matches(new):raise SystemExit('BLOQUEADO: cambiaron partidos, resultados o categorias')
if totals(old)!=totals(new):raise SystemExit('BLOQUEADO: cambiaron participaciones o goles por tira')
if old['roster']==new['roster']:print('Sin cambios en 2024')
else:
 old['roster']=new['roster']
 BASE.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Actualizado datos_2024.json: solo registros de jugadores')
