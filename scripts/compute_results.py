"""Independently recompute supported summaries from reconstructed study and report data."""
import csv
import json
import math
import statistics as st
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(name):
    with (ROOT/'data'/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))

# Preserve the distinction between absence of reporting and documented inadequacy.
STATUS={'1':'met','.5':'partial','.5$^{v}$':'partial','.5$^{c}$':'partial','$\\times$':'inadequate','s':'single','nr':'not_reported','--':'not_applicable'}
POINTS={'met':1,'partial':.5,'inadequate':0,'single':0,'not_reported':0}
EV=[f'EV{i}' for i in range(1,7)]
QA=[f'QA{i}' for i in range(1,5)]

def qa_score(row):
    # Calculate the score from individual criteria, not the printed total.
    return sum(float(row[k]) for k in QA)

def ev_values(row):
    return [STATUS[row[k]] for k in EV if STATUS[row[k]]!='not_applicable']

def dve(row, scenario='primary'):
    values=ev_values(row)
    if scenario=='omit_nr': values=[v for v in values if v!='not_reported']
    if not values: return None
    return st.mean(1 if (scenario=='impute_nr' and v=='not_reported') or (scenario=='impute_nr_partial' and v in ('not_reported','partial')) else POINTS[v] for v in values)

def ranks(values):
    # Average tied ranks, as required for Spearman correlation.
    order=sorted(range(len(values)),key=lambda i:values[i]); out=[0.0]*len(values); i=0
    while i<len(order):
        j=i+1
        while j<len(order) and values[order[j]]==values[order[i]]: j+=1
        for p in order[i:j]: out[p]=(i+1+j)/2
        i=j
    return out

def spearman(x,y):
    pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None]
    return st.correlation(ranks([a for a,b in pairs]),ranks([b for a,b in pairs]))

