# Builds index.html from build/frac.json, build/chron.json and the CSVs in data/. Run from the repository root.
import json, html
d=json.load(open('build/frac.json'))
G,T,H=d['G'],d['T'],d['hosp']
COL={'hh':'#257de0','sn':'#00a383','other':'#5d6672'}
TXT={'hh':'#1b64b8','sn':'#00745d','other':'#4d5866'}
GN={'hh':'NYC Health + Hospitals','sn':'Other safety net','other':'Not safety net'}
e=html.escape
def pct(a,b): return 100*a/b if b else 0
def sig2(x):
    # Round to 2 significant figures, the site's rule for dollar amounts and headline counts.
    import math
    return round(x, 1-int(math.floor(math.log10(abs(x))))) if x else 0
def money(x):
    v=sig2(x)
    for d,u in ((1e9,'B'),(1e6,'M'),(1e3,'K')):
        if abs(v)>=d: return f'${v/d:g}{u}'
    return f'${v:g}'
def cnt(x): return f'{int(sig2(x)):,}'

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

def div(rows, lim=3, W=760, LW=180, RH=24):
    PW=W-LW-300; top=22; Hh=top+RH*len(rows)+8; x0=LW+PW/2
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

import collections, os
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
     'Hospital groups follow the DOHMH safety-net hospital list. For insights generation only; not an official report. Methods, code and notes: Notes tab and '+REPO.replace('https://','')+'.</p>')
CAV='<p><b>Read with care:</b> counts are hospital stays, not people. Insurance is as recorded at discharge. Uninsured numbers at single hospitals are small.</p>'
NP=8
def page(kicker,title,sub,body,n,foot=True):
    return (f'<section class="page"><div class="band"><span>Patient Redirection and Hospital Business Practices</span><span>Initial look at public data</span></div>'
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
 legend_groups()+hbar(rows,40,ticks=[0,10,20,30,40],LW=210)+'<h3>Share of fracture stays at H+H, by payer, 2018 to 2024</h3>'+leg2+pair(prow,RH=38),2)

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
AD=list(csv.DictReader(open('data/adult_stays_excluding_labor_delivery_2024.csv')))
ADS=lambda k: sum(int(r[k]) for r in AD)
ACN=ADS('all_adult_non_ld'); aCM=ADS('cm'); aCOPD=ADS('copd'); aFR=ADS('frac_first'); aFS=ADS('frac_followup'); aALL=aCM+aCOPD+aFR+aFS
notes=f'''<div class="notes">
<p class="prelude">The key to leveraging AI tools for public health is a deep human understanding of the issue, gained through clinical or other practice, talking to people, providing services, reading deeply. Understanding the data sources through direct source material reading. Then guiding the AI tools specifically and iterating on how to visualize the data. Ultimately for finalizing rigorous data checking. Public health can apply AI tools responsibly to learn from the data to guide decisions and programs and tell more timely stories in the public domain.</p>
<h3>How this was made</h3>
<p><b>This is an exploratory analysis, done purely to generate insights. It is not an official report, finding or position.</b></p>
<p>Claude, Anthropic's AI model, did the analysis, wrote the code and drafted these pages in Claude Duet, an Anthropic app.
Claude ran every query through the GrayTrail connector, which gives read-only SQL access to a copy of the public SPARCS discharge file. All SQL and code are at {REPO.replace("https://","")} so anyone can check and rerun them.</p>
<h3>Data sources</h3>
<ul><li><b>NYS SPARCS Hospital Inpatient Discharges (De-identified), 2018 to 2024</b>, NYS Department of Health, health.data.ny.gov. One row per hospital stay.</li>
<li><b><a href="https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcare-accountability-report-2026.pdf">NYC Health Department, 2026 Healthcare Accountability Report</a></b>, Milliman's analysis of City employee health plan claims for the NYC Office of Labor Relations under Local Law 78: calendar year 2024, City PPO allowed amounts, inpatient price as a percent of Medicare. Used only for the price chart on the Who carries the cost tab and story card 3. The figures were taken from Milliman's calendar year 2023 to 2025 tables as loaded in the GrayTrail Accountability connector, where they are labeled as a draft source. A few figures may differ slightly from the published report.</li><li><b>DOHMH safety-net hospital list</b>, used to group hospitals into NYC Health + Hospitals, other safety net and not safety net.</li>
<li><b>AHRQ Clinical Classifications Software Refined (CCSR)</b> categories and <b>3M APR-DRG severity of illness</b> levels, as published in SPARCS.</li></ul>
<h3>Definitions</h3>
<ul><li><b>Who is counted:</b> stays at hospitals in the five NYC counties. The Summary, Who goes where and Who carries the cost tabs count adults (18 and over) in 2024, leaving out labor and delivery stays; the other tabs count patients aged 18 to 69.</li><li><b>Labor and delivery</b> means a principal diagnosis in the CCSR pregnancy, childbirth and the puerperium chapter (PRG). Leaving those out, NYC hospitals had {ACN:,} adult stays in 2024 for any cause; these conditions are {aALL:,} of them.</li><li><b>Heart, blood vessel and diabetes stays</b> (Summary, Who goes where, Who carries the cost): principal diagnosis in any CCSR circulatory category (CIR), or CCSR END002 or END003 (diabetes without or with complication), all admission types, 2024. COPD (RSP008) is counted separately.</li><li><b>Medicaid and Medicare</b> are the primary payer recorded as Medicaid or Medicare, including their managed care plans. Other payers, such as workers' compensation and other government programs, are shown as other payer.</li>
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
<li><b>Uninsured stays are a small slice.</b> Self-pay is {pct(T["uf"],(T['uf']+T['i_f']+T['mf']+T['o_f'])):.0f}% of fracture first stays and {pct(SC["ALL"]["scope_uninsured"],SC["ALL"]["scope_all_payers"]):.0f}% of the diabetes, heart failure and COPD admissions here. Insurance is recorded at discharge, and many patients who arrive uninsured are enrolled in Medicaid during the stay and recorded as Medicaid. Self-pay therefore undercounts patients who arrived uninsured.</li>
<li><b>Inpatient stays only.</b> The public file has hospital admissions only. Most fracture care, including emergency visits without admission and clinic follow-up, is not in it, and neither are the many admissions where these conditions are a secondary diagnosis.</li>
<li>Uninsured counts at single hospitals are small, and a few stays can move a rate.</li>
<li>Shorter stays can reflect early discharge, transfer or patients leaving on their own; the file does not say why.</li></ul>
</div>'''
p8=page('Notes','How this was made, data sources and methods','',notes,8,foot=False)

