"""Lector exclusivo de la pestaña Base de Datos, temporada 2021."""
import csv,io,re,urllib.request,datetime,collections,os
SHEET='1nuuUWIriQy27Rq6H3mI0nF92m4SUaGmu6KQmTfiaqzI'; GID='1809486202'
TEAMS=('infantiles','blanco','negro','rojo','violeta','verde','adultas')
def txt(x): return str(x or '').strip()
def team(x):
 s=txt(x).lower()
 for k in ('infantiles','violeta','rojo','negro','blanco','verde','adultas'):
  if k in s:return k
 return None
def date(x):
 x=txt(x)
 if not x:return None
 for fmt in ('%d/%m/%Y','%d/%m/%y','%Y-%m-%d','%d/%m','%Y-%m-%d %H:%M:%S'):
  try:
   d=datetime.datetime.strptime(x,fmt)
   if fmt=='%d/%m':d=d.replace(year=2021)
   return d.strftime('%d/%m/%Y')
  except ValueError:pass
 return None
def number(x):
 s=txt(x).replace(',','.')
 if not re.fullmatch(r'\d+(?:\.0+)?',s):return None
 return int(float(s))
def read():
 path=os.getenv('CSV_LOCAL')
 if path:
  with open(path,encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
 else:
  url=f'https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv&gid={GID}'
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=45) as response:
   raw=response.read().decode('utf-8-sig')
  if raw.lstrip().lower().startswith(('<!doctype','<html')):raise ValueError('Google devolvio HTML, revisar permisos y gid')
  rows=list(csv.reader(io.StringIO(raw)))
 if len(rows)<2 or len(rows[0])<17:raise ValueError('CSV incompleto o columnas incorrectas')
 matches={k:[] for k in TEAMS}; roster={k:{} for k in TEAMS}; invalid=[]; attended=absent=0
 for n,row in enumerate(rows[1:],2):
  r=(row+['']*19)[:19]
  if txt(r[6]) and team(r[1]) and date(r[0]):
   t=team(r[1]); val=number(r[7]); status=txt(r[7]).upper()
   if val is not None:
    attended+=1; cat=txt(r[5]); name=txt(r[6]); group=roster[t].setdefault(cat,{})
    if name not in group:group[name]=[name,0,0]
    group[name][1]+=1;group[name][2]+=val
   elif status in ('NO','LES'):absent+=1
   elif status:invalid.append(f'Fila {n}: asistencia/goles {status!r}')
  elif txt(r[6]) and team(r[1]) and txt(r[0]):invalid.append(f'Fila {n}: fecha de jugador invalida')
  if any(txt(r[j]) for j in (9,10,13,14,15,16)):
   # Ignore auxiliary fixture notes; only rows with a known team and/or numeric scores qualify.
   t=team(r[10]); gf=number(r[15]);gc=number(r[16]);d=date(r[9])
   if t and (gf is not None or gc is not None or d):
    if not (d and gf is not None and gc is not None and txt(r[13]) and txt(r[14])):
     invalid.append(f'Fila {n}: resultado incompleto')
    else:
     matches[t].append([d,txt(r[11]),txt(r[13]),txt(r[14]),gf,gc,txt(r[17]) or ('G' if gf>gc else 'P' if gf<gc else 'E')])
 if invalid:raise ValueError('; '.join(invalid[:12]))
 count=sum(map(len,matches.values()))
 if count<1 or attended<1:raise ValueError(f'Datos insuficientes: partidos={count} participaciones={attended}')
 roster={t:{c:sorted(v.values(),key=lambda a:a[0].casefold()) for c,v in cats.items()} for t,cats in roster.items()}
 print(f'DIAGNOSTICO 2021: partidos={count} participaciones={attended} ausencias={absent}')
 return {'matches':matches,'roster':roster}, {'partidos':count,'participaciones':attended,'ausencias_NO_LES':absent}
if __name__=='__main__':print(read()[1])
