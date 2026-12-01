from revision_data import *

d=cohort('final')
assert len(d['ids'])==1000 and d['Y'].any(1).sum()==500
pi={k:gs.fixed(p,d['Y']) for k,p in d['pred'].items()}
summary={k:gs.summary(v,d['Y'],CATS) for k,v in pi.items()}
difference=gs.boot_diff(pi['GROVE'],pi['single_pass'],d['groups'],draws=4000,seed=20260422)
actual=[v['micro_f1'] for v in summary.values()]+[v['false_alarms_per_100_negative'] for v in summary.values()]+list(difference)
expected=[0.702,0.715,0.642,22.8,25.,71.6,0.060,0.030,0.091]
passed=[round(x,3) for x in actual]==expected
save('acceptance',dict(passed=passed,origin='Reproduction of submitted workstation results from frozen outputs, on Mac',summaries=summary,difference=difference,expected=expected,actual=actual,groups=len(set(d['groups']))))
print('Acceptance',passed,actual,flush=True)
if not passed: raise SystemExit(2)

