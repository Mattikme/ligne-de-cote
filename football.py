"""Relevés 1N2 français et scores de Ligue 1. Aucune connexion à un compte."""
import csv, json, re, hashlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
from zoneinfo import ZoneInfo
PARIS=ZoneInfo('Europe/Paris')
B='https://www.betclic.fr/football-sfootball/ligue-1-mcdonald-s-c4'
U='https://www.unibet.fr/paris-football/france/ligue-1-mcdonalds'
ALIAS={'FC Lorient':'Lorient','AJ Auxerre':'Auxerre','AS Monaco':'Monaco','OGC Nice':'Nice','Havre AC':'Le Havre','RC Lens':'Lens','Toulouse FC':'Toulouse','Angers SCO':'Angers'}
def get(url):
    with urlopen(url,timeout=30) as resp:
        if resp.url.split('/')[2]!=url.split('/')[2]:raise ValueError('Hôte inattendu')
        return resp.read().decode('utf-8-sig')

def walk(x):
    if isinstance(x,list):
        for y in x:yield from walk(y)
    if isinstance(x,dict):
        yield x
        for y in x.values():yield from walk(y)

def extract(s,id):
    return json.loads(re.search(f'<script id="{id}"[^>]*>(.*?)</script>',s,re.S)[1])

def betclic(s):
    for x in walk(extract(s,'ng-state')):
        m=x.get('market')
        if not isinstance(m,dict) or m.get('name')!='Résultat du match (t. rég)' or x.get('isLive',True):continue
        if x['competition']['id']!='4':continue
        sel=m['mainSelections']
        if len(sel)!=3 or any(v['status']!=1 or v['isLive'] for v in sel):continue
        a,n,b=[v['name'] for v in sel]
        if n!='Nul' or x['name']!=a+' - '+b:continue
        yield (ALIAS.get(a,a),ALIAS.get(b,b),datetime.fromisoformat(x['matchDateUtc'])),[v['odds'] for v in sel],x['matchId']

def unibet(s):
    for x in extract(s,'sport-main-jsonLd'):
        if ' vs ' not in x['name'] or not x['url'].startswith(U+'/'):continue
        a,b=x['name'].split(' vs ')
        stamp=datetime.fromisoformat(x['startDate'])
        if stamp.tzinfo is None:stamp=stamp.replace(tzinfo=PARIS)
        block=s.split('href="'+x['url'].split('www.unibet.fr')[1]+'"',1)[-1].split('title="Voir plus de paris',1)[0]
        picks=re.findall(r'<button[^>]*disabled="false"><span class="psel-outcome__label">([^<]+)</span><!----><span class="psel-outcome__data">([\d,]+)</span>',block)
        if [v[0] for v in picks[:3]]!=[a,'N',b]:continue
        yield (a,b,stamp.astimezone(timezone.utc)),[float(v[1].replace(',','.')) for v in picks[:3]],x['url'].split('/')[-2]

def snapshot():
    sources={}
    fixtures={}
    for book,url,parse in [('Betclic',B,betclic),('Unibet',U,unibet)]:
        s=get(url)
        now=datetime.now(timezone.utc).replace(microsecond=0)
        sources[book]=dict(url=url,at=now.isoformat(),sha256=hashlib.sha256(s.encode()).hexdigest())
        for (a,b,kick),odds,mid in parse(s):
            if kick<=now or not all(1<o<1000 for o in odds):continue
            key=f'{kick.isoformat()}|{a}|{b}'
            row=fixtures.setdefault(key,dict(home=a,away=b,kick=kick.isoformat(),prices={},ids={}))
            if book in row['prices'] and row['prices'][book]!=odds:raise ValueError('Doublon contradictoire')
            row['prices'][book]=odds
            row['ids'][book]=mid
    valid=[r for k,r in sorted(fixtures.items()) if len(r['prices'])==2]
    print('Marchés appariés',len(valid),'sur',len(fixtures))
    if not valid:raise ValueError('Aucun marché commun')
    return dict(sources=sources,matches=valid,unmatched=len(fixtures)-len(valid))

def scores():
    out=[]
    for y in range(21,27):
        season=f'{y}{y+1}'
        s=get('https://football-data.co.uk/mmz4281/'+season+'/F1.csv')
        for r in csv.DictReader(s.splitlines()):
            if r['Div']!='F1' or not r['FTHG'] or not r['FTAG']:continue
            day=datetime.strptime(r['Date'],'%d/%m/%Y').date().isoformat()
            out.append([day,r['HomeTeam'],r['AwayTeam'],int(r['FTHG']),int(r['FTAG']),int(r['HTHG']),int(r['HTAG'])])
    assert len({tuple(r[:3]) for r in out})==len(out)
    return sorted(out)

if __name__=='__main__':
    batch=snapshot()
    results=scores()
    Path('releves').mkdir(exist_ok=True)
    file=Path('releves',datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ.json'))
    with file.open('x') as f:json.dump(batch,f,ensure_ascii=False,indent=2)
    Path('scores.json').write_text(json.dumps(results,ensure_ascii=False))
