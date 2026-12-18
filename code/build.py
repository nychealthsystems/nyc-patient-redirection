# Builds index.html from build/frac.json, build/chron.json and the CSVs in data/. Run from the repository root.
import json, html
d=json.load(open('build/frac.json'))
G,T,H=d['G'],d['T'],d['hosp']
COL={'hh':'#257de0','sn':'#00a383','other':'#5d6672'}
TXT={'hh':'#1b64b8','sn':'#00745d','other':'#4d5866'}
GN={'hh':'NYC Health + Hospitals','sn':'Other safety net','other':'Not safety net'}
e=html.escape
def pct(a,b): return 100*a/b if b else 0
def money(x):
    return f'${x/1e6:.1f}M' if x>=1e6 else f'${x/1e3:.0f}K'

# ---------- chart helpers ----------
def hbar(rows, vmax, W=720, LW=230, RH=24, ticks=None, fmt=lambda v:f'{v:.0f}', ref=None, reflab=None):
    """rows: list of dict(name,g,v,label,marker?)"""
    PW=W-LW-150; top=22; Hh=top+RH*len(rows)+8
    s=[f'<svg class="chart" viewBox="0 0 {W} {Hh}" role="img">']
    for t in (ticks or []):
        x=LW+PW*t/vmax
        s.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{top-4}" y2="{Hh-6}"/><text class="tick" x="{x:.1f}" y="{top-8}" text-anchor="middle">{fmt(t)}</text>')
    for i,r in enumerate(rows):
        y=top+i*RH
        w=max(PW*r['v']/vmax,1.5) if r['v']>0 else 0
        s.append(f'<g class="row"><rect class="hit{" alt" if i%2 else ""}" x="0" y="{y}" width="{W}" height="{RH}"/>'
                 f'<text class="name" x="{LW-8}" y="{y+RH/2+4}" text-anchor="end">{e(r["name"])}</text>'
                 f'<rect x="{LW}" y="{y+5}" width="{w:.1f}" height="{RH-10}" rx="2" fill="{COL[r["g"]]}"/>')
        if r.get('marker') is not None:
            mx=LW+PW*min(r['marker'],vmax)/vmax
            s.append(f'<line x1="{mx:.1f}" x2="{mx:.1f}" y1="{y+2}" y2="{y+RH-2}" stroke="#14181f" stroke-width="2.2"/>')
        lx=LW+max(w, PW*min(r.get('marker') or 0,vmax)/vmax)+7
        s.append(f'<text class="val" x="{lx:.1f}" y="{y+RH/2+4}">{r["label"]}</text></g>')
    if ref is not None:
        x=LW+PW*ref/vmax
        s.append(f'<line class="ref" x1="{x:.1f}" x2="{x:.1f}" y1="{top-2}" y2="{Hh-6}"/>')
    s.append('</svg>'); return ''.join(s)

def pair(rows, W=720, LW=200, RH=40):
    """rows: name, a(first %), b(follow %), alab, blab ; 0-100 scale"""
    PW=W-LW-90; top=22; Hh=top+RH*len(rows)+6
    s=[f'<svg class="chart" viewBox="0 0 {W} {Hh}" role="img">']
    for t in (0,25,50,75,100):
        x=LW+PW*t/100
        s.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{top-4}" y2="{Hh-4}"/><text class="tick" x="{x:.1f}" y="{top-8}" text-anchor="middle">{t}%</text>')
    for i,r in enumerate(rows):
        y=top+i*RH
        s.append(f'<g class="row"><rect class="hit{" alt" if i%2 else ""}" x="0" y="{y}" width="{W}" height="{RH}"/>'
                 f'<text class="name" x="{LW-8}" y="{y+RH/2+4}" text-anchor="end">{e(r["name"])}</text>'
                 f'<rect x="{LW}" y="{y+5}" width="{PW*r["a"]/100:.1f}" height="13" rx="2" fill="#a9c9ef"/>'
                 f'<text class="val" x="{LW+PW*r["a"]/100+6:.1f}" y="{y+15}"><tspan class="muted">{r["alab"]}</tspan></text>'
                 f'<rect x="{LW}" y="{y+21}" width="{PW*r["b"]/100:.1f}" height="13" rx="2" fill="#257de0"/>'
                 f'<text class="val" x="{LW+PW*r["b"]/100+6:.1f}" y="{y+31}">{r["blab"]}</text></g>')
    s.append('</svg>'); return ''.join(s)