# ================= story tabs: summary, who goes where, who carries the cost =================
PCOL={'U':'#c4501b','MD':'#f0a32f','C':'#6a3fb5','MC':'#9fb0c4','O':'#d9dee5'}
PN={'U':'Uninsured','MD':'Medicaid','C':'Commercial','MC':'Medicare','O':'Other payer'}
GS={'hh':'H+H','sn':'Other safety net','other':'Not safety net'}
def load(fn,k):
    D=collections.defaultdict(lambda:[0,0.0])
    for r in csv.DictReader(open(fn)):
        D[(r['g'],r[k],r['p'])][0]+=int(r['n']); D[(r['g'],r[k],r['p'])][1]+=float(r['cost'])
    return D
CM=load('data/cardiometabolic_by_group_payer_2024_adults.csv','cond')
FR=load('data/fractures_by_group_payer_2024_adults.csv','stay')
GR=('hh','sn','other'); PY=('U','MD','C','MC','O')
def n(D,k,g=None,p=None):
    return sum(v[0] for (gg,kk,pp),v in D.items() if kk==k and (g is None or gg==g) and (p is None or pp in (p if isinstance(p,tuple) else (p,))))
def c(D,k,g=None,p=None):
    return sum(v[1] for (gg,kk,pp),v in D.items() if kk==k and (g is None or gg==g) and (p is None or pp in (p if isinstance(p,tuple) else (p,))))
