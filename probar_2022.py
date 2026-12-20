#!/usr/bin/env python3
"""Lectura de Google Sheets 2022, sin publicar cambios."""
import csv,json,os,re,sys,urllib.request
from pathlib import Path
from collections import defaultdict
from datetime import datetime
ID='1d64oOg8f22Ozvx4430vEbyadwA9tuHrHrUxIg-90-48'
GID='1809486202'
TEAMS=('infantiles','blanco','negro','rojo','violeta','verde','adultas')
URL=f'https://docs.google.com/spreadsheets/d/{ID}/export?format=csv&gid={GID}'
def team(v):
 s=str(v or '').casefold()
 return next((t for t in TEAMS if t in s),None)
def team22(v,category):
 s=str(v or '').casefold().strip(); c=str(category or '').casefold()
 if 'infantil' in s:return 'infantiles'
 if 'adulta' in s or 'nenas' in c or 'femen' in c:return 'adultas'
 if 'violeta' in s or 'cafi' in s or 'uefi' in s:return 'violeta'
 if 'negro' in s or s.startswith('b '):return 'negro'
 if 'rojo' in s or s.startswith('a ') or 'lo celso' in s or 'paredes' in s:return 'rojo'
 return None
def cat(v):
 s=str(v or '').strip()
 return re.sub(r'\.0$','',s) if re.fullmatch(r'\d+\.0',s) else s
def iso(v):
 s=str(v or '').strip()
 if not s:return None
 if re.fullmatch(r'\d{1,2}/\d{1,2}',s):s+='/2022'
 s=s.replace('T',' ').split(' ')[0]
 for fmt in ('%d/%m/%Y','%Y-%m-%d','%d/%m/%y','%m/%d/%Y','%d-%m-%Y','%Y/%m/%d'):
  try:return datetime.strptime(s,fmt).date().isoformat()
  except ValueError:pass
 # Google Sheets puede exportar fechas como numero serial.
 if re.fullmatch(r'\d{5}(?:\.0+)?',s):
  from datetime import timedelta
  d=(datetime(1899,12,30)+timedelta(days=float(s))).date()
  if d.year==2022:return d.isoformat()
 return None
def num(v):
 s=str(v or '').strip()
 return int(float(s)) if re.fullmatch(r'\d+(?:\.0+)?',s) else None
def run():
 output=Path(os.getenv('OUTPUT_DIR','salida_prueba_2022'));output.mkdir(parents=True,exist_ok=True)
 src=os.getenv('CSV_LOCAL')
 if src:text=Path(src).read_text(encoding='utf-8-sig')
 else:
  req=urllib.request.Request(URL,headers={'User-Agent':'MegaVillaLuro-Auditoria/1.0'})
  with urllib.request.urlopen(req,timeout=35) as r:text=r.read().decode('utf-8-sig')
 if '<html' in text[:500].lower():raise ValueError('Google devolvio HTML; comprobar acceso')
 rows=list(csv.reader(text.splitlines()))
 if not rows or max(map(len,rows))<18:raise ValueError('Se esperaban columnas A:R')
 matches={t:[] for t in TEAMS};players={t:defaultdict(lambda:defaultdict(lambda:[0,0])) for t in TEAMS}
 problems=[];absences=0;participations=0
 for n,row in enumerate(rows,1):
  r=row+['']*max(0,18-len(row))
  dt=iso(r[0]);t=team22(r[1],r[5]);name=r[6].strip();g=r[7].strip()
  if n>2 and r[6].strip() and r[1].strip() and (not dt or not t):problems.append(f'Fila {n}: jugador sin fecha/tira valida')
  if dt and t and name:
   val=num(g)
   if val is not None:
    a=players[t][cat(r[5])][name];a[0]+=1;a[1]+=val;participations+=1
   elif g.upper() in ('NO','LES'):absences+=1
   else:problems.append(f'Fila {n}: asistencia/goles no reconocidos')
  dt=iso(r[9]);t=team22(r[10],r[14]);gf=num(r[15]);gc=num(r[16])
  if n>2 and (r[15].strip() or r[16].strip()) and (not dt or not t):problems.append(f'Fila {n}: partido sin fecha/tira valida')
  if dt and t:
   if gf is None or gc is None:problems.append(f'Fila {n}: resultado no numerico')
   else:matches[t].append([dt,r[11].strip(),r[13].strip(),cat(r[14]),gf,gc,'G' if gf>gc else 'P' if gf<gc else 'E'])
 if problems:raise ValueError('; '.join(problems[:8]))
 total=sum(map(len,matches.values()))
 if total<1 or participations<1:
  print('DIAGNOSTICO: partidos=',total,'participaciones=',participations,'primeras fechas A/J=',[(r[0] if len(r)>0 else '',r[9] if len(r)>9 else '') for r in rows[2:6]],file=sys.stderr)
  raise ValueError('Datos insuficientes: revisar formato de fechas o gid de la pestaña')
 baseline=Path(os.getenv('BASELINE','datos_2022.json'))
 old=json.loads(baseline.read_text(encoding='utf-8')) if baseline.exists() else None
 if not old or not old.get('teams'):raise ValueError('Falta datos_2022.json de referencia')
 roster={t:{c:[[name,*values] for name,values in sorted(p.items())] for c,p in players[t].items()} for t in TEAMS}
 result={'temporada':2022,'fuente':'Google Sheets 2022 | Base de Datos','teams':old['teams'],'matches':matches,'roster':roster}
 (output/'datos_2022_prueba.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 summary={'temporada':2022,'partidos':total,'por_tira':{t:len(matches[t]) for t in TEAMS},'participaciones':participations,'ausencias_NO_LES':absences,'comparacion_partidos':{t:{'actual':len(old['matches'].get(t,[])),'prueba':len(matches[t])} for t in TEAMS}}
 (output/'informe_2022.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':
 try:run()
 except Exception as exc:print('ERROR:',exc,file=sys.stderr);sys.exit(1)