def legend_groups():
    return '<div class="legend">'+''.join(f'<span><i style="background:{COL[g]}"></i>{GN[g]}</span>' for g in COL)+'</div>'

CAVEAT=('<p><b>Read with care.</b> Counts are hospital stays, not patients: public SPARCS data cannot link a follow-up stay to the patient\'s first stay, '
        'so this shows where stays happen, not who was sent where. Insurance is recorded at discharge, so patients enrolled in Medicaid during the stay count as Medicaid, not uninsured. '
        'Uninsured follow-up stays are small numbers (192 citywide over seven years), so single hospitals can swing on a handful of stays.</p>')
SRC=('<p class="src">Source: NYS SPARCS inpatient discharges (public de-identified file), 2018 to 2024, hospitals in the five boroughs, patients aged 18 to 69. '
     'Fracture first stays are CCSR INJ001 to INJ006 (initial encounter); follow-up stays are INJ038 to INJ043 (subsequent encounter). Uninsured means self-pay. '
     'Hospital groups follow the DOHMH safety-net list used in the hospital metrics dashboard. Pre-decisional draft, not for distribution.</p>')
def page(kicker,title,sub,body,n):
    return (f'<section class="page"><div class="band"><span>Office of Healthcare Accountability · Patient redirection, early look</span><span>Draft for discussion · page {n} of 3</span></div>'
            f'<div class="kicker">{kicker}</div><h2>{title}</h2><p class="sub">{sub}</p>{body}<div class="foot">{CAVEAT}{SRC}</div></section>')


ch=json.load(open('build/chron.json'))
CG=ch['group']
CTm={'DM':(6.0994,29780),'HF':(6.4874,35287),'COPD':(4.5918,23149)}

def div(rows, lim=3, W=720, LW=210, RH=24):
    PW=W-LW-170; top=22; Hh=top+RH*len(rows)+8; x0=LW+PW/2
    sx=lambda v: x0+PW/2*max(-lim,min(lim,v))/lim
    s=[f'<svg class="chart" viewBox="0 0 {W} {Hh}" role="img">']
    for t in range(-lim,lim+1):
        x=sx(t); s.append(f'<line class="grid" x1="{x:.1f}" x2="{x:.1f}" y1="{top-4}" y2="{Hh-6}"/><text class="tick" x="{x:.1f}" y="{top-8}" text-anchor="middle">{t:+d}</text>')
    for i,r in enumerate(rows):
        y=top+i*RH; a,b=sorted([x0,sx(r['v'])])
        s.append(f'<g class="row"><rect class="hit{" alt" if i%2 else ""}" x="0" y="{y}" width="{W}" height="{RH}"/>'
                 f'<text class="name" x="{LW-8}" y="{y+RH/2+4}" text-anchor="end">{e(r["name"])}</text>'
                 f'<rect x="{a:.1f}" y="{y+5}" width="{max(b-a,1.5):.1f}" height="{RH-10}" rx="2" fill="{COL[r["g"]]}"/>'
                 f'<text class="val" x="{LW+PW+8:.1f}" y="{y+RH/2+4}">{r["label"]}</text></g>')
    s.append(f'<line class="ref" x1="{x0:.1f}" x2="{x0:.1f}" y1="{top-2}" y2="{Hh-6}"/></svg>')
    return ''.join(s)

import collections
import csv
rawrows=list(csv.DictReader(open('data/chronic_conditions_2022_2024.csv')))
tot=collections.defaultdict(lambda:[0,0.0,0.0])
for r in rawrows:
    t=tot[r['c']]; n=int(r['n']); t[0]+=n; t[1]+=n*float(r['los']); t[2]+=n*float(r['cost'] or 0)
    t=tot['ALL']; t[0]+=n; t[1]+=n*float(r['los']); t[2]+=n*float(r['cost'] or 0)
