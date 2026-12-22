"""Lee exclusivamente Base de Datos 2020. Sin tira en origen: Mega Rojo provisional."""
import csv,io,os,re,datetime,urllib.request
SHEET='1_CMmBSZpIqSEcHy_Lvl8APD032L0ortFygvjBDDAlk8';GID='643375729'
TEAMS=('infantiles','blanco','negro','rojo','violeta','verde','adultas')
def text(v):return str(v if v is not None else '').strip()
def dt(v):
 s=text(v)
 for fmt in ('%d/%m/%Y','%Y-%m-%d','%d/%m/%y','%d/%m','%Y-%m-%d %H:%M:%S'):
  try:
   d=datetime.datetime.strptime(s,fmt)
   if fmt=='%d/%m':d=d.replace(year=2020)
   return d.strftime('%Y-%m-%d')
  except ValueError:pass
 return None
def num(v):
 s=text(v).replace(',','.')
 return int(float(s)) if re.fullmatch(r'\d+(?:\.0+)?',s) else None
def read():
 path=os.getenv('CSV_LOCAL')
 if path:
  with open(path,encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
 else:
  url=f'https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv&gid={GID}'
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=45) as response:raw=response.read().decode('utf-8-sig')
  if raw.lstrip().lower().startswith(('<html','<!doctype')):raise ValueError('Google devolvio HTML; revisar acceso y gid')
  rows=list(csv.reader(io.StringIO(raw)))
 if len(rows)<2 or len(rows[0])<17:raise ValueError('Columnas insuficientes en Base de Datos 2020')
 matches={k:[] for k in TEAMS};roster={k:{} for k in TEAMS};invalid=[];attendance=absences=0
 for n,row in enumerate(rows[1:],2):
  r=(row+['']*18)[:18]
  if text(r[5]) and (text(r[0]) or text(r[6])):
   d=dt(r[0]);g=num(r[6]);status=text(r[6]).upper()
   if not d:invalid.append(f'Fila {n}: fecha de jugador invalida')
   elif g is not None:
    attendance+=1;cat=text(r[4]);name=text(r[5]);group=roster['rojo'].setdefault(cat,{})
    if name not in group:group[name]=[name,0,0]
    group[name][1]+=1;group[name][2]+=g
   elif status in ('NO','LES'):absences+=1
   elif status:invalid.append(f'Fila {n}: asistencia/goles no reconocidos')
  if text(r[8]) or text(r[13]) or text(r[14]):
   d=dt(r[8]);gf=num(r[13]);gc=num(r[14])
   if d or gf is not None or gc is not None:
    if not (d and gf is not None and gc is not None and text(r[11]) and text(r[12])):invalid.append(f'Fila {n}: partido incompleto')
    else:matches['rojo'].append([d,text(r[10]),text(r[11]),text(r[12]),gf,gc,text(r[15]) or ('G' if gf>gc else 'P' if gf<gc else 'E')])
 if invalid:raise ValueError('; '.join(invalid[:12]))
 if not matches['rojo'] or not attendance:raise ValueError(f'Datos insuficientes: partidos={len(matches["rojo"])} participaciones={attendance}')
 roster={t:{cat:sorted(group.values(),key=lambda x:x[0].casefold()) for cat,group in cats.items()} for t,cats in roster.items()}
 report={'partidos':len(matches['rojo']),'participaciones':attendance,'ausencias_NO_LES':absences}
 print('DIAGNOSTICO 2020:',report,'tira provisional=rojo')
 return {'matches':matches,'roster':roster},report
if __name__=='__main__':read()
