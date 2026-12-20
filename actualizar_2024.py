#!/usr/bin/env python3
"""Sincronizacion completa de 2024 desde Google Sheets; conserva metadatos."""
import json, os, tempfile
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import probar_2024

TARGET=Path('datos_2024.json')
def metrics(data):
    matches=data['matches']; roster=data['roster']
    return {'partidos':sum(len(v) for v in matches.values()),
            'participaciones':sum(int(p[1]) for cats in roster.values() for entries in cats.values() for p in entries),
            'goles_individuales':sum(int(p[2]) for cats in roster.values() for entries in cats.values() for p in entries)}
def main():
    if not TARGET.is_file():raise ValueError('Falta datos_2024.json')
    old=json.loads(TARGET.read_text(encoding='utf-8'))
    os.environ['BASELINE']=str(TARGET)
    os.environ['OUTPUT_DIR']=tempfile.mkdtemp(prefix='mega2024_')
    probar_2024.run()
    generated=json.loads((Path(os.environ['OUTPUT_DIR'])/'datos_2024_prueba.json').read_text(encoding='utf-8'))
    before,after=metrics(old),metrics(generated)
    print('ANTES:',before,'DESPUES:',after)
    if after['partidos']<1 or after['participaciones']<1:raise ValueError('Base vacia; no se publica')
    new=dict(old)
    new['matches']=generated['matches']
    new['roster']=generated['roster']
    new['fuente']=generated['fuente']
    # No actualizar fecha si no cambiaron los datos.
    if all(new.get(k)==old.get(k) for k in ('matches','roster','fuente')):
        print('SIN CAMBIOS; se conserva el JSON actual')
        return
    new['actualizado_en']=datetime.now(timezone.utc).isoformat(timespec='seconds')
    fd,tmp=tempfile.mkstemp(prefix='.datos_2024_',suffix='.tmp',dir='.')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(new,f,ensure_ascii=False,indent=2)
            f.write('\n')
            f.flush();os.fsync(f.fileno())
        os.replace(tmp,TARGET)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    print('PUBLICACION PREPARADA: datos_2024.json')
if __name__=='__main__':
    main()
