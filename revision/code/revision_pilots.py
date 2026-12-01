"""Run ten calibration images per job, one loaded model at a time. No full jobs."""
from revision_models import *
import subprocess
jobs=[('C1',MODELS[0]),('C1',MODELS[1]),('C2',DETECTORS[0]),('C2',DETECTORS[1]),('C0',MODELS[0]),('C0',MODELS[2]),('C1full',MODELS[0]),('C3',MODELS[0]),('C4',MODELS[0]),('C4',MODELS[1]),('C5rev',MODELS[2]),('C5shuffle',MODELS[2]),('C6','constructelligence/construction-site-safety-hazards')]
def ntimes(job,m):
    if job=='C1':return (3000+609)/2
    return {'C2':1500,'C0':100,'C1full':1500,'C3':1000,'C4':500,'C5rev':203,'C5shuffle':203,'C6':1500}[job]
def plan():
    rows=[];total=0;pending=0
    for j,m in jobs:
        f=ROOT/'results'/f'pilot_{j}_{safe(m)}.json'
        if f.exists():
            v=json.loads(f.read_bytes());s=v['mean_seconds'];t=s*ntimes(j,m)/3600;total+=t
            row=[j,m,f"{v['valid']}/10",f'{s:.3f}',f'{t:.3f}',('Approval required' if t>10 else 'Estimated from pilot')]
        else:pending+=1;row=[j,m,'Pending','—','—','Awaiting ten calibration images']
        rows.append(row)
    report('00_plan_and_estimate','# Revision plan and measured time estimates\n\nThe acceptance check matched all nine requested rounded values. Image bytes matched all 1,703 archived input hashes. A1–A4, B1–B7 from saved scores, and the literature comparison run independently of the new inference jobs. B2 gains the new token-score curves once both C1 models finish.\n\n'+lines_table(['Job','Model','Pilot valid','Seconds per image','Projected hours','Status'],rows)+f'\n\nMeasured projections so far total {total:.3f} hours across the rows with timings. {pending} pilots still lack timings. Estimates exclude downloads, model loads, retry delays and analysis. For C1, each model requires 3,609 calls: two categories on 1,500 ConstructionSite10k images and three on 203 development images. Its estimate scales the time for two pilot questions by the total number of questions. The optional full-question Gemma run uses 24,000 calls.\n\nFull-job order: C1 Gemma then Qwen, detector-only C2, C0 agreement, then the additional controls and authorized C6. Only calibration or development labels can select settings. Calibration freezes precede final predictions and scoring. Any job projected over ten hours requires author approval. All new final-set results are post hoc (revision, Mac).')
def main():
    plan()
    for j,m in jobs:
        if (ROOT/'results'/f'pilot_{j}_{safe(m)}.json').exists():continue
        if m in MODELS:
            while m not in {x['name'] for x in get('/api/tags')['models']}:time.sleep(15)
        cmd=[sys.executable,'-B',str(ROOT/'code/revision_models.py'),j,m,'pilot']
        log=ROOT/'logs'/f'pilot_{j}_{safe(m)}.log'
        with log.open('a') as f:rc=subprocess.run(cmd,stdout=f,stderr=f).returncode
        print(j,m,'exit',rc,flush=True);plan()
        if rc:print('Pilot needs attention:',log,flush=True);return 1
    return 0
if __name__=='__main__':sys.exit(main())

