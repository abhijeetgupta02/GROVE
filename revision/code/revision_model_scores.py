from revision_models import *
import posthoc_partb as pb
def records(job,model,part):
    p=path_for(job,model,part);cfg=json.loads(p.with_suffix('.config.json').read_bytes());h=cfg['config_hash'];r=read_records(p,h);ids=cfg['config']['ids']
    if set(r)!=set(ids):raise ValueError(f'Incomplete {p.name}: {len(r)} / {len(ids)}')
    return ids,[r[i] for i in ids]
def scores(job,model,part):
    ids,R=records(job,model,part)
    cats=gc.CATS3 if part=='development' else CATS
    S=np.full((len(ids),len(cats)),np.nan);bx={}
    for i,r in enumerate(R):
        if r['status']=='call_failure':continue
        o=r['output']
        if job=='C2' and r['status']=='valid':
            for j,c in enumerate(cats):
                best=max((o['phrases'][v] for v in gc.FIXED_PHRASES[c].values()),key=lambda a:a['score'])
                S[i,j]=best['score'];bx[(ids[i],c)]=[best['box']]
        elif job=='C1full':
            q={k:float(v) if v is not None else np.nan for k,v in o['probs'].items()}
            S[i]=[gc.f_fall(q),gc.f_ppe(q)]
        elif job=='C1':
            S[i]=[o.get('probs',{}).get(c) for c in cats]
    return S,bx,dict(collections.Counter(r['status'] for r in R))
def freeze(job,model):
    S,_,_=scores(job,model,'calibration');y=gd.Ycs(gd.list_ids('calibration'));th=gs.fit(S,y)
    f=dict(job=job,model=model,calibration_thresholds=th,calibration_hash=json.loads(path_for(job,model,'calibration').with_suffix('.config.json').read_bytes())['config_hash'])
    if job=='C1':
        from revision_thresholds import grid_counts,select_counts
        positive=y.any(1)
        w=np.where(positive,.118/positive.mean(),.882/(1-positive.mean()))
        f['prevalence_118_thresholds']=gs.GRID[select_counts(grid_counts(S,y,w[None,:]))[0]]
        f['fixed_control_threshold']=0.5
        sd,_,_=scores(job,model,'development');f['development_thresholds']=gs.fit(sd,gd.g203()['Y'](gc.CATS3));f['development_categories']=gc.CATS3
    name='freeze_'+job+'_'+safe(model);p=ROOT/'results'/(name+'.json')
    if p.exists():
        if json.loads(p.read_bytes())!=json.loads(json.dumps(f,default=json_default)):raise RuntimeError('Freeze conflict')
    else:save(name,f)
def boxes_metrics(ids,pred,true,groups):
    ev,_=gs.box_eval(pred,true);m={}
    W=weights(groups)
    for cut in (.3,.5):
        ct=np.array([[sum(len(gs.match_iou(gs.iou_matrix(pred.get((name,c),[]),true.get((name,c),[])),cut)) for c in CATS),sum(len(pred.get((name,c),[])) for c in CATS),sum(len(true.get((name,c),[])) for c in CATS)] for name in ids])
        b=W@ct;den=b[:,1]+b[:,2];f=2*b[:,0]/np.maximum(den,1);m[str(cut)]=band(ev[f'iou_{cut:.1f}']['f1'],f)
    return dict(summary=ev,F1_intervals=m)
def evaluate(job,model):
    fr=json.loads((ROOT/'results'/f'freeze_{job}_{safe(model)}.json').read_bytes())
    c=cohort('calibration');d=cohort('final');y=d['Y'];grp=d['groups'];s,bx,statuses=scores(job,model,'final');sc,_,_=scores(job,model,'calibration');p=gs.ge(s,fr['calibration_thresholds'])
    res=dict(label=TAG,model=model,thresholds=fr,metrics=intervals(p,y,grp),statuses=statuses,comparisons={},completion=1-(sum(n for k,n in statuses.items() if k!='valid')/len(y)))
    ref=dict(GROVE=d['pred']['GROVE'],main_question=d['pred']['main_question'])
    for k,b in ref.items():res['comparisons'][k+' minus new']=intervals(b,y,grp,p)
    if job.startswith('C1'):
        other=d['pred']['single_pass']
        if model.startswith('qwen'):
            term,_=pb.ph_load('p06_final',model,'sp');other=np.array([[bool(term[n]['output']['parsed'][k]['present']) if term[n]['status']=='valid' else False for k in CATS] for n in d['ids']])
        res['comparisons']['new minus same-model single-pass']=intervals(p,y,grp,other)
        if job=='C1':
            res['top20_support']={}
            for part in ('calibration','development','final'):
                _,raw=records(job,model,part);counts={}
                for row in raw:
                    for cat,entries in row['output'].get('token_alternatives',{}).items():
                        observed={token['token'].strip().casefold() for token in entries}
                        key='both' if {'yes','no'}<=observed else ('yes only' if 'yes' in observed else ('no only' if 'no' in observed else 'neither'))
                        counts.setdefault(cat,collections.Counter())[key]+=1
                res['top20_support'][part]=counts
            fixed_point=gs.ge(s,0.5)
            res['fixed_05_same_Mac_outputs']=intervals(fixed_point,y,grp)
            res['comparisons']['target-fit minus 0.5 on identical Mac token scores']=intervals(p,y,grp,fixed_point)
            res['same_tag_comparison_note']='The fixed structured answers came from the workstation; model digest and runtime may differ. The 0.5 control holds Mac outputs constant.'
            np.savez_compressed(ROOT/'results'/('C1_'+safe(model)+'_scores.npz'),name=model+' token probability',calibration=sc,final=s)
            devth=np.array(fr['development_thresholds'])[[gc.CATS3.index(k) for k in CATS]]
            res['development_transfer']={part:intervals(gs.ge(S,devth),ch['Y'],ch['groups']) for part,S,ch in [('calibration',sc,c),('final',s,d)]}
            sd,_,dev_status=scores(job,model,'development');dv=gd.g203();yd=dv['Y'](gc.CATS3);pi=gs.fixed(gs.ge(sd,fr['development_thresholds']),yd)
            res['development_in_sample']=dict(summary=gs.summary(pi,yd,gc.CATS3),micro_f1=gs.boot_ci(pi,dv['groups']),status=dev_status)
        res['status_by_split']={part:scores(job,model,part)[2] for part in (['calibration','final','development'] if job=='C1' else ['calibration','final'])}
    else:
        pred={(n,k):bx[(n,k)] for i,n in enumerate(d['ids']) for j,k in enumerate(CATS) if p[i,j] and (n,k) in bx}
        true=st.true_cs(d['ids']);res['grounding']=boxes_metrics(d['ids'],pred,true,grp)
    save(job+'_'+safe(model),res)
    return res
