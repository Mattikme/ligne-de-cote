"""Reproduire l'étude PMU en ligne et Ligue 1. Python 3.10+."""
import datetime as dt
import json
import time
import urllib.request
from pathlib import Path

def read(url):
    with urllib.request.urlopen(url,timeout=12) as res:
        return json.load(res)

def race(day):
    url='https://online.turfinfo.api.pmu.fr/rest/client/7/programme/'+day.strftime('%d%m%Y')+'/R1/C1'
    race=read(url)
    assert race['arriveeDefinitive']
    horses=[h for h in read(url+'/participants')['participants'] if h['statut']=='PARTANT']
    assert len(horses)>1
    def key(h):
        ref=h['dernierRapportReference']
        assert ref['typePari']=='SIMPLE_GAGNANT' and ref['dateRapport']<race['heureDepart'] and ref['rapport']>=1
        return ref['rapport'],h['numPmu']
    chosen=min(horses,key=key)
    pool=next(p for p in read(url+'/rapports-definitifs') if p['typePari']=='SIMPLE_GAGNANT')
    assert not pool['rembourse'] and pool['rapports']
    payouts={int(r['combinaison']):r['dividendePourUnEuro'] for r in pool['rapports']}
    assert all(any(h['numPmu']==winner and h.get('ordreArrivee')==1 for h in horses) for winner in payouts)
    payout=payouts.get(chosen['numPmu'],0)
    return [day.isoformat(),chosen['numPmu'],key(chosen)[0],'/'.join(map(str,payouts)),payout]

if __name__=='__main__':
    matches=read('https://raw.githubusercontent.com/openfootball/football.json/master/2024-25/fr.1.json')['matches']
    sport=sorted([[m['date'],m['team1'],m['team2'],*m['score']['ft']] for m in matches])
    assert len(sport)==306
    turf=[]
    skipped={}
    for i in range(90):
        day=dt.date(2025,4,1)+dt.timedelta(days=i)
        try:
            turf.append(race(day))
        except Exception as e:
            skipped[str(day)]=type(e).__name__
        time.sleep(.25)
    print(len(turf),sum(r[-1]-100 for r in turf),skipped)
    Path('etude.json').write_text(json.dumps(dict(sport=sport,turf=turf,skipped=skipped),ensure_ascii=False))
