"""Run the requested experiments in order. Over-ten-hour jobs require explicit approval."""
import argparse, datetime
from revision_run_full import *
from revision_pilots import jobs,plan
from revision_report import make

def event(job,model,state,**fields):
    rec=dict(at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),job=job,model=model,state=state,**fields)
    with (ROOT/'logs/full_workflow.jsonl').open('a',buffering=1) as f:f.write(json.dumps(rec)+'\n')
    print(rec,flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--approved',action='append',default=[],help='Exact job/model authorized above ten hours')
    ap.add_argument('--only',nargs='*',help='Run only these job IDs when explicitly desired')
    ap.add_argument('--wait-for-pilots',action='store_true',help='Start only after the complete time plan is available')
    args=ap.parse_args();held=[]
    if args.wait_for_pilots:
        print('Queued. Waiting for calibration pilot results.',flush=True)
        expected=[ROOT/'results'/f'pilot_{j}_{safe(m)}.json' for j,m in jobs]
        while not all(p.exists() for p in expected):
            time.sleep(15)
        plan()
        print('Complete pilot estimates published in reports/00_plan_and_estimate.md.',flush=True)
    for j,m in jobs:
        if args.only and j not in args.only:continue
        pilotfile=ROOT/'results'/f'pilot_{j}_{safe(m)}.json'
        if not pilotfile.exists():
            held.append([j,m,'pilot incomplete']);event(j,m,'pending pilot');continue
        pilot=json.loads(pilotfile.read_bytes());hrs=pilot['mean_seconds']*ntimes(j,m)/3600
        approved=(j+'/'+m) in args.approved
        fullfile=ROOT/'results'/f'{j}_{safe(m)}.json'
        if j in ('C1','C1full','C2') and fullfile.exists():continue
        if hrs>10 and not approved:
            held.append([j,m,f'{hrs:.3f} hours; author approval required']);event(j,m,'awaiting duration approval',estimated_hours=hrs);continue
        if not pilot['valid']:
            held.append([j,m,'no valid pilot result']);event(j,m,'pilot failed');continue
        event(j,m,'running',estimated_hours=hrs)
        try:
            run(j,m,approved);event(j,m,'complete')
            if j=='C1':
                import revision_operating_points
                revision_operating_points.run()
            make()
        except Exception as err:
            event(j,m,'needs attention',message=str(err)[:700])
            # Preserve all terminals, continue independent experiments, and surface failure.
            held.append([j,m,'inspect log: '+str(err)[:350]])
    save('workflow_outstanding',held)
    make()
    return 2 if held else 0
if __name__=='__main__':sys.exit(main())