BASE={c:(v[1]/v[0],v[2]/v[0]) for c,v in tot.items()}
SC={r['c']:{k:int(v) for k,v in r.items() if k!='c'} for r in csv.DictReader(open('data/chronic_scope_counts_2022_2024.csv'))}
SC['ALL']={k:sum(SC[c][k] for c in ('DM','HF','COPD')) for k in SC['DM']}
CN={'ALL':'Diabetes, heart failure and COPD combined','DM':'Diabetes with complications','HF':'Heart failure','COPD':'COPD'}

REPO='https://github.com/nychealthsystems/nyc-patient-redirection'
SRC=('<p class="src">Source: NYS SPARCS de-identified inpatient discharges, NYC hospitals, ages 18 to 69. Uninsured means the primary payer is self-pay. '
     'Hospital groups follow the DOHMH safety-net hospital list. For insights generation only; not an official report. Methods, code and notes: last page and '+REPO.replace('https://','')+'.</p>')
CAV='<p><b>Read with care:</b> counts are hospital stays, not people. Insurance is as recorded at discharge. Uninsured numbers at single hospitals are small.</p>'
NP=8
def page(kicker,title,sub,body,n,foot=True):
    return (f'<section class="page"><div class="band"><span>Patient Redirection and Hospital Business Practices</span><span>Initial look at public data · {n} of {NP}</span></div>'
            f'<div class="kicker">{kicker}</div><h2>{title}</h2>{f"<p class=sub>{sub}</p>" if sub else ""}{body}'
            f'{"<div class=foot>"+CAV+SRC+"</div>" if foot else ""}</section>')

def adj(g,c,p,k):
    v=CG[f'{g}|{c}|{p}']
    return v['lratio']*BASE[c][0] if k=='los' else v['cratio']*BASE[c][1]
def gtable(c):
    trs=''
    for g in ('hh','sn','other'):
        U,C,M=(CG[f'{g}|{c}|{p}'] for p in 'UCM')
        trs+=(f'<tr><td style="color:{TXT[g]};font-weight:600">{GN[g]}</td><td><b>{U["n"]:,}</b> <span class=m2>/ {C["n"]:,} / {M["n"]:,}</span></td>'
              f'<td><b>{adj(g,c,"U","los"):.1f}</b> <span class=m2>/ {adj(g,c,"C","los"):.1f} / {adj(g,c,"M","los"):.1f}</span></td>'
              f'<td><b>${adj(g,c,"U","cost")/1e3:.0f}K</b> <span class=m2>/ ${adj(g,c,"C","cost")/1e3:.0f}K / ${adj(g,c,"M","cost")/1e3:.0f}K</span></td>'
              f'<td><b>{U["ama"]:.0f}%</b> <span class=m2>/ {C["ama"]:.0f}% / {M["ama"]:.0f}%</span></td></tr>')
    return ('<table class="dm"><thead><tr><th>Hospital group</th><th>Stays (n)<br>uninsured / commercial / Medicaid</th><th>Days per stay<br>uninsured / commercial / Medicaid</th>'
            '<th>Cost per stay<br>uninsured / commercial / Medicaid</th><th>Left against medical advice<br>uninsured / commercial / Medicaid</th></tr></thead><tbody>'+trs+'</tbody></table>')
def gap(g,c): return 100*(CG[f'{g}|{c}|U']['lratio']/CG[f'{g}|{c}|C']['lratio']-1)
def ctiles(c):
    t='<div class="tiles t3">'
    for g in ('hh','sn','other'):
        v=gap(g,c); w='shorter' if v<0 else 'longer'
        t+=(f'<div class="tile {g}"><div class="tl">{GN[g]}</div><div class="tv">{abs(v):.0f}% {w}</div>'
            f'<div class="tn">uninsured stays vs commercial, same severity</div></div>')
    return t+'</div>'
def crows(L):
    return [dict(name=h['name'],g=h['g'],v=h['ddays'],label=f'{h["ddays"]:+.1f} days <tspan class="muted">n={h["nu"]}/{h["nc"]} · left early {h["amau"]:.0f}% vs {h["amac"]:.0f}%</tspan>') for h in L]

