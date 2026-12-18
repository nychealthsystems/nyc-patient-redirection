# Severity-adjusted stay length, cost and leaving against medical advice for diabetes, heart failure and COPD.
# Run from the repository root after the SQL output is saved to data/.
import json,collections,sys
import os,csv
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from groups import grp,name
R=list(csv.DictReader(open('data/chronic_conditions_2022_2024.csv')))
for r in R: r['n']=int(r['n']); r['los']=float(r['los']); r['cost']=float(r['cost'] or 0); r['s']=int(r['s']); r['ama']=int(r['ama'])
C=collections.defaultdict(lambda:[0,0,0])
for r in R:
    c=C[(r['c'],r['s'])]; c[0]+=r['n']; c[1]+=r['n']*r['los']; c[2]+=r['n']*r['cost']
CT={k:None for k in ('DM','HF','COPD')}
for cond in CT:
    n=sum(C[(cond,s)][0] for s in (1,2,3,4)); CT[cond]=(sum(C[(cond,s)][1] for s in (1,2,3,4))/n, sum(C[(cond,s)][2] for s in (1,2,3,4))/n)
def agg(keyf):
    A=collections.defaultdict(lambda:dict(n=0,ol=0,el=0,oc=0,ec=0,ama=0))
    for r in R:
        g=grp(r['fid'])
        if g is None: continue
        for k in keyf(r,g):
            a=A[k]; c=C[(r['c'],r['s'])]
            a['n']+=r['n']; a['ol']+=r['n']*r['los']; a['el']+=r['n']*c[1]/c[0]; a['oc']+=r['n']*r['cost']; a['ec']+=r['n']*c[2]/c[0]; a['ama']+=r['ama']
    return A
# group x condition x payer (U,C,M)
GA=agg(lambda r,g:[(g,r['c'],r['p']),(g,'ALL',r['p'])])
out={'group':{}, 'hosp':[]}
for k,a in GA.items():
    g,c,p=k
    base=CT[c] if c!='ALL' else None
    out['group']['|'.join(k)]=dict(n=a['n'],adjlos=(a['ol']/a['el']*base[0]) if base else None,adjcost=(a['oc']/a['ec']*base[1]) if base else None,
        lratio=a['ol']/a['el'],cratio=a['oc']/a['ec'],ama=100*a['ama']/a['n'],cost=a['oc']/a['n'],tot=a['oc'],el=a['el'],n_=a['n'])
# hospital pooled across 3 conditions, U vs C
HA=agg(lambda r,g:[(r['fid'],r['p'])])
for fid in set(k[0] for k in HA):
    u,c,m=HA.get((fid,'U')),HA.get((fid,'C')),HA.get((fid,'M'))
    if not u or not c or u['n']<20: continue
    eu=u['el']/u['n']  # expected days per uninsured stay
    out['hosp'].append(dict(fid=fid,name=name(fid),g=grp(fid),nu=u['n'],nc=c['n'],
        ddays=(u['ol']/u['el']-c['ol']/c['el'])*eu, dpct=100*(u['ol']/u['el']/(c['ol']/c['el'])-1),
        dcost=(u['oc']/u['ec']-c['oc']/c['ec'])*(u['ec']/u['n']),
        amau=100*u['ama']/u['n'],amac=100*c['ama']/c['n']))
out['hosp'].sort(key=lambda h:h['ddays'])
HC=agg(lambda r,g:[(r['fid'],r['c'],r['p'])])
out['hc']={}
for cond in ('DM','HF','COPD'):
    L=[]
    for fid in set(k[0] for k in HC):
        u,c=HC.get((fid,cond,'U')),HC.get((fid,cond,'C'))
        if not u or not c or u['n']<10 or c['n']<10: continue
        eu=u['el']/u['n']
        L.append(dict(fid=fid,name=name(fid),g=grp(fid),nu=u['n'],nc=c['n'],ddays=(u['ol']/u['el']-c['ol']/c['el'])*eu,
            amau=100*u['ama']/u['n'],amac=100*c['ama']/c['n']))
    L.sort(key=lambda h:h['ddays']); out['hc'][cond]=L
json.dump(out,open('build/chron.json','w'),indent=0)
for c in ('DM','HF','COPD','ALL'):
    for g in ('hh','sn','other'):
        s=out['group']
        print(c,g,' '.join(f"{p}:n={s[f'{g}|{c}|{p}']['n']} lr={s[f'{g}|{c}|{p}']['lratio']:.3f} cr={s[f'{g}|{c}|{p}']['cratio']:.3f} ama={s[f'{g}|{c}|{p}']['ama']:.1f}" for p in 'UCM'))
for h in out['hosp']: print(f"{h['g']:5} {h['name']:28} nu={h['nu']:3} ddays={h['ddays']:+.2f} ({h['dpct']:+.0f}%) dcost={h['dcost']:+.0f} ama {h['amau']:.0f} vs {h['amac']:.0f}")
