import csv
from collections import Counter
from revision_metrics import *
cal,fin=cohort('calibration'),cohort('final')
a1={};a3={};poolrows=[]
for part,d in [('calibration',cal),('final',fin)]:
    Y=d['Y'];neg=~Y.any(1);P=d['pred']['single_pass']
    a1[part]=dict(alarms=int(P[neg].sum()),negatives=int(neg.sum()),images_with_alarm=int(P[neg].any(1).sum()),rate=intervals(P,Y,d['groups'])['False alarms'])
    meta=read('results/e07_lists.json')[part];spl=gd.splits(); main=meta['reference_pool']
    inmain=np.isin(d['ids'],spl[main]);top=np.isin(d['ids'],spl['tuning_rest'])
    assert np.all(inmain ^ top)
    assert (int(Y[top].any(1).sum()),int((~Y[top].any(1)).sum()))==tuple(meta['top_up_from_tuning_rest'][k] for k in ('with','without'))
    for i,flag,lab in zip(d['ids'],inmain,Y.any(1)):poolrows.append([part,i,main if flag else 'tuning_rest',int(lab)])
    a3[part]=dict(main_pool=main,with_violation=int(Y[inmain].any(1).sum()),without_violation=int((~Y[inmain].any(1)).sum()),top_up=meta['top_up_from_tuning_rest'],systems={})
    for k,p in d['pred'].items():
        a3[part]['systems'][k]=intervals(p[inmain],Y[inmain],d['groups'][inmain])
    a3[part]['paired_GROVE_minus_single_pass']=intervals(d['pred']['GROVE'][inmain],Y[inmain],d['groups'][inmain],d['pred']['single_pass'][inmain])
save('A1',dict(label=TAG,sets=a1))
report('A1',f'# Table 4 false alarms\n\n{TAG}. An alarm counts one flagged category on an image free of both scored violations. An image can contribute two alarms.\n\n'+lines_table(['Set','Alarms','Violation-free images','Images with any alarm','Per 100 [95% interval]'],[[k,v['alarms'],v['negatives'],v['images_with_alarm'],fmt(v['rate'])] for k,v in a1.items()])+'\n\nThe two rates coincide. The numerator and denominator both double on the final set. '+grouped_note())
with (ROOT/'results/A3_pool_membership.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['set','image_id','pool','has_scored_violation']);w.writerows(poolrows)
save('A3',dict(label=TAG,sets=a3))
report('A3',f'# Same-pool sensitivity\n\n{TAG}. Membership comes from the archived split identifiers and agrees with the sampling log. Thresholds were held at their submitted values. The calibration row reuses threshold-fitting data. The positive fraction changes when the top-up is excluded, which also affects F1.\n\n'+lines_table(['Set','Main pool','Positive / negative','System','Micro-F1 [95% interval]','False alarms per 100 [95% interval]'],[[k,v['main_pool'],f"{v['with_violation']} / {v['without_violation']}",s,fmt(m['F1']),fmt(m['False alarms'])] for k,v in a3.items() for s,m in v['systems'].items()])+'\n\n'+grouped_note())
dev=gd.g203();rows=[];counts=Counter()
for name,num,ai,h in zip(dev['names'],dev['nums'],dev['ai'],dev['labeled']):
    source='Gemini' if ai else ('Google Images' if h else 'Kaggle')
    counts[(source,bool(h))]+=1;rows.append([name,num,source,int(h)])
with (ROOT/'results/dev_sources.csv').open('w') as f:
    w=csv.writer(f);w.writerow(['image_name','file_number','source','has_hazard']);w.writerows(sorted(rows,key=lambda r:r[1]))
assert [counts[(s,True)] for s in ('Kaggle','Google Images','Gemini')]==[0,78,27] and [counts[(s,False)] for s in ('Kaggle','Google Images','Gemini')]==[96,0,2]
a=read('results/e15_screening.json');b=read('results/e24_30.json')
devrows=[[label,a[key]['micro_f1'],b['e26 '+label]['micro_f1']] for label,key in [('GROVE','GROVE questions and formula (h) d3:27b'),('Main-question model','Main questions only (m) d3:27b'),('single-pass','single-pass qwen3.5:27b')]]
save('A4',dict(provenance='Author supplied derivation using AI_TAGGED then any annotation box',counts=rows and {s:[counts[s,True],counts[s,False]] for s in ('Kaggle','Google Images','Gemini')},archived_development_micro_f1=devrows))
report('A4','# Development image source\n\nSource was derived using the author-supplied rule. Gemini uses AI_TAGGED. Among other images, any annotation box gives Google Images, and zero boxes gives Kaggle. The hazard flag includes all seven annotation categories.\n\n'+lines_table(['Source','Any hazard','No hazard'],[[s,counts[s,True],counts[s,False]] for s in ('Kaggle','Google Images','Gemini')])+'\n\nSource and hazard presence are fully confounded outside the generated images. Source-specific performance cannot identify an independent source effect. The calibration and final photographs both come from ConstructionSite10k, so this particular source–label confound does not apply to the headline results. Development-based model selection may still affect transfer.\n\n'+lines_table(['System','All 203, micro-F1','Excluding Gemini, 174, micro-F1'],[[s,f'{v:.3f}',f'{u:.3f}'] for s,v,u in devrows])+'\n\nThese are the archived development estimates from experiments 15 and 26. The development single-pass comparator was qwen3.5:27b. Threshold fitting used grouped cross-validation on each respective development set. The saved experiment 26 table contains point estimates only. Per the source-mapping instruction, no new analysis was run for this comparison.')
spd=read('results/e56_speed.json');perf={};r=[]
for system,exp,mod in [('GROVE','e50','d3:27b'),('main_question','e51','d3:27b'),('single_pass','e52','gemma4:31b')]:
    j=next(x for x in spd['batch'] if x['experiment']==exp and mod.replace(':','_') in x['file'])
    # Resample per-image timings and classification outcomes on matching groups.
    recs=st.gcl.load_results(exp,mod,{'e50':'h','e51':'m','e52':'sp'}[exp])
    vals=np.array([recs[i]['seconds'] if recs[i]['status']=='valid' else np.nan for i in fin['ids']])
    w=weights(fin['groups']); tim=band(j['mean_seconds'],(w@np.nan_to_num(vals))/(w@np.isfinite(vals)))
    metrics=intervals(fin['pred'][system],fin['Y'],fin['groups'])
    peak=spd['gpu_peaks_mib'][exp+'|'+mod];perf[system]=dict(seconds=tim,peak_MiB=peak,metrics=metrics)
    r.append([system,fmt(tim),peak,fmt(metrics['F1']),fmt(metrics['False alarms'])])
save('B6',dict(label=TAG,workstation=perf,whole_pipeline=spd['single_image'],grounding_peak_MiB=spd['grounding_peak_mib']))
report('B6',f'# Workstation cost and performance\n\n{TAG} analysis of archived RTX A6000 runs. Timings are final-set batch response times. The observed memory maximum is a descriptive measurement.\n\n'+lines_table(['System','Seconds per valid image [95% interval]','Peak memory (MiB)','Micro-F1 [95% interval]','False alarms per 100 [95% interval]'],r)+f"\n\nThe full warmed GROVE pipeline averaged {spd['single_image']['seconds_per_image_models_loaded_mean']:.3f} seconds across 20 calibration images. This includes grounding. The batch GROVE row above measures the decision step. "+grouped_note())
print('Completed A1, A3 same-pool, A4, B6',flush=True)