def stack(rows, W=760, LW=150, RH=30, segcol=None, segname=None, nlab=True):
    """rows: dict(name, parts=[(key,count)], bold?) -> 100% stacked bar, % inside segments, n at right"""
    RW=110; PW=W-LW-RW; top=6; Hh=top+RH*len(rows)+4
    s=[f'<svg class="chart" viewBox="0 0 {W} {Hh}" role="img">']
    for i,r in enumerate(rows):
        y=top+i*RH; tot=sum(v for _,v in r['parts']); x=LW
        s.append(f'<g class="row"><text class="name{" b" if r.get("bold") else ""}" x="{LW-8}" y="{y+RH/2+4}" text-anchor="end">{e(r["name"])}</text>')
        for k,v in r['parts']:
            w=PW*v/tot if tot else 0
            s.append(f'<rect x="{x:.1f}" y="{y+4}" width="{w:.1f}" height="{RH-8}" fill="{segcol[k]}"><title>{segname[k]}: {v:,} ({100*v/tot:.0f}%)</title></rect>')
            if w>30:
                dark=segcol[k] in ('#d9dee5','#9fb0c4','#f0a32f')
                s.append(f'<text class="seg" x="{x+w/2:.1f}" y="{y+RH/2+4}" text-anchor="middle" fill="{"#14181f" if dark else "#fff"}">{100*v/tot:.0f}%</text>')
            x+=w
        s.append(f'<text class="val" x="{LW+PW+8}" y="{y+RH/2+4}">n = {tot:,}</text></g>')
    s.append('</svg>'); return ''.join(s)
def leg(cols,names,keys):
    return '<div class="legend">'+''.join(f'<span><i style="background:{cols[k]}"></i>{names[k]}</span>' for k in keys)+'</div>'
def where_rows(D,k):
    rows=[dict(name=PN[p],parts=[(g,n(D,k,g,p)) for g in GR]) for p in ('U','MD','C','MC')]
    rows.append(dict(name='All stays',parts=[(g,n(D,k,g)) for g in GR],bold=True))
    return rows
def mix_rows(D,k):
    return [dict(name=GS[g],parts=[(p,n(D,k,g,p)) for p in PY]) for g in GR]+[dict(name='All NYC hospitals',parts=[(p,n(D,k,None,p)) for p in PY],bold=True)]
GL=leg(COL,GS,GR); PL=leg(PCOL,PN,PY)
def sh(D,k,g,p=None): return pct(n(D,k,g,p),n(D,k,None,p))
SAFE=('hh','sn')
def sf(D,k,p=None): return sh(D,k,'hh',p)+sh(D,k,'sn',p)

cmN=n(CM,'CM'); copdN=n(CM,'COPD'); frN=n(FR,'f'); fsN=n(FR,'s'); allN=cmN+copdN+frN+fsN
UM=('U','MD')
def umcost(g): return c(CM,'CM',g,UM)+c(CM,'COPD',g,UM)+c(FR,'f',g,UM)+c(FR,'s',g,UM)
def umn(g): return n(CM,'CM',g,UM)+n(CM,'COPD',g,UM)+n(FR,'f',g,UM)+n(FR,'s',g,UM)
def alln(g): return n(CM,'CM',g)+n(CM,'COPD',g)+n(FR,'f',g)+n(FR,'s',g)
def ccost(g): return c(CM,'CM',g,'C')+c(CM,'COPD',g,'C')+c(FR,'f',g,'C')+c(FR,'s',g,'C')
def cn(g): return n(CM,'CM',g,'C')+n(CM,'COPD',g,'C')+n(FR,'f',g,'C')+n(FR,'s',g,'C')
UMT=sum(umcost(g) for g in GR)
def bn(x): return money(x)


# ---- City PPO hospital prices, from the 2026 Healthcare Accountability Report (Milliman, Local Law 78)
LL=list(csv.DictReader(open('data/city_ppo_inpatient_price_pct_medicare_2024.csv')))
NYP=next(r['ip'] for r in LL if r['name'].startswith('NewYork'))

# ---- Summary tab
vol=(f'<div class="vol"><div class="vt"><div class="vn">{cnt(aALL)}</div><div class="vl">adult hospital stays in NYC in 2024 for these conditions, {aALL/ACN*100:.0f}% of all {cnt(ACN)} adult stays outside labor and delivery</div></div>'
 f'<div class="vt"><div class="vn">{cnt(aCM)}</div><div class="vl">heart, blood vessel and diabetes stays</div></div>'
 f'<div class="vt"><div class="vn">{cnt(aFR+aFS)}</div><div class="vl">fracture stays ({cnt(aFR)} first, {cnt(aFS)} follow-up)</div></div>'
 f'<div class="vt"><div class="vn">{cnt(aCOPD)}</div><div class="vl">COPD stays</div></div></div>')
