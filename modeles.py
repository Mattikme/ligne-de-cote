"""Comparaison chronologique sans modification du registre initial."""
from collections import defaultdict
from itertools import groupby
from math import log
from statistics import mean

def compare(history, matches, cutoff, predict):
    ratings = defaultdict(float)
    form = defaultdict(list)
    records = []
    def models(day, a, b):
        poisson, base, weight = predict(history, day, a, b)
        # Extension de Davidson pour le nul, échelle Elo en points.
        ratio = 10 ** ((ratings[a] - ratings[b] + 55) / 400)
        raw = [ratio, .68 * ratio**.5, 1.]
        elo = [x / sum(raw) for x in raw]
        outcomes = form[a][-10:] + [2-i for i in form[b][-10:]]
        recent = [(outcomes.count(i)+10*p)/(len(outcomes)+10) for i,p in enumerate(base)]
        blend = [mean(pair) for pair in zip(poisson,elo)]
        return [base,poisson,elo,recent,blend],weight

    for day, fixtures in groupby(sorted(history), key=lambda r:r[0]):
        if day>=cutoff:break
        updates=[]
        for _,a,b,h,v in fixtures:
            outcome = 0 if h>v else 2 if h<v else 1
            if day>='2024-07-01':
                ps,_=models(day,a,b)
                records.append([day,a,b,outcome,ps])
            expected=1/(1+10**((ratings[b]-ratings[a]-55)/400))
            updates.append((a,b,outcome,20*(1-outcome/2-expected)))
        for a,b,outcome,delta in updates:
            ratings[a]+=delta
            ratings[b]-=delta
            form[a].append(outcome)
            form[b].append(2-outcome)
    summary=[]
    for i,name in enumerate(['Fréquences','Poisson','Elo–Davidson','Forme récente','Poisson + Elo']):
        losses=[]
        for day,a,b,y,ps in records:
            p=ps[i]
            assert abs(sum(p)-1)<1e-10 and min(p)>0
            losses.append((sum((x-(k==y))**2 for k,x in enumerate(p)),-log(p[y]),int(p.index(max(p))==y)))
        summary.append([name,*map(mean,zip(*losses))])
    decisions=[]
    for r in matches:
        ps,w=models(cutoff,r['home'],r['away'])
        assert ps[1]==r['p']
        odds=[max(pair) for pair in zip(*r['prices'].values())]
        picks=[]
        for p in ps:
            ev=[(x-.05)*o-1 for x,o in zip(p,odds)]
            picks.append(ev.index(max(ev)) if max(ev)>=.05 and min(w)>=5 else None)
        assert picks[1]==r['signal']
        decisions.append(picks)
    return dict(n=len(records),summary=summary,decisions=decisions)
