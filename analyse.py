import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=%22magnetoencephalography%22+OR+%22MEG%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Epilepsy'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match('epilep|seizure',c),'No epilepsy or seizure term in conditions'):continue
    if bad(not match(r'magnetoencephal|\bMEG\b|OPM.MEG',body),'MEG absent from title, conditions and interventions'):continue
    if bad(not ms,'No primary or secondary outcome names'):continue
    minimum=age.get('minimumAge','Unstated')
    young=minimum!='Unstated' and (int(minimum.split()[0])<18 if 'Year' in minimum else True)
    focus=join(x['measure'] for x in measures if match(r'locali[sz]|surgery|resection|surgical|epileptogenic',x['measure']))
    status=st['overallStatus'].replace('_',' ').lower()
    opm='Yes' if match(r'\bOPM\b|optical(?:ly)? pump',body) else 'No'
    rows.append([n,sponsor,int(young)+int(bool(focus)),minimum, 'Yes' if focus else 'No',opm,status,t,focus or 'No matching measure',link])
rows.sort(key=lambda r:(-r[2],r[5]!='Yes',r[6] not in ['recruiting','not yet recruiting','enrolling by invitation'],r[0]))
both=count(2,2)
assert both>=3
finish(['Trial','Lead organisation','Signals','Minimum age','Localisation or surgery','Optical sensor named','Status','Protocol','Matched outcomes'],
'Magnetoencephalography (MEG) records had to mention epilepsy or seizures in the conditions, MEG in the title, conditions or interventions and at least one named outcome. A numeric minimum age below 18 and an outcome name mentioning localisation, the epileptogenic region, surgery or resection each score one point. Optical sensor wording is checked separately for OPM or optical pumping.',
'The age threshold describes eligibility alone. An unstated minimum contributes no point. A trial may study several imaging methods and a matching outcome may compare methods. Lead organisations are not necessarily scanning sites. Registry status cannot establish current capacity or commercial interest.',
'More signals first. Ties favour explicit optical sensor wording, then recruiting, planned or invitation studies, then trial ID.',
[f'{rows[0][1]} · Compare how the team checks the location found by an optical scan against the pre-surgical assessment.',
 f'{rows[1][1]} · Review the age range for invitation-based mapping. The minimum is {rows[1][3].lower()}.',
 f'{rows[2][1]} · Check how the study compares its scan with intracranial recordings before selecting a reference measure.'], 
f'{both} epilepsy studies combine a minimum age under 18 with a surgical or localisation measure',
f'Of {len(rows)} MEG records with named outcomes, {both} meet both criteria. Of those, {sum(r[2]==2 and r[5]=="Yes" for r in rows)} explicitly mention an optically pumped magnetometer (OPM). Start with the optical studies when comparing how hospitals might assess a wearable scanner for children.')
