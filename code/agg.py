# Aggregates fracture stays by hospital group. Run from the repository root.
import csv,collections,json,sys
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from groups import grp,name
H=collections.OrderedDict()
cols=['uf','us','i_f','i_s','mf','ms','o_f','o_s','us_cost','uf_cost','alls_cost','allf_cost']
for r in csv.DictReader(open('data/fractures_by_hospital_2018_2024.csv')):
    f=r['fid']; g=grp(f)
    if g is None: print('unmapped',f,r['fname']); continue
    h=H.setdefault(f,{'fid':f,'name':name(f),'g':g,**{c:0 for c in cols}})
    for c in cols: h[c]+=float(r[c] or 0)
G={g:{c:sum(h[c] for h in H.values() if h['g']==g) for c in cols} for g in ('hh','sn','other')}
T={c:sum(G[g][c] for g in G) for c in cols}
for p,(a,b) in {'Uninsured':('uf','us'),'Medicaid+commercial':('i_f','i_s'),'Medicare':('mf','ms'),'Other payer':('o_f','o_s')}.items():
    print(p,'first',[int(G[g][a]) for g in G],'HH share %.1f'%(100*G['hh'][a]/T[a]),'| follow',[int(G[g][b]) for g in G],'HH share %.1f'%(100*G['hh'][b]/T[b]))
    print('   follow per 100 first:',{g:round(100*G[g][b]/G[g][a],1) for g in G})
print('uninsured follow-up cost at HH',G['hh']['us_cost'],'avg/stay',G['hh']['us_cost']/G['hh']['us'],'all',T['us_cost'],T['us'])
json.dump({'hosp':list(H.values()),'G':G,'T':T},open('build/frac.json','w'),indent=0)
