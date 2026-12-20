#!/usr/bin/env python3
"""Sincroniza solo datos_2025.json. Falla cerrado ante cambios estadisticos."""
import collections
import json
import os
from pathlib import Path
import probar_2025

ROOT=Path(__file__).resolve().parent
BASE=ROOT/'datos_2025.json'
if not BASE.is_file():
    raise SystemExit('ERROR: falta datos_2025.json; no se publica nada')
old=json.loads(BASE.read_text(encoding='utf-8'))
if old.get('temporada') not in (None,2025):
    raise SystemExit('ERROR: temporada incorrecta en datos_2025.json')
# El lector probado lee Sheets y genera un JSON aislado.
os.environ['BASELINE']=str(BASE)
os.environ['OUTPUT_DIR']=str(ROOT/'salida_prueba_2025')
probar_2025.run()
new=json.loads((ROOT/'salida_prueba_2025'/'datos_2025_prueba.json').read_text(encoding='utf-8'))

def match_set(data):
    return {t:collections.Counter(tuple(m) for m in data['matches'].get(t,[])) for t in probar_2025.TEAMS}

def totals(data):
    return {t:(sum(int(p[1]) for rs in data['roster'].get(t,{}).values() for p in rs),
               sum(int(p[2]) for rs in data['roster'].get(t,{}).values() for p in rs))
            for t in probar_2025.TEAMS}

if match_set(old)!=match_set(new):
    raise SystemExit('BLOQUEADO: cambiaron partidos, resultados o categorias. Revisar antes de publicar.')
if totals(old)!=totals(new):
    raise SystemExit('BLOQUEADO: cambiaron participaciones o goles por tira. Revisar antes de publicar.')
# Conserva exactamente la configuracion visual y los metadatos originales.
new={**old,'roster':new['roster']}
# Evita commits sin cambios; JSON legible para auditoria.
if old['roster']==new['roster']:
    print('Sin cambios en nombres ni estadisticas de 2025.')
else:
    BASE.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Actualizado datos_2025.json: solo registros de jugadores; resultados intactos.')
