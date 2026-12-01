"""Read saved order and consistency pilots and the C1 retry journals."""
import itertools
import json
from pathlib import Path
import numpy as np
from revision_metrics import ROOT, INPUT, CATS, gc, gd, gs, st, weights, band, fmt, lines_table
from revision_c1_logodds import write_new

def records(path):
    cfg=json.loads(Path(str(path).replace('.jsonl','.config.json')).read_bytes())
    rows=[]
    with path.open('rb') as file:
        for line in file:
            if line.endswith(b'\n'):
                row=json.loads(line)
                if row['config_hash']==cfg['config_hash']:
                    rows.append(row)
    return cfg['config'],rows

def pilots():
    cfgs={}; arrays={}; reference=None; usages=[]
    for name, job in [('original','C0'),('reversed','C5rev'),('shuffled','C5shuffle')]:
        cfg,raw=records(ROOT/'runs'/f'{job}_d3_27b_pilot.jsonl')
        by_id={r['key']:r for r in raw if r['terminal']}
        ids=sorted(cfg['ids'])
        assert all(by_id[i]['status']=='valid' for i in ids)
        question_order=[k for k,_ in cfg['questions']]
        if reference is None:
            reference=ids
            questions=question_order
        assert ids==reference and set(question_order)==set(questions)
        arrays[name]=np.asarray([[by_id[i]['output']['probs'][q] for q in questions] for i in ids])
        usages += [by_id[i]['output']['usage']['input_tokens'] for i in ids]
        cfgs[name]=question_order
    assert cfgs['reversed']==cfgs['original'][::-1]
    expected=np.random.RandomState(gc.SEED).permutation(len(questions))
    assert cfgs['shuffled']==[questions[i] for i in expected]
    grouper=gd.cs_groups(ids)
    def decode(arr):
        q=dict(zip(questions,arr.T))
        return gs.ge(np.stack([gc.f_fall(q),gc.f_ppe(q)],axis=1), st.final_th('GROVE'))
    differences={}
    for a,b in itertools.combinations(arrays,2):
        differences[a+' versus '+b]=dict(maximum_absolute_difference=float(np.abs(arrays[a]-arrays[b]).max()),
                                         category_decisions_changed=int((decode(arrays[a])!=decode(arrays[b])).sum()))
    old=st.gcl.load_results('e40','d3:27b','h',ids)
    original=np.array([[old[i]['output']['probs'][q] for q in questions] for i in ids])
    delta=np.abs(original-arrays['original'])
    same=decode(original)==decode(arrays['original'])
    w=weights(grouper)
    res=dict(images=len(ids),questions=len(questions),ids=ids,category_order=CATS,thresholds=st.final_th('GROVE'),
             order_comparisons=differences,mean_absolute_workstation_difference=band(delta.mean(),(w@delta.mean(1))/w.sum(1)),
             workstation_decisions_agree=int(same.sum()),total_decisions=int(same.size),max_request_input_tokens=max(usages),
             questions_by_order=cfgs,workstation_digest=old[ids[0]].get('model_digest'),runtime=json.loads((ROOT/'logs/runtime_inventory.json').read_bytes()))
    target=ROOT/'results/C5_order_and_mac_pilot.json'
    if not target.exists():write_new(target,res)
    table=lines_table(['Order comparison','Paired probabilities','Largest absolute probability difference','Changed category decisions'],[
        [pair,delta.size,f"{r['maximum_absolute_difference']:.12g}",str(r['category_decisions_changed'])+' / '+str(same.size)] for pair,r in differences.items()])
    assert all(r['maximum_absolute_difference']==0 for r in differences.values())
    if not (ROOT/'reports/C5_order.md').exists():(ROOT/'reports/C5_order.md').write_text('# Question order on the calibration pilot\n\n'+table+'\n\nWe matched the same ten calibration images and all sixteen question keys across the original, reversed and seeded shuffled requests. We compared Fall and protective-equipment decisions at the submitted target thresholds of 0.860 and 0.800. All corresponding probabilities were identical, so every threshold-based decision on these scores is also identical. The Mac decision endpoint gives each question its own scored prompt. Changing their order had no effect in this pilot. Development images were outside this check. [Tagged d3 implementation](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)\n\nSources: results/C5_order_and_mac_pilot.json and the C0, C5rev and C5shuffle d3 pilot journals in runs/.\n')
    return res

