"""Reviewer point 1: thresholds fit on one source and tested on Pictor-v3, a different collection and camera type. Post hoc."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_metrics import *  # noqa: F401,F403
import revision_models as rm

R2 = 'post hoc (second revision round, Mac)'
RES = ROOT / 'results'
SIZES = (25, 50, 100, 200, 400)
REPS = 200

def journal(job, model):
    p = rm.path_for(job, model, 'pictor'); cfg = json.loads(p.with_suffix('.config.json').read_bytes())
    rows = rm.read_records(p, cfg['config_hash']); ids = cfg['config']['ids']
    assert set(rows) == set(ids), (job, model, len(rows), len(ids))
    return ids, rows

def metrics(p, y):
    tp, fp, fn = int((p & y).sum()), int((p & ~y).sum()), int((~p & y).sum()); neg = int((~y).sum())
    return dict(F1=2 * tp / max(2 * tp + fp + fn, 1), precision=tp / max(tp + fp, 1), recall=tp / max(tp + fn, 1),
                false_alarms_per_100=100 * fp / max(neg, 1), TP=tp, FP=fp, FN=fn)

def boot(p, y, draws=4000):
    rng = np.random.RandomState(gc.SEED); n = len(y); F, A = [], []
    for _ in range(draws):
        i = rng.randint(0, n, n); m = metrics(p[i], y[i]); F.append(m['F1']); A.append(m['false_alarms_per_100'])
    m = metrics(p, y)
    return dict(**m, F1_95=list(np.percentile(F, [2.5, 97.5])), false_alarms_95=list(np.percentile(A, [2.5, 97.5])))

def fit1(s, y): return float(gs.fit(s[:, None], y[:, None])[0])

def main():
    lab = json.loads((RES / 'R2_pictor_labels.json').read_bytes()); L = {r['id']: r for r in lab['images']}
    ids, rows = journal('R2P', 'd3:27b')
    valid = [i for i in ids if rows[i]['status'] == 'valid']
    q = {k: np.array([float(rows[i]['output']['probs'][k]) for i in valid]) for k in ('PPE_Violation', 'f_worker', 'f_ppe_nohat', 'f_ppe_novest', 'f_ppe_noeye_glove')}
    scores = {'GROVE (Eq. 2)': gc.f_ppe(q), 'd3:27b main question': q['PPE_Violation'], 'd3:27b hard-hat fact question': q['f_ppe_nohat']}
    try:
        gids, grows = journal('C1', 'gemma4:31b')
        gm = {i: grows[i]['output']['probs'].get('PPE_Violation') for i in gids if grows[i]['status'] == 'valid'}
        if all(i in gm and gm[i] is not None for i in valid): scores['gemma4:31b probability'] = np.array([float(gm[i]) for i in valid])
    except (AssertionError, FileNotFoundError) as e: print('gemma pictor not available', e)
    rng = np.random.RandomState(gc.SEED); perm = rng.permutation(len(valid)); test = np.sort(perm[:len(valid) - 400]); pool = np.sort(perm[len(valid) - 400:])
    # thresholds from other sources
    c = cohort('calibration'); g = gd.g203(); dv = st.load_q('e12', 'd3:27b', 'h', g['names'])[0]; dm = st.load_q('e11', 'd3:27b', 'm', g['names'])[0]
    ydev = g['Y'](CATS)[:, 1]; ycal = c['Y'][:, 1]
    other = {'GROVE (Eq. 2)': dict(cs10k=st.final_th('GROVE')[1], development=fit1(gc.f_ppe(dv), ydev)),
             'd3:27b main question': dict(cs10k=st.final_th('main_question')[1], development=fit1(dm['PPE_Violation'], ydev)),
             'd3:27b hard-hat fact question': dict(cs10k=fit1(c['q']['f_ppe_nohat'], ycal), development=fit1(dv['f_ppe_nohat'], ydev))}
    if 'gemma4:31b probability' in scores:
        fr = json.loads((RES / 'freeze_C1_gemma4_31b.json').read_bytes())
        other['gemma4:31b probability'] = dict(cs10k=fr['calibration_thresholds'][1], development=fr['development_thresholds'][gc.CATS3.index('PPE_Violation')])
    out = {}
    for label_name, key in (('missing hard hat', 'label_no_hat'), ('missing hard hat or vest', 'label_ppe')):
      y = np.array([L[i][key] for i in valid], bool); out[label_name] = {}
      for name, s in scores.items():
        st_ = s[test]; yt = y[test]; r = {}
        r['fixed 0.5'] = dict(threshold=.5, **boot(st_ >= .5, yt))
        r['ConstructionSite10k calibration threshold'] = dict(threshold=other[name]['cs10k'], **boot(st_ >= other[name]['cs10k'], yt))
        r['development threshold'] = dict(threshold=other[name]['development'], **boot(st_ >= other[name]['development'], yt))
        th = fit1(s[pool], y[pool]); r['Pictor threshold, 400 labeled images'] = dict(threshold=th, **boot(st_ >= th, yt))
        curve = {}
        for n in SIZES:
            F, A, T = [], [], []
            for _ in range(REPS if n < len(pool) else 1):
                pick = pool if n >= len(pool) else rng.choice(pool, n, replace=False)
                if y[pick].all() or not y[pick].any(): continue
                t = fit1(s[pick], y[pick]); m = metrics(st_ >= t, yt); F.append(m['F1']); A.append(m['false_alarms_per_100']); T.append(t)
            curve[n] = dict(draws=len(F), F1_mean=float(np.mean(F)), F1_2_5_97_5=list(np.percentile(F, [2.5, 97.5])),
                            false_alarms_mean=float(np.mean(A)), false_alarms_2_5_97_5=list(np.percentile(A, [2.5, 97.5])), threshold_median=float(np.median(T)))
        r['learning curve'] = curve
        out[label_name][name] = r
      out[label_name]['_counts'] = dict(positives=int(y.sum()), test_positives=int(y[test].sum()), test_hazard_free=int((~y[test]).sum()))
    res = dict(label=R2, source=lab['source'], images=len(valid), invalid=len(ids) - len(valid), test_images=len(test), pool_images=len(pool), reps=REPS, labels=out,
               class_mapping=lab['class_mapping'], class_mapping_agreement=lab['class_mapping_agreement'],
               note='Protective equipment only (Pictor has no fall labels). Pictor counts a missing hard hat or vest at any time of day.')
    save('R2_pictor', res)
    t = []; lc = []
    for lname, sysd in out.items():
        for name, r in sysd.items():
            if name.startswith('_'): continue
            for k, v in r.items():
                if k == 'learning curve':
                    for n, w in v.items(): lc.append([lname, name, n, w['draws'], f"{w['F1_mean']:.3f} [{w['F1_2_5_97_5'][0]:.3f}, {w['F1_2_5_97_5'][1]:.3f}]", f"{w['false_alarms_mean']:.1f}"])
                    continue
                t.append([lname, name, k, f"{v['threshold']:.3f}", f"{v['F1']:.3f} [{v['F1_95'][0]:.3f}, {v['F1_95'][1]:.3f}]", f"{v['precision']:.3f}", f"{v['recall']:.3f}", f"{v['false_alarms_per_100']:.1f} [{v['false_alarms_95'][0]:.1f}, {v['false_alarms_95'][1]:.1f}]"])
    report('R2_pictor', f"# Threshold transfer to Pictor-v3 (reviewer point 1)\n\n{R2}. {res['images']} crowd-sourced construction photos. Fixed test set of {res['test_images']} images; the other {res['pool_images']} images form the pool for fitting thresholds. Counts: " + json.dumps({k: v['_counts'] for k, v in out.items()}) + "\n\n"
           + lines_table(['Label', 'Scores', 'Threshold from', 'Threshold', 'F1 [95%]', 'Precision', 'Recall', 'False alarms per 100 [95%]'], t)
           + '\n\nLearning curve: thresholds fit on n randomly drawn Pictor images, 200 draws each.\n\n' + lines_table(['Label', 'Scores', 'n', 'Draws', 'Mean F1 [2.5%, 97.5%]', 'Mean false alarms per 100'], lc))

if __name__ == '__main__': main()