# ---- page 1 summary
uf_t,us_t=T['uf'],T['us']
ex_within=sum(h['us']-h['uf']*h['i_s']/h['i_f'] for h in H if h['g']=='hh' and h['uf'] and h['i_f'])
ex_city=G['hh']['us']-T['us']*G['hh']['i_s']/T['i_s']
cps=G['hh']['us_cost']/G['hh']['us']; lo,hi=sorted([ex_within,ex_city])
tiles=(f'<div class="tiles t4">'
 f'<div class="tile hh"><div class="tl">Uninsured fracture first stays at H+H</div><div class="tv">{pct(G["hh"]["uf"],uf_t):.0f}%</div><div class="tn">{G["hh"]["uf"]:,.0f} of {uf_t:,.0f}, 2018 to 2024</div></div>'
 f'<div class="tile hh bench"><div class="tl">Uninsured fracture follow-up stays at H+H</div><div class="tv">{pct(G["hh"]["us"],us_t):.0f}%</div><div class="tn">{G["hh"]["us"]:.0f} of {us_t:.0f}; insured patients: {pct(G["hh"]["i_s"],T["i_s"]):.0f}%</div></div>'
 f'<div class="tile sn"><div class="tl">Uninsured diabetes, heart failure and COPD stays, other safety net</div><div class="tv">{-gap("sn","ALL"):.0f}% shorter</div><div class="tn">than commercial, same severity; {-gap("other","ALL"):.0f}% at not safety net; H+H {gap("hh","ALL"):+.0f}%. n = {SC["ALL"]["scope_uninsured"]:,} uninsured, {SC["ALL"]["scope_commercial"]:,} commercial</div></div>'
 f'<div class="tile hh"><div class="tl">Cost of uninsured fracture follow-up stays at H+H</div><div class="tv">{money(G["hh"]["us_cost"])}</div><div class="tn">2018 to 2024; {money(lo*cps)} to {money(hi*cps)} above the insured pattern</div></div>'
 '</div>')
policy=[('Public health monitoring','helps policymakers identify solutions.'),
 ('Health finance','points to ways payment can shape the incentives behind hospital admission and discharge decisions.'),
 ('Legislation','informs new laws that increase patient protections.'),
 ('Providers','shows where there are opportunities for better longitudinal care.')]
pol=('<div class="pol"><h3>Potential policy avenues</h3><p class="polintro">We already know that care in NYC is highly fragmented and segregated. Where this work can help:</p><ol>'
     +''.join(f'<li><b>{a}:</b> {b}</li>' for a,b in policy)+'</ol></div>')
scale=(f'<p class="scale"><b>How many stays (all payers, ages 18 to 69).</b> Fractures, 2018 to 2024: {(T['uf']+T['i_f']+T['mf']+T['o_f']):,.0f} first stays and {(T['us']+T['i_s']+T['ms']+T['o_s']):,.0f} follow-up stays; '
       f'{T["uf"]:,.0f} and {T["us"]:,.0f} of them uninsured. Diabetes, heart failure and COPD admitted through the ED, 2022 to 2024: {SC["ALL"]["scope_all_payers"]:,} stays; '
       f'{SC["ALL"]["scope_uninsured"]:,} of them uninsured ({SC["ALL"]["all_ages_all_admissions"]:,} at all ages). Uninsured stays are a small slice: see notes page.</p>')
payers=[('Uninsured','uf','us'),('Medicaid and commercial','i_f','i_s'),('Medicare','mf','ms')]
prow=[dict(name=n,a=pct(G['hh'][a],T[a]),b=pct(G['hh'][b],T[b]),alab=f'{pct(G["hh"][a],T[a]):.0f}% of {T[a]:,.0f} first stays',blab=f'{pct(G["hh"][b],T[b]):.0f}% of {T[b]:,.0f} follow-up stays') for n,a,b in payers]
leg2='<div class="legend"><span><i style="background:#a9c9ef"></i>First fracture stays at H+H</span><span><i style="background:#257de0"></i>Follow-up fracture stays at H+H</span></div>'
p1=page('NYC hospitals, 2018 to 2024','Patient Redirection and Hospital Business Practices: Initial Look at Public Data',
 'Do uninsured patients get their follow-up hospital care somewhere other than where they were first treated, and do they get shorter stays?',
 scale+tiles+pol+'<h3>Share of fracture stays at H+H, by payer</h3>'+leg2+pair(prow,RH=38),1)

