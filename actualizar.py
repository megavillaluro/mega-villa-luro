#!/usr/bin/env python3
"""Actualiza exclusivamente datos.json; no publica el CSV crudo."""
import csv,io,json,os,re,sys,urllib.request,collections,datetime,pathlib
URL='https://docs.google.com/spreadsheets/d/1Ni9Pf4Umt2EAGOPTcWV2NYM7ujKgqu1y8GlIaV9HP7c/export?format=csv&gid=1912888925'
TEAMS={'Mega Rojo':'rojo','Mega Blanco':'blanco','Mega Negro':'negro','Mega Violeta':'violeta','Mega Verde':'verde','Mega Adultas':'adultas','Mega Peques':'infantiles'}
ROOT=pathlib.Path(__file__).resolve().parent

def date(s):
 s=str(s or '').strip();m=re.match(r'^(\d{4})-(\d{1,2})-(\d{1,2})',s)
 if m:return f'{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}'
 m=re.fullmatch(r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',s)
 if m:return f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}'
 return None

def category(s):
 s=str(s or '').strip();return s[:-2] if re.fullmatch(r'\d{4}\.0',s) else s

def number(s):
 s=str(s or '').strip();return int(s.replace(',','.').split('.')[0]) if re.fullmatch(r'\d+(?:[.,]0+)?',s) else None

def build(text,old):
 rows=list(csv.reader(io.StringIO(text.lstrip('\ufeff'))));assert rows and len(rows[0])>=17,'CSV sin columnas requeridas'
 h=rows[0];assert h[0].strip().upper()=='FECHA' and h[7].strip().upper()=='GOL' and h[15].strip().upper()=='GF' and h[16].strip().upper()=='GC','Encabezados incompatibles'
 matches={v:[] for v in TEAMS.values()}; roster={v:collections.defaultdict(dict) for v in TEAMS.values()}; mapping=collections.defaultdict(set);errors=[];absences=0
 for r in rows[1:]:
  r=r+['']*max(0,17-len(r));d=date(r[0]);t=TEAMS.get(r[1].strip())
  if d and t and r[4].strip() and r[5].strip():mapping[(d,r[4].strip().casefold(),category(r[5]))].add(t)
 for i,r in enumerate(rows[1:],2):
  r=r+['']*max(0,17-len(r));d=date(r[0]);t=TEAMS.get(r[1].strip())
  if d and t and r[6].strip() and r[5].strip():
   raw=r[7].strip().upper();n=number(raw)
   if raw in ('NO','LES'):absences+=1
   elif n is None:errors.append(f'Fila {i}: GOL inválido {raw!r}')
   else:
    c=category(r[5]);name=r[6].strip();entry=roster[t][c].setdefault(name,[name,0,0]);entry[1]+=1;entry[2]+=n
  md=date(r[9]);teamname=r[10].strip()
  if md and teamname and r[14].strip():
   gf,gc=number(r[15]),number(r[16]);c=category(r[14]);rival=r[13].strip()
   if gf is None or gc is None:errors.append(f'Fila {i}: resultado inválido');continue
   team=TEAMS.get(teamname)
   if not team and teamname=='Mega Villa Luro':
    choices=mapping[(md,rival.casefold(),c)]
    if len(choices)==1:team=next(iter(choices))
   if not team:errors.append(f'Fila {i}: tira sin asignar {md} {rival} {c}');continue
   matches[team].append([md,r[11].strip(),rival,c,gf,gc,'G' if gf>gc else 'P' if gf<gc else 'E'])
 if errors:raise ValueError('Inconsistencias: '+str(len(errors))+'\n'+'\n'.join(errors[:25]))
 total=sum(map(len,matches.values()));assert total>=600,f'Solo {total} partidos, posible exportación incompleta'
 assert all(matches[t] for t in matches),'Faltan tiras completas'
 new={'teams':old['teams'],'matches':{},'roster':{}}
 for t in matches:
  new['matches'][t]=sorted(matches[t],key=lambda x:(x[0],x[3],x[2]))
  new['roster'][t]={c:sorted(d.values(),key=lambda x:(-x[2],-x[1],x[0])) for c,d in roster[t].items()}
 print(f'{total} partidos, {sum(x[1] for t in new["roster"].values() for a in t.values() for x in a)} apariciones, {absences} ausencias')
 return new

def main():
 if len(sys.argv)>1: text=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8-sig')
 else:
  req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0 (compatible; MegaVillaLuroUpdater/1.0)'})
  with urllib.request.urlopen(req,timeout=45) as response:
   raw=response.read(8_000_001)
   if len(raw)>8_000_000:raise ValueError('CSV demasiado grande')
   text=raw.decode('utf-8-sig')
  if text.lstrip().lower().startswith(('<!doctype html','<html')):raise ValueError('Google devolvió HTML, no CSV. Revisar permisos.')
 path=ROOT/'datos.json';old=json.loads(path.read_text(encoding='utf8'));new=build(text,old)
 new['actualizado_en']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
 path.write_text(json.dumps(new,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
if __name__=='__main__':main()
