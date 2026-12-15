"""Modèle chronologique et tests des cinq règles PMU."""
from strategies import candidate, turf_calibration, half_time
import json, math, random
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo
PARIS=ZoneInfo('Europe/Paris')

def probs(x,y):
    # Deux Poisson indépendantes, normalisation après troncature
    def pmf(rate):
        p=[math.exp(-rate)]
        for i in range(1,21):p.append(p[-1]*rate/i)
        return p
    values=[0.,0.,0.]
    for i,a in enumerate(pmf(x)):
        for j,b in enumerate(pmf(y)):
            values[0 if i>j else 1 if i==j else 2]+=a*b
    return [v/sum(values) for v in values]

def predict(history,day,a,b):
    # Pondération temporelle. Aucune rencontre du jour de prévision.
    sample=[r for r in history if r[0]<day]
    today=date.fromisoformat(day)
    freq=[0,0,0]
    accum=[[0.,0.,0.] for _ in range(3)]
    for d,home,away,h,v in sample:
        w=2**(-(today-date.fromisoformat(d)).days/210)
        freq[0 if h>v else 1 if h==v else 2]+=w
        for k,include in enumerate((True,home==a,away==b)):
            if include:
                accum[k][0]+=w
                accum[k][1]+=w*h
                accum[k][2]+=w*v
    base,host,visitor=accum
    def intensity(i):
        avg=base[i]/base[0]
        def adjusted(row):return (row[i]+8*avg)/(row[0]+8)
        return adjusted(host)*adjusted(visitor)/avg
    return probs(intensity(1),intensity(2)),[v/sum(freq) for v in freq],[round(r[0],1) for r in accum[1:]]

def scoring(history):
    seasons=[]
    for year in [2024,2025,2026]:
        losses=[]
        for d,a,b,h,v in history:
            if not f'{year}-07-01'<=d<f'{year+1}-07-01':continue
            p,q,_=predict(history,d,a,b)
            actual=[h>v,h==v,h<v]
            losses.append([sum((x-y)**2 for x,y in zip(dist,actual)) for dist in [p,q]])
        if losses:seasons.append([year,len(losses),*[mean(col) for col in zip(*losses)]])
    return seasons

def selected(r,k):
    refs=r['refs']
    if k==3 and refs[0][0]>2.5:return None
    if k==4 and refs[1][0]<2*refs[0][0]:return None
    return refs[k if k<3 else 0]

def evaluate(rows,k):
    net=peak=dd=streak=worst=wins=0
    days=defaultdict(list)
    curve=[0]
    for r in rows:
        pick=selected(r,k) if k<5 else candidate(r,k,r['calibration'])
        if not pick:continue
        paid=r['placed' if k in [10,11,12] else 'paid'].get(str(pick[1]),0)
        wins+=int(paid>0)
        streak=0 if paid else streak+1
        worst=max(worst,streak)
        net+=paid-100
        peak=max(net,peak)
        dd=max(dd,peak-net)
        curve.append(net/100)
        days[r['date']].append(paid-100)
    n=len(curve)-1
    if not n:return None
    groups=[(sum(v),len(v)) for v in days.values()]
    rand=random.Random(1412)
    draws=[]
    for _ in range(4000):
        values,counts=zip(*rand.choices(groups,k=len(groups)))
        draws.append(sum(values)/sum(counts))
    draws.sort()
    return dict(n=n,net=net/100,roi=net/n,dd=dd/100,streak=worst,wins=wins,ci=[draws[99],draws[3900]],curve=curve)

def build():
    full=json.loads(Path('scores.json').read_text())
    history=[r[:5] for r in full]
    batches=sorted(Path('releves').glob('*.json'))
    data=json.loads(batches[-1].read_text())
    cutoff=min(datetime.fromisoformat(x['at']).astimezone(PARIS).date().isoformat() for x in data['sources'].values())
    history=[r for r in history if r[0]<cutoff]
    data['half']=half_time([r for r in full if r[0]<cutoff],lambda m,d,a,b:predict(history,d,a,b))
    data.update(total=len(history),last=history[-1][0],brier=scoring(history))
    for r in data['matches']:
        r['p'],r['baseline'],r['weight']=predict(history,cutoff,r['home'],r['away'])
        # Test prospectif conservateur. Un seul choix par match, aucun pari réel.
        best=[max(v[i] for v in r['prices'].values()) for i in range(3)]
        r['ev']=[(p-.05)*o-1 for p,o in zip(r['p'],best)]
        i=r['ev'].index(max(r['ev']))
        r['signal']=i if r['ev'][i]>=.05 and min(r['weight'])>=5 else None
    # Le premier relevé est immuable pour chaque identifiant de match.
    archive=Path('previsions')
    archive.mkdir(exist_ok=True)
    file=archive/batches[-1].name
    if not file.exists():
        with file.open('x') as out:
            json.dump(data,out,ensure_ascii=False,indent=2)
    seen=set()
    ledger=[]
    for path in sorted(archive.glob('*.json')):
        batch=json.loads(path.read_text())
        for game in batch['matches']:
            key=game['ids']['Betclic']
            if key in seen:continue
            seen.add(key)
            i=game['signal']
            if i is None:continue
            quote=max(v[i] for v in game['prices'].values())
            day=datetime.fromisoformat(game['kick']).astimezone(PARIS).date().isoformat()
            result=[(h,v) for d,a,b,h,v in history if d==day and a==game['home'] and b==game['away']]
            net=None
            if len(result)==1:
                h,v=result[0]
                net=round(quote-1,2) if [h>v,h==v,h<v][i] else -1
            ledger.append(dict(game=game,price=quote,net=net,at=batch['sources']['Betclic']['at']))
    data['ledger']=ledger
    raw=[json.loads(line) for line in Path('courses.jsonl').read_text().splitlines()]
    assert len(raw)==len({(r['date'],r['course']) for r in raw})==362
    valid=sorted([r for r in raw if 'error' not in r],key=lambda r:r['start'])
    data['exclusions']=[r for r in raw if 'error' in r]
    data['races']=valid
    data['studies']=[[evaluate([r for r in valid if (r['date']<'2026-04-01')==first],k) for k in range(5)] for first in [True,False]]
    future=[json.loads(line) for line in Path('validation.jsonl').read_text().splitlines()]
    assert len(future)==len({(r['date'],r['course']) for r in future})==306
    assert max(r['date'] for r in raw)<min(r['date'] for r in future)
    hold=sorted([r for r in future if 'error' not in r],key=lambda r:r['start'])
    cal=turf_calibration(valid)
    data['calibration']=cal
    for r in hold:r['calibration']=cal
    data['studies'].append([evaluate(hold,k) for k in range(14)])
    for r in hold:
        r['picks']=[(selected(r,k) if k<5 else candidate(r,k,cal)) for k in range(14)]
        r['picks']=[x[1] if x else None for x in r['picks']]
        del r['calibration']
    data['hold']=hold
    data['exclusions']+=[r for r in future if 'error' in r]
    print('pause',data['half']['brier'],data['half']['tests'][:2])
    print(data['total'],data['brier'])
    for period in data['studies']:print([(v['n'],v['net'],[round(x,1) for x in v['ci']]) for v in period if v])
    print('signaux',sum(r['signal'] is not None for r in data['matches']))
    from modeles import compare
    data["models"]=compare(history,data["matches"],cutoff,predict)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    if Path('dashboard.html').exists():
        Path('index.html').write_text(Path('dashboard.html').read_text().replace('/*PAYLOAD*/',payload))
if __name__=='__main__':build()