# ---- page 2 fractures by hospital
hs=[h for h in H if h['uf']>=20]; hs.sort(key=lambda h:-(h['us']/h['uf']))
rows=[dict(name=h['name'],g=h['g'],v=100*h['us']/h['uf'],marker=100*h['i_s']/h['i_f'],
          label=f'{100*h["us"]/h["uf"]:.0f} <tspan class="muted">({h["us"]:.0f} of {h["uf"]:.0f}) · insured {100*h["i_s"]/h["i_f"]:.0f}</tspan>') for h in hs]
p2=page('Fractures by hospital, 2018 to 2024',
 'Jacobi and Elmhurst take far more uninsured follow-up stays than their own first stays predict',
 'Uninsured follow-up stays per 100 uninsured first stays; labels show follow-up of first stays at that hospital. Black tick: the same rate for Medicaid and commercial patients. Hospitals with 20 or more uninsured first stays. '
 f'<b>n = {T["uf"]:,.0f} uninsured first stays and {T["us"]:,.0f} uninsured follow-up stays citywide</b>; Medicaid and commercial: {T["i_f"]:,.0f} and {T["i_s"]:,.0f}.',
 legend_groups()+hbar(rows,40,ticks=[0,10,20,30,40],LW=210),2)

# ---- pages 3 to 6 conditions
SUBH=('Bars: uninsured minus commercial days per stay at the same hospital, adjusted for severity. '
      'Labels: n = uninsured/commercial stays at that hospital, and the share of uninsured vs commercial patients who left against medical advice.')
def nline(c):
    x=SC[c]
    return (f' <b>n = {x["scope_uninsured"]:,} uninsured, {x["scope_commercial"]:,} commercial and {x["scope_medicaid"]:,} Medicaid stays</b> '
            f'({x["scope_all_payers"]:,} all payers, ages 18 to 69; {x["all_ages_all_admissions"]:,} at all ages and all admission types).')
p3=page('ED admissions, 2022 to 2024 · all three conditions',
 'Outside H+H, uninsured patients have shorter stays than commercial patients of the same severity',
 SUBH+' Hospitals with 20 or more uninsured stays.'+nline('ALL'),
 ctiles('ALL')+legend_groups()+div(crows(ch['hosp']))+'<h3>By hospital group, severity-adjusted</h3>'+gtable('ALL'),3)
def condpage(c,n,title):
    L=ch['hc'][c]
    body=ctiles(c)+'<h3>By hospital group, severity-adjusted</h3>'+gtable(c)
    if L: body+='<h3>By hospital</h3>'+legend_groups()+div(crows(L))
    else: body+='<p class="note">No hospital had 10 or more uninsured and 10 or more commercial COPD stays, so this page shows hospital groups only.</p>'
    sub=SUBH+' Hospitals with 10 or more uninsured and 10 or more commercial stays.' if L else 'Severity-adjusted days, cost and leaving against medical advice, by hospital group.'
    return page(f'ED admissions, 2022 to 2024 · {CN[c]}',title,sub+nline(c),body,n)
p4=condpage('DM',4,'Diabetes: uninsured stays are shorter at other safety-net and private hospitals, longer at H+H')
p5=condpage('HF',5,'Heart failure: uninsured stays are shorter outside H+H, and uninsured patients leave early more often')
p6=condpage('COPD',6,'COPD: uninsured stays are shorter outside H+H, on small numbers')

# ---- page 7 costs and readmissions
ct=(f'<div class="tiles t3">'
 f'<div class="tile"><div class="tl">Uninsured fracture follow-up stays, all NYC hospitals</div><div class="tv">{money(T["us_cost"])}</div><div class="tn">{T["us"]:.0f} stays, 2018 to 2024</div></div>'
 f'<div class="tile hh"><div class="tl">Share at H+H</div><div class="tv">{pct(G["hh"]["us_cost"],T["us_cost"]):.0f}%</div><div class="tn">{money(G["hh"]["us_cost"])}, about {money(cps)} a stay</div></div>'
 f'<div class="tile hh bench"><div class="tl">Above the insured pattern</div><div class="tv">{money(lo*cps)} to {money(hi*cps)}</div><div class="tn">{lo:.0f} to {hi:.0f} extra stays at H+H</div></div></div>')