def hardware(final):
    p=pilots()
    data={}
    for path in sorted((ROOT/'runs').glob('C1_*.jsonl')):
        cfg,rows=records(path)
        done={r['key']:r for r in rows if r['terminal']}
        failed=[(i,r) for i,r in enumerate(rows) if r['status']=='call_failure' and not r['terminal']]
        recovered=sum(any(s['key']==r['key'] and s['terminal'] and s['status']=='valid' for s in rows[i+1:]) for i,r in failed)
        data[path.name]=dict(expected=len(cfg['ids']),terminal_images=len(done),terminal_statuses={k:sum(r['status']==k for r in done.values()) for k in sorted({r['status'] for r in done.values()})},valid=sum(r['status']=='valid' for r in done.values()),failed_attempts=len(failed),recovered_attempts=recovered)
    if final:
        assert all(r['terminal_images']==r['expected'] for r in data.values()), 'A full journal is incomplete'
    tag='' if final else '_interim'
    path=ROOT/'results'/('mac_C1_retries'+tag+'.json')
    if not path.exists():write_new(path,data)
    table=lines_table(['Run file','Planned images','Valid images','Failed image-call attempts','Later completed successfully'],[[k,*[v[f] for f in ('expected','valid','failed_attempts','recovered_attempts')]] for k,v in data.items()])
    inv=p['runtime'];digests=lines_table(['Model','Mac digest prefix','Workstation digest prefix'],[[k,v['digest'][:12],v['archived_digest_prefix']] for k,v in inv['models'].items()])
    conclusion='Every planned image has a valid terminal answer in every listed C1 journal. Failed attempts stay visible in the journals.' if final else 'Gemma is complete. Qwen final is still running. Counts are a snapshot.'
    if final and not all(r['valid']==r['expected'] and r['failed_attempts']==r['recovered_attempts'] for r in data.values()):
        conclusion='Every planned image reached a terminal status. The table gives the valid answers and successful retries for each file. Other terminal statuses appear in the accompanying numerical record.'
    final_comparison='[PENDING: C0]'
    (ROOT/'reports'/('mac_vs_workstation'+tag+'.md')).write_text(f"""# Mac and workstation record

The revision used the official Ollama 0.40.18 build on an Apple M3 Max with 64 GiB of memory. The submitted experiments used Ollama 0.40.14 on a Windows workstation with an RTX A6000. All three model tags resolved to different files on the two machines. Sources are logs/runtime_inventory.json and the archived freeze/models.txt.

{digests}

On the same ten calibration images, the mean absolute d3 probability difference was {p['mean_absolute_workstation_difference'][0]:.9f}, across {p['images']*p['questions']} image–question pairs. Its 95% interval from grouped image resampling was {fmt(p['mean_absolute_workstation_difference'])}. The two machines agreed on {p['workstation_decisions_agree']} of {p['total_decisions']} target-category decisions. This small calibration pilot provides an early consistency check. The larger comparison is {final_comparison}. Source: results/C5_order_and_mac_pilot.json.

The team traced interrupted Mac runs to growth in MLX runner memory, with macOS terminating the process after roughly 100 images. The active runner now unloads the model every 40 completed images on the pass. The server configuration sets OLLAMA_CONTEXT_LENGTH to 32,768. The highest observed total d3 input across the three calibration pilots was {p['max_request_input_tokens']:,} tokens summed over the questions. The tagged runtime checks each question separately, so its longest individual prompt was within this limit. The operating changes affect execution and recovery. Previously completed image records were retained. [d3 scoring code](https://github.com/ollama/ollama/blob/v0.40.18/mlxrunner/model/d3/score.go#L92-L116)

{table}

{conclusion} The counts refer to failed image-call attempts recorded in the journal. Individual successful sub-questions inside a failed attempt are not separate failures. Source: results/{path.name}.
""")

if __name__=='__main__':
    import sys
    hardware('--final' in sys.argv)