cards=[
 ('where','1','Uninsured and Medicaid patients land on the safety net',f'{sf(CM,"CM",UM):.0f}%',
  f'of uninsured and Medicaid heart and diabetes stays are at H+H or other safety-net hospitals, which have {sf(CM,"CM"):.0f}% of all such stays. Fractures: {sf(FR,"f","U"):.0f}% of uninsured first stays.'),
 ('where','2','Commercially insured patients go elsewhere',f'{sh(CM,"CM","other","C"):.0f}%',
  f'of commercially insured heart and diabetes stays are at hospitals outside the safety net, which have {sh(CM,"CM","other"):.0f}% of all such stays. Fractures: {sh(FR,"f","other","C"):.0f}% of commercial first stays, vs {sh(FR,"f","other"):.0f}% of all.'),
 ('money','3','Commercial insurance is where hospitals make money',
  f'{NYP}%',
  'of Medicare is what the City employee PPO paid NewYork-Presbyterian for inpatient care in 2024, vs 37% to 68% at H+H hospitals.'),
 ('money','4','The cost of uninsured and Medicaid care falls on the safety net',bn(umcost('hh')+umcost('sn')),
  f'hospital cost of uninsured and Medicaid stays at H+H and other safety-net hospitals in 2024 ({pct(umcost("hh")+umcost("sn"),UMT):.0f}% of the citywide {bn(UMT)}), these conditions only.'),
]
story='<div class="story">'+''.join(
 f'<a class="sc" href="#{t}"><div class="sn">{num}</div><div class="sq">{e(q)}</div><div class="sv">{v}</div><div class="sd">{d}</div><div class="go">See the detail</div></a>' for t,num,q,v,d in cards)+'</div>'
lead=('<p class="lede">Commercially insured patients, whose plans pay hospitals the most, are concentrated at hospitals outside the safety net. '
      'Uninsured and Medicaid patients, and the cost of their care, are concentrated at NYC Health + Hospitals and other safety-net hospitals. '
      'That is the pattern the modern form of patient dumping would produce. Public data shows where stays happen, not why.</p>')
p_sum=page('NYC hospitals, 2024','Patient Redirection and Hospital Business Practices: Initial Look at Public Data','',
 lead+vol+story+
 f'<h3>Where each payer\'s heart and diabetes stays happen, 2024</h3>'+GL+stack(where_rows(CM,'CM'),segcol=COL,segname=GS)+
 '<p class="note">n = stays. Read each bar across: it shows the share of that payer\'s stays at each hospital group.</p>'+pol,1)

# ---- Who goes where tab
p_where=page('Who goes where, 2024, adults',
 'Safety-net hospitals take most uninsured and Medicaid stays; commercially insured stays lean to hospitals outside the safety net',
 'Each bar is one payer\'s stays, split by the hospital group where they happened. Compare each payer\'s bar with the All stays bar.',
 GL+f'<h3>Heart, blood vessel and diabetes stays (n = {cmN:,})</h3>'+stack(where_rows(CM,'CM'),segcol=COL,segname=GS)+
 f'<h3>Fracture first stays (n = {frN:,})</h3>'+stack(where_rows(FR,'f'),segcol=COL,segname=GS)+
 f'<h3>Fracture follow-up stays (n = {fsN:,})</h3>'+stack(where_rows(FR,'s'),segcol=COL,segname=GS)+
 f'<h3>COPD stays (n = {copdN:,})</h3>'+stack(where_rows(CM,'COPD'),segcol=COL,segname=GS),2)

