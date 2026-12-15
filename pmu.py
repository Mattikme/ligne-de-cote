"""Étude indépendante des courses R1C1 et R1C2. Python 3.11+."""
import datetime as dt
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

def fetch(url):
    for attempt in range(2):
        try:
            with urlopen(url,timeout=12) as res:
                return json.load(res)
        except OSError:
            if attempt: raise
            time.sleep(2)

def race(item):
    date,number=item
    row=dict(date=str(date),course=number)
    url=f'https://online.turfinfo.api.pmu.fr/rest/client/7/programme/{date:%d%m%Y}/R1/C{number}'
    try:
        race=fetch(url)
        if not race['arriveeDefinitive']: raise ValueError('Non définitif')
        runners=fetch(url+'/participants')['participants']
        refs=[]
        for h in runners:
            if h['statut']!='PARTANT':continue
            ref=h['dernierRapportReference']
            if ref['typePari']!='SIMPLE_GAGNANT' or ref['rapport']<1 or ref['dateRapport']>=race['heureDepart']:
                raise ValueError('Référence invalide')
            refs.append([ref['rapport'],h['numPmu'],h['nom'],ref['dateRapport']])
        if len(refs)<3: raise ValueError('Effectif insuffisant')
        pools=fetch(url+'/rapports-definitifs')
        pool=next(p for p in pools if p['typePari']=='SIMPLE_GAGNANT')
        if pool['rembourse'] or not pool['rapports']:raise ValueError('Remboursé ou absent')
        paid={int(r['combinaison']):r['dividendePourUnEuro'] for r in pool['rapports']}
        if set(paid)!={h['numPmu'] for h in runners if h.get('ordreArrivee')==1}:raise ValueError('Arrivée incohérente')
        place=next((p for p in pools if p['typePari']=='SIMPLE_PLACE' and not p['rembourse']),None)
        placed={int(r['combinaison']):r['dividendePourUnEuro'] for r in place['rapports']} if place else {}
        row.update(placed=placed,start=race['heureDepart'],discipline=race['discipline'],refs=sorted(refs)[:3],size=len(refs),paid=paid)
    except Exception as e:
        row['error']=type(e).__name__+' '+str(e)[:70]
    time.sleep(.25)
    return row

if __name__=='__main__':
    import sys
    hold='--validation' in sys.argv
    items=[(dt.date(2026,7 if hold else 1,1)+dt.timedelta(days=i),n) for i in range(153 if hold else 181) for n in [1,2]]
    with ThreadPoolExecutor(3) as pool, open('validation.jsonl' if hold else 'courses.jsonl','w') as f:
        for r in pool.map(race,items):
            print(json.dumps(r,ensure_ascii=False),file=f,flush=True)