def main():
    (ROOT/'results').mkdir(exist_ok=True)
    s=read('studies.csv'); r=read('reports.csv'); checks=[]
    def check(name,observed,expected):
        passed=observed==expected
        checks.append({'check':name,'observed':observed,'expected':expected,'pass':passed})
    check('Study IDs', sorted(int(x['study_id']) for x in s),list(range(1,79)))
    check('Unique report keys',len({x['bib_key'] for x in r}),107)
    check('Report dispositions',dict(Counter(x['disposition'] for x in r)),{'included':79,'not_retrieved':11,'excluded_full_text':17})
    check('Exclusion codes',dict(Counter(x['disposition_code'] for x in r if x['disposition']!='included')),{'NR':11,'EC4':13,'NI-IC2':3,'NI-IC1':1})
    check('Included study links',dict(Counter(x['analysis_role'] for x in r if x['disposition']=='included')),{'primary':78,'extension':1})
    # This checks the transcription of authorship metadata, not the act of reading.
    check('Reported first-author full-text attribution',sum(x['full_text_read_by']=='first author' for x in r),96)
    check('Full-text attribution matches retrieval status', all((x['full_text_read_by']=='first author') == (x['disposition']!='not_retrieved') for x in r),True)
    check('Study-to-report citation links', sorted((x['study_id'],x['bib_key']) for x in r if x['disposition']=='included'), sorted((x['study_id'],k) for x in s for k in x['citation_keys'].split(';')))
    check('One primary report per study', sorted(x['study_id'] for x in r if x['analysis_role']=='primary'), sorted(x['study_id'] for x in s))
    check('Encryption evidence',dict(Counter(x['encryption'] for x in s)),{'D1':38,'D1p':22,'D2':5,'I':13})
    check('Task',dict(Counter(x['task'] for x in s)),{'MD':42,'TC':19,'MD+TC':13,'CC':4})
    check('IC3 evidence',dict(Counter(x['ic3_evidence'] for x in s)),{'A':60,'Bf':8,'Br':3,'Bf+r':2,'Bl':1,'Bc':1,'Bn':3})
    check('Venue tier',dict(Counter(x['tier'] for x in s)),{'A':50,'B':24,'C':4})
    check('Source type, studies',dict(Counter(x['source_type'] for x in s)),{'P':75,'A':2,'C':1})
    check('QA row sums',sum(qa_score(x)==float(x['QA_sum']) for x in s),78)
    check('DVE row sums and denominators',sum(math.isclose(dve(x),float(x['DVE'].split('/')[0])/float(x['DVE'].split('/')[1])) and len(ev_values(x))==int(x['DVE'].split('/')[1]) for x in s),78)
    summary={
        "corpus": {"studies": len(s), "reports": len(r),
                   "encryption": dict(Counter(x["encryption"] for x in s)),
                   "task": dict(Counter(x["task"] for x in s)),
                   "ic3": dict(Counter(x["ic3_evidence"] for x in s)),
                   "venue_tier": dict(Counter(x["tier"] for x in s)),
                   "qa_mean": round(st.mean(qa_score(x) for x in s), 2),
                   "qa_median": st.median(qa_score(x) for x in s)}
    }
    expected=[[9,46,6,0,17,0],[9,44,2,0,23,0],[3,30,0,0,45,0],[4,37,0,0,35,2],[12,43,0,20,3,0],[6,32,0,0,40,0]]
    order=['met','partial','inadequate','single','not_reported','not_applicable']
    evrows=[]
    for k,target in zip(EV,expected):
        c=Counter(STATUS[x[k]] for x in s); observed=[c[v] for v in order]
        check(k+' status frequencies',observed,target)
        evrows.append({'criterion':k,**{v:c[v] for v in order},'applicable':len(s)-c['not_applicable'],'nr_imputed_met':c['met']+c['not_reported'],'nr_and_partial_imputed_met':c['met']+c['not_reported']+c['partial']})
    totals=Counter(v for x in s for v in ev_values(x)); check('Applicable EV pairs',sum(totals.values()),466)
    check('EV total by status',dict(totals),{'met':43,'partial':232,'inadequate':8,'single':20,'not_reported':163})
    scenarios={k:round(100*st.mean(v for x in s if (v:=dve(x,k)) is not None),1) for k in ['primary','impute_nr','impute_nr_partial','omit_nr']}
    check('DVE scenarios, percent',scenarios,{'primary':34.1,'impute_nr':69.2,'impute_nr_partial':94.0,'omit_nr':51.8})
    check('Number of fully met criteria per study',dict(Counter(str(ev_values(x).count('met')) for x in s)),{'0':45,'1':23,'2':10})
    strict=[x for x in s if x['encryption']=='D1' and x['task'] in ('MD','MD+TC')]
    check('Strict set',len(strict),26);check('Strict set level A',sum(x['ic3_evidence']=='A' for x in strict),19)
    check('QA mean',round(st.mean(qa_score(x) for x in s),2),2.76)
    check('QA median',st.median(qa_score(x) for x in s),2.5)
    summary['dve_scenarios_percent']=scenarios
    summary['ev_totals']=dict(totals)
    summary['QA_counts']={k:dict(Counter(x[k] for x in s)) for k in QA}
    summary['years_from_primary_bibliography']=dict(Counter(x['year_bibliographic'] for x in r if x['analysis_role']=='primary'))
    ab=[x for x in s if x['tier'] in ('A','B')]
    summary['spearman_tier_AB']={k:round(spearman([dve(x,k) for x in ab],[qa_score(x) for x in ab]),2) for k in scenarios}
    summary['spearman_QA3_primary']=round(spearman([dve(x) for x in ab],[float(x['QA3']) for x in ab]),2)
    summary['spearman_venue_primary']=round(spearman([dve(x) for x in ab],[int(x['tier']=='A') for x in ab]),2)
    summary['subset_summary']={}
    for name,subset in [('all',s),('level_A',[x for x in s if x['ic3_evidence']=='A']),('level_B',[x for x in s if x['ic3_evidence']!='A']),('strict',strict),('strict_A',[x for x in strict if x['ic3_evidence']=='A']),('strict_B',[x for x in strict if x['ic3_evidence']!='A'])]:
        v=Counter(y for x in subset for y in ev_values(x)); n=sum(v.values())
        summary['subset_summary'][name]={'n':len(subset),'D1':sum(x['encryption'] in ('D1','D1p') for x in subset),'detection':sum(x['task'] in ('MD','MD+TC') for x in subset),'ev_met_percent':round(100*v['met']/n,1),'ev_nr_percent':round(100*v['not_reported']/n,1)}
    # Published expected values are used only for comparisons, never as computed outputs.
    inputs=json.loads((ROOT/'data/reported_inputs.json').read_text())
    by_key={k:x for x in s for k in x['citation_keys'].split(';')}
    memberships={key:{by_key[k]['study_id'] for k in inputs[key]} for key in ['borderline_inclusions','doh_family','identifier_inputs','raw_byte_inputs']}
    check('Explicit borderline members',len(memberships['borderline_inclusions']),7)
    check('Explicit DoH-family members',len(memberships['doh_family']),4)
    check('Explicit identifier-input members',len(memberships['identifier_inputs']),19)
    check('Explicit raw-byte members',len(memberships['raw_byte_inputs']),18)
    # Reproduce the recoverable columns of the sensitivity table, without inventing V2/FS/knowledge codes.
    sets={'all':s,'without_borderline':[x for x in s if x['study_id'] not in memberships['borderline_inclusions']],
          'without_doh_family':[x for x in s if x['study_id'] not in memberships['doh_family']],
          'without_both':[x for x in s if x['study_id'] not in memberships['borderline_inclusions']|memberships['doh_family']],
          'level_A':[x for x in s if x['ic3_evidence']=='A'],'level_B':[x for x in s if x['ic3_evidence']!='A'],
          'strict':strict,'strict_A':[x for x in strict if x['ic3_evidence']=='A'],'strict_B':[x for x in strict if x['ic3_evidence']!='A']}
    sens=[]
    expected_sens=[[78,60,55,9.2,35.0],[71,53,51,9.2,33.4],[74,56,51,9.5,32.6],[68,50,48,9.3,31.4],[60,43,43,7.8,34.8],[18,17,12,14.0,35.5],[26,26,26,9.1,41.6],[19,19,19,8.0,39.8],[7,7,7,12.2,46.3]]
    for (name,group),expected_row in zip(sets.items(),expected_sens):
        c=Counter(v for x in group for v in ev_values(x)); n=sum(c.values())
        row=dict(subset=name,n=len(group),D1=sum(x['encryption'] in ('D1','D1p') for x in group),detection=sum(x['task'] in ('MD','MD+TC') for x in group),EV_met_percent=round(100*c['met']/n,1),EV_NR_percent=round(100*c['not_reported']/n,1))
        sens.append(row);check('Sensitivity '+name,list(row.values())[1:],expected_row)
    # Cross-tabulate only dimensions explicitly present in the source tables.
    strata={'all':s,'D1_any':[x for x in s if x['encryption'] in ('D1','D1p')],**{k:[x for x in s if x['encryption']==k] for k in ['D1','D1p','D2','I']},'detection':[x for x in s if x['task'] in ('MD','MD+TC')],'classification':[x for x in s if x['task'] in ('TC','CC')],'D1_detection':[x for x in s if x['encryption'] in ('D1','D1p') and x['task'] in ('MD','MD+TC')]}
    strata_rows=[]
    for name,group in strata.items():
        row={'subset':name,'n':len(group),'artifact_link':sum(float(x['QA4'])==1 for x in group),'identifier_inputs':sum(x['study_id'] in memberships['identifier_inputs'] for x in group),'raw_byte_inputs':sum(x['study_id'] in memberships['raw_byte_inputs'] for x in group)}
        for k in EV:
            row[k+'_met']=sum(STATUS[x[k]]=='met' for x in group)
            row[k+'_NR']=sum(STATUS[x[k]]=='not_reported' for x in group)
        strata_rows.append(row)
    check('Encryption-task table detection counts',[sum(x['task'] in ('MD','MD+TC') for x in strata[k]) for k in ['D1','D1p','D2','I']],[26,13,4,12])
    check('Year totals',summary['years_from_primary_bibliography'],{'2021':2,'2022':8,'2023':9,'2024':4,'2025':26,'2026':29})
    check('Spearman DVE vs QA, scenarios',summary['spearman_tier_AB'],{'primary':.26,'impute_nr':-.11,'impute_nr_partial':.29,'omit_nr':.20})
    check('Spearman DVE vs QA3',summary['spearman_QA3_primary'],.03)
    check('Spearman DVE vs venue',summary['spearman_venue_primary'],.05)
    # Match union is reproduced from reported matches, not from the unavailable reference lists.
    overlap={k:sorted({by_key[v]['study_id'] for v in vals}, key=int) for k,vals in inputs['reference_list_matches'].items()}
    union=set().union(*map(set,overlap.values()))
    check('Reported reference-list match union',len(union),11)
    summary['reference_list_overlap_from_reported_matches']={'matches_by_review':overlap,'union_n':len(union),'percent':round(100*len(union)/len(s),1)}
    # These are arithmetic checks on aggregate inputs; they are not independent search replications.
    counts=inputs['search_counts']; exported=sum(x['exported'] for x in counts.values()); within=sum(x['within_source_duplicates'] for x in counts.values()); duplicates=within+inputs['cross_source_duplicates']; screened=exported-duplicates; excluded=sum(inputs['screening_exclusions'].values()); sought=screened-excluded+inputs['other_methods_reports_sought']
    summary['prisma_from_reported_counts']={'identified':exported,'duplicates':duplicates,'screened':screened,'screening_excluded':excluded,'reports_sought':sought,'not_retrieved':sum(x['disposition']=='not_retrieved' for x in r),'full_text_excluded':sum(x['disposition']=='excluded_full_text' for x in r),'included_reports':sum(x['disposition']=='included' for x in r),'included_studies':len(s)}
    check('PRISMA arithmetic from reported aggregates',[exported,duplicates,screened,excluded,sought],[3763,1271,2492,2416,107])
    # Invert the exact hypergeometric tails for a finite-population equal-tailed interval.
    def interval(N,n,k):
        def probability(K,x):
            return math.comb(K,x)*math.comb(N-K,n-x)/math.comb(N,n) if 0<=x<=K and 0<=n-x<=N-K else 0
        feasible=[K for K in range(N+1) if sum(probability(K,x) for x in range(k,n+1))>=.025 and sum(probability(K,x) for x in range(k+1))>=.025]
        return [min(feasible),max(feasible)]
    vs=inputs['venue_sample']; ss=inputs['screening_sample']
    intervals={'confirmed_probable':interval(vs['population'],vs['sample_size'],vs['confirmed_or_probable']),'including_uncertain':interval(vs['population'],vs['sample_size'],vs['including_uncertain']),'screening_upper':interval(ss['population'],ss['sample_size'],ss['reversals'])[1]}
    summary['hypergeometric_from_reported_sample_counts']=intervals
    check('Hypergeometric intervals',intervals,{'confirmed_probable':[26,98],'including_uncertain':[38,115],'screening_upper':22})
    def output_csv(name,rows):
        with (ROOT/'results'/name).open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # Provide actual per-study calculations for downstream reproduction.
    output_csv('study_scores.csv',[{'study_id':x['study_id'],'QA':qa_score(x),'EV_applicable':len(ev_values(x)),**{k:dve(x,k) for k in scenarios}} for x in s])
    # Check the recovered counts against the printed stratification table.
    for field,expected_row in {'n':[78,60,38,22,5,13,55,23,39],
                               'artifact_link':[31,21,10,11,2,8,22,9,13],
                               'identifier_inputs':[19,14,9,5,1,4,15,4,10],
                               'raw_byte_inputs':[18,18,12,6,0,0,10,8,10],
                               'EV1_met':[9,4,3,1,1,4,7,2,3],
                               'EV2_met':[9,8,3,5,1,0,7,2,6],
                               'EV3_met':[3,2,1,1,0,1,3,0,2],
                               'EV4_met':[4,2,1,1,1,1,4,0,2],
                               'EV5_met':[12,10,6,4,1,1,10,2,8],
                               'EV6_met':[6,4,3,1,0,2,6,0,4],
                               'EV2_NR':[23,16,15,1,1,6,19,4,13],
                               'EV3_NR':[45,32,22,10,3,10,31,14,19],
                               'EV6_NR':[40,31,22,9,2,7,30,10,23]}.items():
        check('Stratification '+field,[row[field] for row in strata_rows],expected_row)
    output_csv('sensitivity_recomputed_columns.csv',sens)
    output_csv('strata_recomputed_columns.csv',strata_rows)
    output_csv('year_totals.csv',[{'year':k,'studies':v} for k,v in sorted(summary['years_from_primary_bibliography'].items())])
    with (ROOT/'results/ev_status_counts.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(evrows[0]));w.writeheader();w.writerows(evrows)
    (ROOT/'results/recomputed_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'results/checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    failures=[x for x in checks if not x['pass']]
    print(f'{len(checks)-len(failures)}/{len(checks)} checks passed; {len(failures)} mismatches.')
    for x in failures: print(x)
    print('Scope: transcription, arithmetic and recovered study-level coding only; no primary-source or original-search validation.')
    if failures: raise SystemExit(1)

if __name__=='__main__': main()