def contrast_report(job):
    rows=[];comp=[];allr=[];extra=[]
    for m in MODELS[:2] if job=='C1' else DETECTORS if job=='C2' else MODELS[:1]:
        p=ROOT/'results'/f'{job}_{safe(m)}.json'
        if not p.exists():continue
        r=json.loads(p.read_bytes());allr.append(r);met=r['metrics'];rows.append([m,f"{r['completion']:.3f}",*[fmt(met[k]) for k in ('F1','Fall F1','Equipment F1','False alarms')]])
        for k,v in r['comparisons'].items():comp.append([m,k,fmt(v['F1']),fmt(v['False alarms'])])
        if 'grounding' in r:extra.append([m,*[fmt(r['grounding']['F1_intervals'][str(cut)]) for cut in (.5,.3)]])
        elif 'development_transfer' in r:
            for s,mets in r['development_transfer'].items():extra.append([m,s,fmt(mets['F1']),fmt(mets['False alarms'])])
    diagnostics=[]
    for r in allr:
        for setname,cs in r.get('top20_support',{}).items():
            for cat,ct in cs.items():
                diagnostics.append([r['model'],setname,cat,*[ct.get(k,0) for k in ('both','yes only','no only','neither')]])
    save(job,dict(label=TAG,systems=allr))
    note='The Hugging Face GroundingDINO tiny checkpoint is the SwinT-OGC family. The workstation used the official GroundingDINO implementation and weights. A top box is evaluated only when the calibrated category score reaches its threshold.' if job=='C2' else 'A score is the yes mass divided by the sum of the yes and no masses available among the first token’s top 20 alternatives. Missing both leaves that category without a prediction. Images with a parsing failure stay in the denominator. The same-tag structured-answer baseline comes from the archived workstation. The fixed 0.5 row holds the Mac model outputs constant, isolating the effect of threshold fitting for the narrow questions. This within-Mac control was specified before either full calibration or final run because both downloaded general-model digests differ from the archive.'
    detail=lines_table(['Model','Box F1 at 0.5','Box F1 at 0.3'],extra) if job=='C2' else ''
    if job=='C1':
        transfer=lines_table(['Model','Development thresholds applied to','Micro-F1','False alarms per 100'],extra)
        token_table=lines_table(['Model','Set','Category','Both yes and no','Only yes','Only no','Neither'],diagnostics)
        thresholds=[]
        for r in allr:
            fr=r['thresholds']
            thresholds.append([r['model'],'Calibration',*[f'{x:.3f}' for x in fr['calibration_thresholds']], '—'])
            dv=dict(zip(fr['development_categories'],fr['development_thresholds']))
            thresholds.append([r['model'],'Development',*[f'{dv[k]:.3f}' for k in [*CATS,'Electrocution_Hazard']]])
        detail='\n\n'.join([transfer,lines_table(['Model','Threshold fit on','Fall','Protective equipment','Electrical'],thresholds),
                               'Availability of yes and no in the returned top 20 tokens. A single available answer produces a score of 0 or 1.',token_table])
    note_full='Sixteen separate yes/no calls per image were combined with the submitted GROVE formulas. Thresholds were selected on the 500 calibration images.'
    report(job,f'# {job} model comparison\n\n{TAG}. '+(note_full if job=='C1full' else note)+'\n\n'+lines_table(['Model','Completion','Micro-F1','Fall F1','Equipment F1','False alarms per 100'],rows)+'\n\n'+lines_table(['Model','Paired comparison','Micro-F1 difference','False-alarm difference'],comp)+'\n\n'+detail+'\n\n'+grouped_note())
if __name__=='__main__':
    import sys
    if sys.argv[1]=='freeze':freeze(*sys.argv[2:4])
    else:evaluate(*sys.argv[2:4]);contrast_report(sys.argv[2])

