"""Threshold sensitivity from completed, saved C1 scores. No model calls."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit, logit
from revision_metrics import ROOT, CATS, TAG, gc, gd, gs, cohort, intervals, fmt, lines_table, json_default
from revision_operating_points import standardized
from revision_thresholds import select_counts

MODELS = ('gemma4:31b', 'qwen3.5:27b')
METRICS = ('F1', 'Fall F1', 'Equipment F1', 'Recall', 'False alarms')

def key(model):
    return model.replace(':', '_')

def write_new(path, data):
    with path.open('x') as output:
        json.dump(data, output, indent=2, default=json_default, allow_nan=False)
        output.write('\n')

def read_scores(model, split, expected):
    base = ROOT / 'runs' / f'C1_{key(model)}_{split}'
    config = json.loads(Path(str(base) + '.config.json').read_bytes())
    ids = config['config']['ids']
    assert list(expected) == ids
    rows = {}
    for line in Path(str(base) + '.jsonl').read_text().splitlines():
        r = json.loads(line)
        if r['config_hash'] == config['config_hash'] and r['terminal']:
            rows[r['key']] = r
    assert set(rows) == set(ids)
    return np.array([[rows[n]['output']['probs'][cat] for cat in CATS] for n in ids], dtype=float)

def fit_grid(score, labels, grid, weights):
    # Count at each threshold. Reuse the archived shared-then-coordinate search.
    raw = np.array([np.einsum('i,ijk->jk', weights, gs.fixed(np.greater_equal(score, t), labels))
                    for t in grid])
    index = select_counts(raw.transpose(1, 0, 2)[None])[0]
    return grid[index]

def settings(cal, labels):
    # Exact 0 and 1 are retained for prediction. Map endpoints to finite values
    # solely for estimating a finite percentile range for candidate thresholds.
    eps = np.finfo(np.float64).eps
    pool = cal[np.isfinite(cal)]
    finite = np.where(pool == 0, eps, np.where(pool == 1, 1-eps, pool))
    bounds = np.percentile(logit(finite), [1, 99])
    grid = np.unique(np.r_[np.linspace(*bounds, num=200), logit(gs.GRID)])
    logs = logit(cal)
    positive = labels.any(axis=1)
    w = np.where(positive, .118/positive.mean(), .882/(1-positive.mean()))
    return dict(bounds=bounds, grid=grid, balanced=fit_grid(logs, labels, grid, np.ones(len(cal))),
                weighted=fit_grid(logs, labels, grid, w), endpoint_epsilon=eps)

def measure(model):
    stem = 'C1_logodds_' + key(model)
    path = ROOT / 'results' / (stem + '.json')
    if path.exists():
        return json.loads(path.read_bytes())
    primary_path = ROOT/'results'/f'C1_{key(model)}.json'
    if not primary_path.exists():
        raise FileNotFoundError('Waiting for completed C1 record: '+str(primary_path))
    cal_ids = gd.list_ids('calibration')
    cal = read_scores(model, 'calibration', cal_ids)
    with np.load(ROOT/'results'/f'C1_{key(model)}_scores.npz') as saved:
        np.testing.assert_equal(cal, saved['calibration'])
    choice = settings(cal, gd.Ycs(cal_ids))
    # Seal calibration choices on disk before accessing any final scores or labels.
    rec = {'model': model, 'grid_method':'Pooled calibration logits, 200 evenly spaced candidates plus logits of the primary 0.02 grid.',
           'calibration_digest':hashlib.sha256(cal.tobytes()).hexdigest(), **choice}
    saved_choices = ROOT/'results'/(stem + '_calibration.json')
    if saved_choices.exists():
        assert json.loads(saved_choices.read_bytes()) == json.loads(json.dumps(rec, default=json_default))
    else:
        write_new(saved_choices, rec)
    primary = json.loads(primary_path.read_bytes())
    check = gs.fit(cal, gd.Ycs(cal_ids))
    np.testing.assert_equal(check, primary['thresholds']['calibration_thresholds'])
    final = cohort('final')
    scores = read_scores(model, 'final', final['ids'])
    with np.load(ROOT/'results'/f'C1_{key(model)}_scores.npz') as saved:
        np.testing.assert_equal(scores, saved['final'])
    y, groups = final['Y'], final['groups']
    single = final['pred']['single_pass']
    if model.startswith('qwen'):
        import posthoc_partb as ph
        rows, _ = ph.ph_load('p06_final', model, 'sp')
        single = np.array([[rows[n]['status']=='valid' and rows[n]['output']['parsed'][c]['present']
                            for c in CATS] for n in final['ids']])
    primary_pred = gs.ge(scores, primary['thresholds']['calibration_thresholds'])
    details = {}
    for name in ('balanced','weighted'):
        thresholds = choice[name]
        pred = logit(scores) >= thresholds
        metrics = intervals(pred, y, groups)
        differences = {
            'GROVE minus this': intervals(final['pred']['GROVE'], y, groups, pred),
            'Main question minus this': intervals(final['pred']['main_question'], y, groups, pred),
            'This minus same-model single-pass': intervals(pred, y, groups, single),
            'This minus primary balanced grid': intervals(pred, y, groups, primary_pred)}
        details[name] = dict(logit_thresholds=thresholds, probability_thresholds=expit(thresholds),
                             metrics=metrics, paired=differences, at_118=standardized(pred,y,groups))
    res = dict(label=TAG, model=model, methods=details,
               primary_GROVE_minus=primary['comparisons']['GROVE minus new']['F1'],
               calibration_file=saved_choices.name, category_order=CATS, draws=4000, seed=gc.SEED)
    write_new(path,res)
    return res

def report(results):
    rows, pairs, weights, shifts = [], [], [], []
    for model, res in results.items():
        if not res:
            continue
        for scheme, d in res['methods'].items():
            ts = ' / '.join(f'{t:.8g}' for t in d['probability_thresholds'])
            rows.append([model, scheme, ts, *[fmt(d['metrics'][k]) for k in METRICS]])
            for name, delta in d['paired'].items():
                pairs.append([model, scheme, name, *[fmt(delta[k]) for k in METRICS]])
            weights.append([model,scheme,*[fmt(d['at_118'][k]) for k in ('Precision','Recall','Alerts')]])
        old = res['primary_GROVE_minus']; new = res['methods']['balanced']['paired']['GROVE minus this']['F1']
        direction = 'narrows' if abs(new[0]) < abs(old[0])-1e-12 else 'widens' if abs(new[0]) > abs(old[0])+1e-12 else 'leaves unchanged'
        favored = 'GROVE' if new[0]>0 else model if new[0]<0 else 'neither system'
        if old[0]*new[0] < 0:
            interpretation=f'The higher point estimate switches to {favored}.'
        elif abs(new[0])<1e-12:
            interpretation='The point estimates are equal.'
        else:
            interpretation=f'The higher point estimate still belongs to {favored}.'
        uncertainty='The paired interval includes zero.' if new[1]<=0<=new[2] else 'The paired interval excludes zero.'
        shifts.append(f"For {model}, the wider grid {direction} the absolute gap. GROVE minus the model changes from {fmt(old)} to {fmt(new)}. {interpretation} {uncertainty}")
    return '\n\n'.join(['# Sensitivity to the threshold grid', TAG+'. The 0.02 probability grid remains primary because all systems used it. The additional grid changes the available thresholds on the same scores. We selected all thresholds on calibration. The final labels enter only the evaluation.',
        *shifts, 'Intervals are paired where a difference is reported. We drew near-copy groups 4,000 times with seed 20260422. The comparison to the same model’s structured answer uses its workstation record. Each system is evaluated on the same images. GROVE and the main-question reference use their submitted target thresholds for both paired comparisons.',
        lines_table(['Model','Fit on calibration','Threshold probabilities, Fall / equipment','Micro-F1','Fall F1','Equipment F1','Recall','False alarms per 100 hazard-free images'],rows),
        '## Paired differences on the balanced final set', lines_table(['Model','Fit','First system minus second','Micro-F1','Fall F1','Equipment F1','Recall','False alarms per 100'],pairs),
        '## Standardized to 11.8% image prevalence',lines_table(['Model','Fit','Precision','Recall','Category alerts per 100 images'],weights),
        'The shared grid combines the logits of the primary thresholds and 200 equally spaced logits between the pooled calibration percentiles 1 and 99. Exact zero and one have infinite log-odds. For the percentile calculation alone we used double-precision machine epsilon and one minus epsilon at those endpoints. Prediction keeps exact endpoints distinct. The best common threshold starts two passes over the categories, retaining the lowest candidate on ties. The weighted fit gives violation-positive and violation-free images total weights of 0.118 and 0.882. Thresholds are printed with extra precision where rounding would hide their positions near one.',
        ' '.join('[PENDING: C1 '+m+']' for m,v in results.items() if not v)]).strip()+'\n'

def main(model):
    measure(model)
    all_results = {}
    for m in MODELS:
        p = ROOT/'results'/f'C1_logodds_{key(m)}.json'
        all_results[m] = json.loads(p.read_bytes()) if p.exists() else None
    complete = all(all_results.values())
    if complete:
        dst = ROOT/'results/C1_logodds.json'
        if not dst.exists():
            write_new(dst,dict(label=TAG,systems=all_results))
    (ROOT/'reports'/('C1_logodds.md' if complete else 'C1_logodds_gemma.md')).write_text(report(all_results))

if __name__ == '__main__':
    main(sys.argv[1])

