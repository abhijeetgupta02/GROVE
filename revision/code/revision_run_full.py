"""Run a measured full job, with a ten-hour approval check before model calls."""
import os, subprocess, sys, time
from revision_models import *
from revision_pilots import ntimes
from revision_model_scores import freeze,evaluate,contrast_report
from revision_additional_scores import PPE,ppe_freeze,ppe_score,c0,c3,c4,c5

def call(job,model,part):
    cfgpath=path_for(job,model,part).with_suffix('.config.json')
    if cfgpath.exists():
        cfg=json.loads(cfgpath.read_bytes());finished=read_records(path_for(job,model,part),cfg['config_hash'])
        if set(finished)==set(cfg['config']['ids']):return
    for delay in (0,)+(30,)*20:  # 24 Nov: Gemma MLX runner exits with EOF every ~10 min; retry up to 20 times
        if delay:time.sleep(delay)
        p=subprocess.run([sys.executable,'-B',str(ROOT/'code/revision_models.py'),job,model,part])
        if not p.returncode:return
        path=path_for(job,model,part)
        if not path.exists():break
        last=gc.read_jsonl(str(path))[-1]
        message=last.get('error','').lower()
        if last.get('terminal') or not any(k in message for k in ('timeout','timed out','connection','http 500','http 502','http 503','http 504')):break
    if p.returncode:raise RuntimeError(f'{job} {model} {part} stopped; inspect its retryable line')
def run(job,model,approved=False):
    pilot=json.loads((ROOT/'results'/f'pilot_{job}_{safe(model)}.json').read_bytes())
    estimate=pilot['mean_seconds']*ntimes(job,model)/3600
    if estimate>10 and not approved:raise SystemExit(f'Author approval required for {estimate:.3f} hours')
    if not pilot['valid']:raise SystemExit('No valid pilot images')
    if job in ('C1','C1full','C2','C6'):
        call(job,model,'calibration')
        if job=='C1':call(job,model,'development')
        if job=='C6':ppe_freeze()
        else:freeze(job,model)
        call(job,model,'final')
        if job=='C6':ppe_score()
        else:evaluate(job,model);contrast_report(job)
    elif job in ('C0','C4','C3','C5rev','C5shuffle'):
        part=('calibration' if model==MODELS[2] else 'final') if job=='C0' else ('development' if job.startswith('C5') else 'final')
        call(job,model,part)
        if job=='C3':c3()
        if job=='C0' and model==MODELS[2]:c0()
        if job=='C4' and model==MODELS[1]:c4()
        if job=='C5shuffle':c5()
    print('Finished',job,model,flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--author-approved-over-ten-hours' in sys.argv[3:])