chs=[h for h in H if h['us_cost']>0]; chs.sort(key=lambda h:-h['us_cost'])
crow2=[dict(name=h['name'],g=h['g'],v=h['us_cost']/1e6,label=f'{money(h["us_cost"])} <tspan class="muted">({h["us"]:.0f} stay{"" if h["us"]==1 else "s"})</tspan>') for h in chs[:12]]
readm=('<div class="gap"><b>Readmissions.</b> The public SPARCS file has no patient identifier, so it cannot link a stay to a later one. '
 'Three ways to get there: <b>(1)</b> identifiable SPARCS, which requires an NYSDOH data use agreement, gives 30-day readmissions to any hospital by insurance; '
 '<b>(2)</b> CMS Hospital Readmissions Reduction Program ratios for heart failure and COPD by hospital, Medicare patients only; '
 '<b>(3)</b> NYSDOH potentially preventable readmission rates by hospital, all payers combined.</div>')
p7=page('Costs, 2018 to 2024, and readmissions',
 f'Uninsured fracture follow-up stays at H+H cost about {money(G["hh"]["us_cost"])} over seven years',
 f'Cost of uninsured fracture follow-up stays by hospital, top 12. <b>n = {T["us"]:,.0f} uninsured follow-up stays citywide, {G["hh"]["us"]:,.0f} at H+H.</b> Cost method: notes page.',
 ct+legend_groups()+hbar(crow2,3.5,ticks=[0,1,2,3],fmt=lambda v:f'${v:.0f}M',LW=210)+readm,7)

# ---- page 8 notes
notes=f'''<div class="notes">
<h3>How this was made</h3>
<p><b>This is an exploratory analysis, done purely to generate insights. It is not an official report, finding or position.</b></p>
<p>Claude, Anthropic's AI model, did the analysis, wrote the code and drafted these pages in Claude Duet, an Anthropic app.
Claude ran every query through the GrayTrail connector, which gives read-only SQL access to a copy of the public SPARCS discharge file. All SQL and code are at {REPO.replace("https://","")} so anyone can check and rerun them.</p>
<h3>Data sources</h3>
<ul><li><b>NYS SPARCS Hospital Inpatient Discharges (De-identified), 2018 to 2024</b>, NYS Department of Health, health.data.ny.gov. One row per hospital stay.</li>
<li><b>DOHMH safety-net hospital list</b>, used to group hospitals into NYC Health + Hospitals, other safety net and not safety net.</li>
<li><b>AHRQ Clinical Classifications Software Refined (CCSR)</b> categories and <b>3M APR-DRG severity of illness</b> levels, as published in SPARCS.</li></ul>
<h3>Definitions</h3>
<ul><li><b>Who is counted:</b> stays at hospitals in the five NYC counties, patients aged 18 to 69.</li>
<li><b>Payer:</b> the primary expected payer at discharge. Uninsured = Self-Pay. Commercial = Private Health Insurance or Blue Cross/Blue Shield.</li>
<li><b>Fracture first stay:</b> principal diagnosis CCSR INJ001 to INJ006 (fracture, initial encounter). <b>Follow-up stay:</b> INJ038 to INJ043 (fracture, subsequent encounter), 2018 to 2024.</li>
<li><b>Chronic conditions:</b> principal diagnosis CCSR END003 (diabetes with complication), CIR019 (heart failure) or RSP008 (COPD), admitted through the emergency department, 2022 to 2024.</li>
<li><b>Severity adjustment:</b> each stay's expected days and cost are the citywide averages for the same condition and APR severity level (1 to 4). A group's or hospital's adjusted value is its observed total divided by its expected total, times the citywide average. Hospital bars compare uninsured and commercial patients at the same hospital.</li>
<li><b>Left against medical advice:</b> discharge disposition "Left Against Medical Advice".</li></ul>
<h3>How costs are calculated</h3>
<p>Cost is the SPARCS "Total Costs" field: each stay's billed charges multiplied by that hospital's cost-to-charge ratios, which NYSDOH takes from the hospital's annual Institutional Cost Report. It measures what the hospital spent on that inpatient stay. It does not include physician fees billed separately, outpatient or clinic care, or what any insurer or patient paid.
The cost above the insured pattern is the number of extra uninsured follow-up stays at H+H, times the average cost of an uninsured follow-up stay at H+H ({money(cps)}). Extra stays are counted two ways: against each H+H hospital's own insured follow-up rate ({ex_within:.0f}), and against H+H's citywide share of insured follow-up stays ({ex_city:.0f}).</p>
<h3>Limits</h3>
<ul><li>Counts are stays, not people. The file cannot show that a follow-up stay belongs to the same person as a first stay elsewhere.</li>
<li><b>Uninsured stays are a small slice.</b> Self-pay is {pct(T["uf"],(T['uf']+T['i_f']+T['mf']+T['o_f'])):.1f}% of fracture first stays and {pct(SC["ALL"]["scope_uninsured"],SC["ALL"]["scope_all_payers"]):.1f}% of the diabetes, heart failure and COPD admissions here. Insurance is recorded at discharge, and many patients who arrive uninsured are enrolled in Medicaid during the stay and recorded as Medicaid. Self-pay therefore undercounts patients who arrived uninsured.</li>
<li><b>Inpatient stays only.</b> The public file has hospital admissions only. Most fracture care, including emergency visits without admission and clinic follow-up, is not in it, and neither are the many admissions where these conditions are a secondary diagnosis.</li>
<li>Uninsured counts at single hospitals are small, and a few stays can move a rate.</li>
<li>Shorter stays can reflect early discharge, transfer or patients leaving on their own; the file does not say why.</li></ul>
</div>'''
p8=page('Notes','How this was made, data sources and methods','',notes,8,foot=False)