# ---- Who carries the cost tab
ALLAGES=lambda p: p.replace('NYC hospitals, ages 18 to 69.','NYC hospitals, 2024, adults 18 and over, leaving out labor and delivery stays.')
ctab=('<table class="dm"><thead><tr><th>Hospital group</th><th>All stays (n)</th><th>Uninsured and Medicaid stays (n)</th><th>Hospital cost of uninsured and Medicaid stays</th><th>Commercial stays (n)</th><th>Hospital cost of commercial stays</th></tr></thead><tbody>'
 +''.join(f'<tr><td style="color:{TXT[g]};font-weight:600">{GN[g]}</td><td>{alln(g):,}</td><td>{umn(g):,} <span class=m2>({pct(umn(g),alln(g)):.0f}%)</span></td><td><b>{bn(umcost(g))}</b></td><td>{cn(g):,} <span class=m2>({pct(cn(g),alln(g)):.0f}%)</span></td><td>{bn(ccost(g))}</td></tr>' for g in GR)
 +f'<tr><td><b>All NYC hospitals</b></td><td><b>{sum(alln(g) for g in GR):,}</b></td><td><b>{sum(umn(g) for g in GR):,}</b></td><td><b>{bn(UMT)}</b></td><td><b>{sum(cn(g) for g in GR):,}</b></td><td><b>{bn(sum(ccost(g) for g in GR))}</b></td></tr></tbody></table>')
umrows=[dict(name=GN[g],g=g,v=umcost(g)/1e6,label=f'{bn(umcost(g))} <tspan class="muted">n = {umn(g):,} stays</tspan>') for g in GR]
crows3=[dict(name=GN[g],g=g,v=ccost(g)/1e6,label=f'{bn(ccost(g))} <tspan class="muted">n = {cn(g):,} stays</tspan>') for g in GR]
vmax=max(max(umcost(g),ccost(g)) for g in GR)/1e6*1.02
prow=[dict(name=r['name'],g=r['g'],v=int(r['ip']),label=f'{r["ip"]}% <tspan class="muted">'+(f'n = {int(r["admits"]):,} admits · {money(int(r["pa"]))} per admit' if r['admits'] else 'admits not shown (under 25)')+'</tspan>') for r in LL]
price=('<div class="pricebox"><h3>What the City employee PPO paid each NYC hospital for inpatient care, 2024, as a percent of Medicare</h3>'
 '<p class="dn">Source: <a href="https://www.nyc.gov/assets/doh/downloads/pdf/about/healthcare-accountability-report-2026.pdf">NYC Health Department, 2026 Healthcare Accountability Report</a> (Milliman analysis for the NYC Office of Labor Relations, Local Law 78), City PPO allowed amounts. '
 'Dashed line: Medicare (100%). Across all hospitals the PPO paid 237% of Medicare ($41K per admit, n = 38,043 admits). Hospitals are grouped by the main campus of each Medicare provider number; some provider numbers cover several campuses.</p>'
 +GL+hbar(prow,360,ticks=[0,100,200,300],fmt=lambda v:f'{v:.0f}%',ref=100,LW=210)+'</div>')
p_money=page('Who carries the cost, 2024, adults',
 f'Safety-net hospitals carry {bn(umcost("hh")+umcost("sn"))} of the {bn(UMT)} cost of uninsured and Medicaid stays',
 'Heart, blood vessel and diabetes, COPD and fracture stays together. Cost is each stay\'s billed charges times the hospital\'s cost-to-charge ratio (Notes tab): what the hospital spent, not what anyone paid.',
 PL+'<h3>Payer mix of these stays at each hospital group</h3>'+stack(mix_rows({**{(g,'X',p):[n(CM,'CM',g,p)+n(CM,'COPD',g,p)+n(FR,'f',g,p)+n(FR,'s',g,p),0] for g in GR for p in PY}},'X'),segcol=PCOL,segname=PN)+
 '<h3>Hospital cost of uninsured and Medicaid stays</h3>'+hbar(umrows,vmax,ticks=[0,200,400,600],fmt=lambda v:f'${v:,.0f}M',LW=210)+
 '<h3>Hospital cost of commercially insured stays</h3>'+hbar(crows3,vmax,ticks=[0,200,400,600],fmt=lambda v:f'${v:,.0f}M',LW=210)+
 '<h3>By hospital group</h3>'+ctab+price,3)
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
p_sum,p_where,p_money=map(ALLAGES,(p_sum,p_where,p_money))
TABS=[('summary','Summary',[p_sum]),('where','Who goes where',[p_where]),('money','Who carries the cost',[p_money]),
      ('fractures','Fracture follow-up',[p2]),('stays','Shorter stays',[p3,p4,p5,p6]),('costs','Costs and readmissions',[p7]),('notes','Notes',[p8])]
