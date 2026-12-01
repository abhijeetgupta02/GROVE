"""Recalculate the revision controls from local predictions, without model calls.

Run with 'controls' for C2/C3/C6, or 'full' after the C1full result is saved.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.special import expit, logit

from revision_c1_logodds import settings
from revision_metrics import CATS, ROOT, TAG, band, cohort, gc, gd, gs, intervals
from revision_data import json_default, read
from revision_operating_points import standardized

RESULTS = ROOT / 'results'
SEED = 20260422
assert gc.SEED == SEED


def load(name):
    return json.loads((RESULTS / (name + '.json')).read_text())


def record(name, value):
    path = RESULTS / (name + '.json')
    serialized = json.dumps(value, default=json_default, indent=2, allow_nan=False)
    if path.exists():
        assert json.loads(path.read_text()) == json.loads(serialized), path
    else:
        with path.open('x') as stream:
            stream.write(serialized + '\n')


def journal(stem, split):
    base = ROOT / 'runs' / (stem + '_' + split)
    config = json.loads(Path(str(base) + '.config.json').read_text())
    ids = gd.list_ids(split)
    assert config['config']['ids'] == ids and len(ids) == len(set(ids))
    rows = {}
    with Path(str(base) + '.jsonl').open() as stream:
        for line in stream:
            row = json.loads(line)
            if row['terminal'] and row['config_hash'] == config['config_hash']:
                assert row['key'] not in rows
                rows[row['key']] = row
    assert set(rows) == set(ids)
    return [rows[n] for n in ids]


def valid_outputs(stem, split):
    rows = journal(stem, split)
    assert all(r['status'] == 'valid' for r in rows)
    return [r['output'] for r in rows]


def paired_fewshot(final):
    rows = valid_outputs('C3_gemma4_31b', 'final')
    p = np.array([[row['parsed'][c]['present'] for c in CATS] for row in rows], bool)
    y, groups, grove = final['Y'], final['groups'], final['pred']['GROVE']
    delta = intervals(grove, y, groups, p)
    a, b = gs.fixed(grove, y), gs.fixed(p, y)
    np.testing.assert_allclose(delta['F1'], gs.boot_diff(a, b, groups))
    np.testing.assert_allclose(delta['False alarms'], gs.boot_fa_diff(a, b, y, groups))
    observed = load('C3')['metrics']
    assert np.isclose(gs.f1(b.sum((0, 1))), observed['F1'][0])
    neg = ~y.any(1)
    return dict(images=len(y), groups=len(set(groups)), hazard_free=int(neg.sum()),
                GROVE_alarms=int(grove[neg].sum()), C3_alarms=int(p[neg].sum()),
                GROVE_minus_C3=delta)


def box_counts(ids, predictions, truth, cut):
    counts = np.zeros((len(ids), 3), int)
    for i, n in enumerate(ids):
        for c in CATS:
            pred, ref = predictions.get((n, c), []), truth.get((n, c), [])
            matches = gs.match_iou(gs.iou_matrix(pred, ref), cut)
            counts[i] += (len(matches), len(pred), len(ref))
    return counts


def box_scores(counts, groups):
    totals, _, n = gs._gsum(counts, groups)
    bootstrap = gs._wmat(n, 4000, SEED) @ totals
    values = np.vstack([totals.sum(0), bootstrap])
    return 2 * values[:, 0] / np.maximum(values[:, 1] + values[:, 2], 1)


def geometry(final):
    ids, y, groups = final['ids'], final['Y'], final['groups']
    truth = {(n, c): b for n in ids for c, b in gd.cs_boxes(n).items() if b}
    grove = {(v['image'], v['category']): v['boxes'][:1]
             for v in read('results/e53_grounding_predictions.json')['items']}
    methods = {'GROVE': grove}
    audit = dict(images=len(ids), non_square=0, phrase_boxes=0, outside_original=0,
                 short_axis_boundary_boxes=0, interior_short_axis_coordinates=0,
                 square_side_roundtrips=0, short_side_roundtrips=0)
    frozen = {}
    for model in ('google_owlv2-base-patch16-ensemble', 'IDEA-Research_grounding-dino-tiny'):
        stem = 'C2_' + model
        rows = valid_outputs(stem, 'final')
        source = load(stem)
        frozen[model] = source
        thresholds = source['thresholds']['calibration_thresholds']
        selected = {}
        for n, row in zip(ids, rows):
            if model.startswith('google'):
                width, height = (gd.meta()[n][key] for key in ('W', 'H'))
                with Image.open(ROOT/'private/input/tools/cs10k_q95'/(n+'.q95.jpg')) as img:
                    assert img.size == (width, height)
                audit['non_square'] += int(width != height)
                for entry in row['phrases'].values():
                    x1, y1, x2, y2 = entry['box']
                    inside = 0 <= x1 <= x2 <= width and 0 <= y1 <= y2 <= height
                    audit['outside_original'] += int(not inside)
                    audit['phrase_boxes'] += 1
                    audit['short_axis_boundary_boxes'] += int(
                        (height < width and y2 == height) or (width < height and x2 == width))
                    # A stored float32 pixel value produced by multiplying by the
                    # square side should survive dividing and multiplying by it.
                    side, short = map(np.float32, (max(width, height), min(width, height)))
                    for v, dimension in zip(entry['box'], (width, height, width, height)):
                        if dimension == short < side and 0 < v < short:
                            value = np.float32(v)
                            audit['interior_short_axis_coordinates'] += 1
                            audit['square_side_roundtrips'] += int(value / side * side == value)
                            audit['short_side_roundtrips'] += int(value / short * short == value)
            for c, t in zip(CATS, thresholds):
                best = max((row['phrases'][phrase] for phrase in gc.FIXED_PHRASES[c].values()),
                           key=lambda entry: entry['score'])
                if best['score'] >= t:
                    selected[n, c] = [best['box']]
        p = np.array([[(n, c) in selected for c in CATS] for n in ids])
        np.testing.assert_allclose(gs.f1(gs.fixed(p, y).sum((0, 1))), source['metrics']['F1'][0])
        methods[model] = selected
    assert audit['outside_original'] == 0
    summaries = {}
    for cut in (0.5, 0.3):
        v = {m: box_scores(box_counts(ids, p, truth, cut), groups) for m, p in methods.items()}
        summaries[str(cut)] = {}
        for m, scores in v.items():
            result = band(scores[0], scores[1:])
            delta = v['GROVE'] - scores
            summaries[str(cut)][m] = dict(F1=result, GROVE_minus=band(delta[0], delta[1:]))
            if m in frozen:
                np.testing.assert_allclose(result, frozen[m]['grounding']['F1_intervals'][str(cut)])
    return dict(audit=audit, boxes=summaries,
                conversion='OWLv2 right/bottom square padding. Archived decoder uses max(W,H) '
                'on both axes, then clips to original W,H. Saved JPEG sizes match reference sizes.')


def equipment_sensitivity():
    stem = 'C6_constructelligence_construction-site-safety-hazards'
    cal = np.array([o['score'] for o in valid_outputs(stem, 'calibration')])
    ycal = gd.Ycs(gd.list_ids('calibration'))[:, 1]
    assert np.isfinite(cal).all() and ((cal >= 0) & (cal <= 1)).all()
    primary = load('freeze_' + stem)['threshold']
    assert gs.fit(cal[:, None], ycal[:, None])[0] == primary
    eps = np.finfo(float).eps
    bounds = np.percentile(logit(np.clip(cal, eps, 1-eps)), [1, 99])
    grid = np.unique(np.r_[np.linspace(*bounds, 200), logit(gs.GRID)])
    logs = logit(cal)
    f1s = np.array([gs.f1(gs.c3(logs >= t, ycal)) for t in grid])
    threshold = grid[np.flatnonzero(f1s >= f1s.max() - 1e-12)[0]]
    choice = dict(label=TAG, calibration_images=len(cal), calibration_score_digest=sha256(cal.tobytes()).hexdigest(),
                  lower_upper_calibration_logits=bounds, grid_logits=grid, logit_threshold=threshold,
                  threshold=expit(threshold), calibration_F1=f1s.max(), primary=primary)
    record('C6_logodds_calibration', choice)
    final = cohort('final')
    s = np.array([o['score'] for o in valid_outputs(stem, 'final')])
    y, group = final['Y'][:, 1], final['groups']
    ref = final['pred']['GROVE'][:, 1]
    p = logit(s) >= threshold
    pi, rpi = gs.fixed(p[:, None], y[:, None]), gs.fixed(ref[:, None], y[:, None])
    old = gs.fixed((s >= primary)[:, None], y[:, None])
    np.testing.assert_allclose(gs.boot_ci(old, group), load('C6')['F1'])
    grouped, _, n = gs._gsum(pi[:, 0], group)
    draws = gs._wmat(n, 4000, SEED) @ grouped
    tp, fp, fn = pi[:, 0].sum(0)
    return dict(calibration_file='C6_logodds_calibration.json', threshold=expit(threshold),
                counts=dict(TP=tp, FP=fp, FN=fn), F1=gs.boot_ci(pi, group),
                precision=band(tp/(tp+fp), draws[:,0]/(draws[:,0]+draws[:,1])),
                recall=band(tp/(tp+fn), draws[:,0]/(draws[:,0]+draws[:,2])),
                detector_minus_GROVE=gs.boot_diff(pi, rpi, group),
                sensitivity_minus_primary=gs.boot_diff(pi, old, group))


def full_scores(split):
    rows = journal('C1full_gemma4_31b', split)
    out = []
    for row in rows:
        q = {k: float(v) if v is not None else np.nan
             for k, v in row['output'].get('probs', {}).items()}
        out.append([gc.f_fall(q), gc.f_ppe(q)] if q else [np.nan, np.nan])
    return np.array(out)


def full_sensitivity():
    primary = load('C1full_gemma4_31b')
    cal = full_scores('calibration')
    ycal = gd.Ycs(gd.list_ids('calibration'))
    choice = settings(cal, ycal)
    th = primary['thresholds']['calibration_thresholds']
    np.testing.assert_allclose(gs.fit(cal, ycal), th)
    record('C1full_logodds_calibration', dict(label=TAG, model=primary['model'],
           calibration_score_digest=sha256(cal.tobytes()).hexdigest(), **choice))
    final = cohort('final')
    s = full_scores('final')
    y, group, pred = final['Y'], final['groups'], final['pred']
    baseline = gs.ge(s, th)
    np.testing.assert_allclose(intervals(baseline, y, group)['F1'], primary['metrics']['F1'])
    with np.load(RESULTS / 'C1_gemma4_31b_scores.npz') as stored:
        main_logits = logit(stored['final'])
    main_grids = load('C1_logodds_gemma4_31b')['methods']
    out = {}
    for name in ('balanced', 'weighted'):
        p = logit(s) >= choice[name]
        main = main_logits >= main_grids[name]['logit_thresholds']
        out[name] = dict(thresholds=expit(choice[name]), metrics=intervals(p, y, group),
                         GROVE_minus=intervals(pred['GROVE'], y, group, p),
                         main_question_minus=intervals(pred['main_question'], y, group, p),
                         minus_Gemma_main_same_grid=intervals(p, y, group, main),
                         minus_single_pass=intervals(p, y, group, pred['single_pass']),
                         minus_primary=intervals(p, y, group, baseline), at_118=standardized(p, y, group))
    record('C1full_logodds', dict(label=TAG, model=primary['model'], seed=SEED, draws=4000,
           calibration_file='C1full_logodds_calibration.json', category_order=CATS, methods=out))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('analysis', choices=['controls', 'full'])
    if parser.parse_args().analysis == 'full':
        full_sensitivity()
    else:
        c6 = equipment_sensitivity()
        f = cohort('final')
        record('C2_geometry_C3_paired_C6_sensitivity', dict(label=TAG, seed=SEED, draws=4000,
               C3=paired_fewshot(f), C2=geometry(f), C6=c6))
