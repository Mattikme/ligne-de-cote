"""Tests préspécifiés. Les performances PMU de juillet à novembre restent hors apprentissage."""
from statistics import mean
from math import sqrt

def half_time(matches,predict):
    tests=['0–0 → match nul','0–0 → au moins un but ensuite','Égalité → victoire à domicile','Domicile +1 → victoire à domicile','Extérieur +1 → victoire à l’extérieur','Équipe la plus probable menée d’un but → elle évite la défaite','Équipe la plus probable tenue en échec → elle gagne','Deux buts ou plus avant la pause → deux autres ou plus','Un but d’écart → égalité finale']
    groups=[[] for _ in tests]
    second=[]
    scores=[]
    rows=[]
    pool=[[],[],[]]
    pending=[]
    last=None
    for d,a,b,h,v,x,y in matches:
        if d!=last:
            for g,t,z in pending:pool[g].append((t,z))
            pending=[]
            last=d
        # Comptage sur les journées antérieures seulement.
        if d<'2024-07-01':continue
        p,q,w=predict(matches,d,a,b)
        history=[r for r in matches if r[0]<d]
        delta=x-y
        prior=[r for r in history if r[5]-r[6]==delta]
        freq=[sum((r[3]>r[4],r[3]==r[4],r[3]<r[4])[i] for r in prior) for i in range(3)]
        conditional=[(f+1)/(len(prior)+3) for f in freq]
        # Prévoir la seconde période seule, à force initiale comparable.
        # Le groupe de force des deux équipes est calculé avant chaque match.
        strength=0 if p[0]-p[2]<-.15 else 2 if p[0]-p[2]>.15 else 1
        before=pool[strength]
        state=1 if delta>0 else -1 if delta<0 else 0
        subset=[z for t,z in before if t==state]
        prior2=[(sum(z==i for _,z in before)+1)/(len(before)+3) for i in [0,1,2]]
        adj=[(subset.count(i)+30*prior2[i])/(len(subset)+30) for i in [0,1,2]]
        sh=h-x-v+y
        outcome=0 if sh>0 else 1 if sh==0 else 2
        second.append([sum((v1-(i==outcome))**2 for i,v1 in enumerate(dist)) for dist in [prior2,adj]])
        pending.append((strength,state,outcome))
        actual=[h>v,h==v,h<v]
        scores.append([sum((x1-x2)**2 for x1,x2 in zip(dist,actual)) for dist in [p,conditional]])
        fav=0 if p[0]>p[2] else 2
        diff=delta if fav==0 else -delta
        final=h-v if fav==0 else v-h
        more=h+v-x-y
        cases=[(x+y==0,h==v),(x+y==0,more>=1),(delta==0,h>v),(delta==1,h>v),(delta==-1,h<v),(diff==-1,final>=0),(delta==0,final>0),(x+y>=2,more>=2),(abs(delta)==1,h==v)]
        for i,(ok,hit) in enumerate(cases):
            if ok:
                groups[i].append(int(hit))
                rows.append([d,a,b,x,y,h,v,i,int(hit)])
    def measure(name,items):
        n=len(items)
        z=1.96
        p=sum(items)/n
        center=(p+z*z/(2*n))/(1+z*z/n)
        radius=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
        return [name,n,sum(items),p,center-radius,center+radius]
    return dict(second=[mean(col) for col in zip(*second)],brier=[mean(col) for col in zip(*scores)],tests=[measure(k,s) for k,s in zip(tests,groups)],rows=rows)

def band(ref):
    return sum(ref>limit for limit in [2.5,4,6,9])

def turf_calibration(train):
    # Estimation du retour réel par classe, avec 25 observations de régularisation.
    observations=[(ref,r['paid'].get(str(num),0)/100) for r in train for ref,num,*_ in r['refs']]
    base=mean(y for x,y in observations)
    out=[]
    for k in range(5):
        sample=[y for x,y in observations if band(x)==k]
        out.append((sum(sample)+25*base)/(len(sample)+25))
    return out

def candidate(r,k,calibration):
    a,b,c=r['refs']
    if k==5:return a if r['size']<=10 else None
    if k==6:return a if r['size']>=14 else None
    if k==7:return b if b[0]/a[0]<=1.25 else None
    if k==8:return a if r['discipline']=='ATTELE' else None
    if k==9:return a if r['discipline']=='PLAT' else None
    if k in [10,11,12]:return r['refs'][k-10] if r.get('placed') else None
    if k==13:
        choice=max(r['refs'],key=lambda x:calibration[band(x[0])])
        return choice if calibration[band(choice[0])]>=1.05 else None
    raise ValueError(k)
