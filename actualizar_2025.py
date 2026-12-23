#!/usr/bin/env python3
"""Sincroniza 2025. Autoriza solo cambios de partidos confirmados por Gregorio."""
import collections
import json
import os
from pathlib import Path
import probar_2025

ROOT = Path(__file__).resolve().parent
BASE = ROOT / 'datos_2025.json'
if not BASE.is_file():
    raise SystemExit('ERROR: falta datos_2025.json')
old = json.loads(BASE.read_text(encoding='utf-8'))
if old.get('temporada') not in (None, 2025):
    raise SystemExit('ERROR: temporada incorrecta')
os.environ['BASELINE'] = str(BASE)
os.environ['OUTPUT_DIR'] = str(ROOT / 'salida_prueba_2025')
probar_2025.run()
new = json.loads((ROOT / 'salida_prueba_2025' / 'datos_2025_prueba.json').read_text(encoding='utf-8'))
TEAMS = probar_2025.TEAMS

def match_set(data):
    return {t: collections.Counter(tuple(m) for m in data['matches'].get(t, [])) for t in TEAMS}

def totals(data):
    return {t: (sum(int(p[1]) for rs in data['roster'].get(t, {}).values() for p in rs),
                sum(int(p[2]) for rs in data['roster'].get(t, {}).values() for p in rs)) for t in TEAMS}

# La lista exacta de cambios aprobados. No autoriza cambios adicionales.
def m(date, comp, rival, cat, gf, gc):
    result = 'G' if gf > gc else ('P' if gf < gc else 'E')
    return (date, comp, rival, cat, gf, gc, result)

approved_removed = {
    'rojo': [m('2025-10-04','Amistoso','Alvear Club','2018',3,0)],
    'blanco': [m('2025-11-29','EFA','Club Leones','2016',2,4),
               m('2025-12-06','EFA','Club Leones','2016',1,5)],
    'violeta': [m('2025-03-15','Amistoso','CA Huracán','FF 2014/2015',3,1),
                m('2025-06-14','Amistoso','El Semillero','FF 2016/2017',2,0)],
}
approved_added = {
    'infantiles': [m('2025-10-04','Amistoso','Alvear Club','2018',3,0)],
    'blanco': [m('2025-11-29','EFA','Club Leones','2017',2,4)],
    'violeta': [m('2025-03-15','Amistoso','CA Huracán','FF 2015/2016',3,1),
                m('2025-06-14','Amistoso','El Semillero','FF 2015/2016',2,0)],
}
old_matches, new_matches = match_set(old), match_set(new)
removed = {t: old_matches[t] - new_matches[t] for t in TEAMS}
added = {t: new_matches[t] - old_matches[t] for t in TEAMS}
expected_removed = {t: collections.Counter(approved_removed.get(t, [])) for t in TEAMS}
expected_added = {t: collections.Counter(approved_added.get(t, [])) for t in TEAMS}
if any(removed[t] != expected_removed[t] or added[t] != expected_added[t] for t in TEAMS):
    if any(removed[t] or added[t] for t in TEAMS):
        raise SystemExit('BLOQUEADO: cambios de partidos distintos de los cinco casos aprobados. Revisar antes de publicar.')
    print('Los cambios de partidos aprobados ya estan incorporados.')
else:
    print('Cambios de partidos confirmados: coincidencia exacta.')

before, after = totals(old), totals(new)
# Permite correcciones de nombres sin variar totales; la discrepancia de 1 PJ
# detectada en el diagnostico se revisa por separado y no se publica a ciegas.
# Excepcion confirmada: se elimino el registro incompleto ", Samantha"
# (1 PJ, 0 goles) de Mega Violeta, categoria FF 2011/2012.
expected_after = dict(before)
expected_after['violeta'] = (before['violeta'][0] - 1, before['violeta'][1])
if before != after and after != expected_after:
    print('Totales anteriores:', before)
    print('Totales propuestos:', after)
    raise SystemExit('BLOQUEADO: variaciones de PJ o goles distintas de la baja confirmada de Samantha.')
if after == expected_after and before != after:
    old_entry = [p for p in old['roster'].get('violeta', {}).get('FF 2011/2012', []) if str(p[0]).strip() == ', Samantha']
    new_entry = [p for p in new['roster'].get('violeta', {}).get('FF 2011/2012', []) if str(p[0]).strip() == ', Samantha']
    if len(old_entry) != 1 or int(old_entry[0][1]) != 1 or int(old_entry[0][2]) != 0 or new_entry:
        raise SystemExit('BLOQUEADO: no se pudo comprobar la baja exacta de Samantha.')
    print('Baja confirmada: registro incompleto de Samantha, 1 PJ y 0 goles.')
updated = {**old, 'matches': new['matches'], 'roster': new['roster']}
if updated['matches'] == old['matches'] and updated['roster'] == old['roster']:
    print('Sin cambios para publicar en 2025.')
else:
    BASE.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Actualizado datos_2025.json: partidos aprobados y nombres; protecciones activas.')