css=open('code/style.css').read()+'''
.tiles.t4{grid-template-columns:repeat(4,minmax(0,1fr))}.tiles.t3{grid-template-columns:repeat(3,minmax(0,1fr))}
h3{font-size:14px;margin:12px 0 4px}
.pol{background:#f3f5f8;border-radius:10px;padding:8px 14px;margin:4px 0 6px}.pol h3{margin:2px 0 4px}
.polintro{margin:0 0 4px;font-size:12.5px;line-height:1.45}.scale{font-size:12px;line-height:1.45;color:#3a4350;background:#f7f8fa;border-left:3px solid #257de0;padding:6px 10px;margin:0 0 8px}.pol ol{margin:0;padding-left:20px;font-size:12.5px;line-height:1.5}
.note{font-size:12.5px;color:#4d5866}
.notes{font-size:12px;line-height:1.5}.notes p{margin:2px 0 6px}.notes ul{margin:2px 0 6px;padding-left:18px}.notes h3{margin:10px 0 2px}
table.dm{width:100%;border-collapse:collapse;font-size:11.5px;margin:4px 0}table.dm th{text-align:left;font-size:10.5px;color:var(--muted);font-weight:600;border-bottom:1px solid #d9dde3;padding:4px 5px;vertical-align:bottom}
table.dm td{padding:4px 5px;border-bottom:1px solid #eef0f3}.m2{color:#8a939e}
@media(max-width:820px){.page{width:auto;margin:12px 8px;padding:0 14px 14px;min-height:0}.band{margin:0 -14px 14px;padding:10px 14px;flex-direction:column;gap:2px}.tiles.t4,.tiles.t3{grid-template-columns:repeat(2,minmax(0,1fr))}table.dm{font-size:10.5px}}
'''
doc=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Patient Redirection and Hospital Business Practices</title>
<meta name="claude:search" content="An eight-page dashboard on patient redirection and hospital business practices in New York City, from public SPARCS hospital discharge data: uninsured fracture follow-up stays, severity-adjusted stay lengths and costs for diabetes, heart failure and COPD by hospital, costs, readmission options, potential policy avenues and notes on methods and data sources.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{p1}{p2}{p3}{p4}{p5}{p6}{p7}{p8}</body></html>'''
open('index.html','w').write(doc); print(len(doc))