nav='<nav class="tabs">'+''.join(f'<a href="#{k}" data-t="{k}">{e(l)}</a>' for k,l,_ in TABS)+'</nav>'
panels=''.join(f'<div class="panel" id="{k}">'+''.join(ps)+'</div>' for k,_,ps in TABS)
js='''<script>(function(){var ids=[].map.call(document.querySelectorAll('.panel'),function(p){return p.id});
function show(){var h=(location.hash||'#summary').slice(1);if(ids.indexOf(h)<0)h='summary';
document.querySelectorAll('.panel').forEach(function(p){p.hidden=p.id!==h});
document.querySelectorAll('.tabs a').forEach(function(a){a.classList.toggle('on',a.dataset.t===h)});window.scrollTo(0,0);}
window.addEventListener('hashchange',show);show();window.addEventListener('load',function(){setTimeout(function(){window.scrollTo(0,0)},0)});})();</script>'''
css+='''
.tabs{position:sticky;top:0;z-index:5;display:flex;gap:2px;flex-wrap:wrap;justify-content:center;background:#0f2a4a;padding:8px 10px}
.tabs a{color:#cfe0f5;text-decoration:none;font-size:13px;font-weight:600;padding:7px 12px;border-radius:7px}
.tabs a:hover{background:#1d3d63;color:#fff}.tabs a.on{background:#fff;color:#0f2a4a}
.panel .page{min-height:0}.prelude{font-size:15.5px;line-height:1.6;color:#1f2937;margin:2px 0 14px}.pricebox{margin-top:12px}.pricebox h3{margin-top:2px}.dn{font-size:11.5px;color:#475569;line-height:1.45;margin:0 0 6px}.panel{scroll-margin-top:60px}
.lede{font-size:15px;line-height:1.5;margin:2px 0 10px;color:#1f2933}
.vol{display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;gap:8px;margin:0 0 10px}
.vt{background:#0f2a4a;color:#fff;border-radius:10px;padding:10px 12px}.vt:first-child{background:#14181f}
.vn{font-size:27px;font-weight:800;line-height:1.1}.vl{font-size:11.5px;opacity:.85;line-height:1.35;margin-top:2px}
.story{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin:0 0 8px}
.sc{display:flex;flex-direction:column;border:1px solid #dfe4ea;border-radius:10px;padding:9px 11px;color:inherit;text-decoration:none;background:#fff}
.sc:hover{border-color:#9fb6d3;background:#f8fbff}
.sc .sn{width:22px;height:22px;border-radius:50%;background:#0f2a4a;color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-bottom:5px}
.sq{font-size:13px;font-weight:700;line-height:1.25}.sv{font-size:24px;font-weight:800;color:#c4501b;margin:4px 0 2px}
.sc:nth-child(2) .sv,.sc:nth-child(3) .sv{color:#6a3fb5}.sd{font-size:11px;color:#4d5866;line-height:1.4;flex:1}.go{font-size:11px;font-weight:600;color:#1b64b8;margin-top:6px}
.seg{font-size:11px;font-weight:700}.name.b{font-weight:700}
@media(max-width:820px){.vol,.story{grid-template-columns:repeat(2,minmax(0,1fr))}.tabs a{font-size:12px;padding:6px 8px}}
@media print{.tabs{display:none}.panel[hidden]{display:block!important}}
'''
title='Patient Redirection and Hospital Business Practices'
doc=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="A tabbed dashboard on patient redirection and hospital business practices in New York City, from public SPARCS hospital discharge data: how many heart, diabetes, COPD and fracture stays there are, where uninsured, Medicaid and commercially insured patients are admitted by hospital group, who carries the cost of uninsured and Medicaid care, fracture follow-up stays, severity-adjusted stay lengths, costs, readmission options, policy avenues and methods.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body>{nav}{panels}{js}</body></html>'''
out=os.environ.get('OUT','index.html')
open(out,'w').write(doc); print(out,len(doc))
