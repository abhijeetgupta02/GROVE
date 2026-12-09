"""Second-round analyses from saved answers only (no model calls). All results are post hoc.

  weights      reviewer point 2: sensitivity of Eqs. (1)-(3) and weights chosen on calibration
  calibration  reviewer point 3: reliability, ECE, Brier, temperature scaling, Platt scaling, isotonic regression
  transfer     reviewer point 1 (part): thresholds moved between the development images and ConstructionSite10k
  significance reviewer point 5 (part): paired bootstrap p-values with Holm adjustment
  conditions   reviewer point 6 (part): F1 by image condition
  grounding    reviewer point 6 (part): grounding ablation and identification x localization
  sample       reviewer point 6 (part): stratified error sample for author coding
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_metrics import *  # noqa: F401,F403  (np, gc, gd, gs, st, CATS, cohort, intervals, weights, draws_metrics, band, fmt, lines_table, save, report, read, ROOT)
from scipy.special import expit, logit

R2 = 'post hoc (second revision round, Mac)'
RES = ROOT / 'results'
FIG = ROOT / 'reports' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

def load(name): return json.loads((RES / (name + '.json')).read_bytes())
def exists(name): return (RES / (name + '.json')).exists()

# ---------------------------------------------------------------- shared helpers
def S_fall(q, a=.5, d=.35):
    return (a * q['Fall_Hazard'] + (1 - a) * gc.mx(q['f_fall_edge'], q['f_fall_opening'])) * (1 - d * q['ok_fall_protected'])
def S_ppe(q, b=.5, gate=True):
    w = q['f_worker'] if gate else 1.0
    return b * q['PPE_Violation'] + (1 - b) * w * gc.mx(q['f_ppe_nohat'], q['f_ppe_novest'], q['f_ppe_noeye_glove'])
def S_elec(q, g=.5, e=.40):
    return (g * q['Electrocution_Hazard'] + (1 - g) * gc.mx(q['f_elec_wire'], q['f_elec_lines'])) * (1 - e * q['ok_elec_testing'])

def diff_draws(P, R, Y, grp):
    W = np.vstack([np.ones(len(Y)), weights(grp)])
    a = draws_metrics(P, Y, W); b = draws_metrics(R, Y, W)
    return {k: a[k] - b[k] for k in a}
def pval(d):
    x = np.asarray(d[1:], float); x = x[np.isfinite(x)]
    if not len(x): return None
    return float(min(1.0, 2 * min(((x <= 0).sum() + 1) / (len(x) + 1), ((x >= 0).sum() + 1) / (len(x) + 1))))
def compare(P, R, Y, grp):
    """P minus R: interval and two-sided bootstrap p-value for every metric."""
    d = diff_draws(P, R, Y, grp)
    return {k: dict(diff=band(v[0], v[1:]), p=pval(v)) for k, v in d.items()}
def holm(ps):
    ps = np.asarray(ps, float); order = np.argsort(ps); adj = np.empty_like(ps); run = 0.0
    for r, i in enumerate(order):
        run = max(run, (len(ps) - r) * ps[i]); adj[i] = min(1.0, run)
    return adj
def fit_eval(Sc, Yc, Sf, Yf, gf, ref=None):
    th = gs.fit(Sc, Yc); p = gs.ge(Sf, th)
    out = dict(thresholds=th, metrics=intervals(p, Yf, gf))
    if ref is not None: out['minus_reference'] = compare(p, ref, Yf, gf)
    return out, p
def dev():
    g = gd.g203(); names = g['names']
    qh, vh, _ = st.load_q('e12', 'd3:27b', 'h', names)
    qm, vm, _ = st.load_q('e11', 'd3:27b', 'm', names)
    return dict(names=names, q=qh, qm=qm, Y=g['Y'](CATS), Y3=g['Y'](gc.CATS3), groups=g['groups'],
                S=np.stack([gc.f_fall(qh), gc.f_ppe(qh)], 1), MQ=st.mq_S(qm, CATS))

# ---------------------------------------------------------------- 1. weights (reviewer point 2)
A_GRID = [0, .25, .4, .5, .6, .75, 1]
D_GRID = [0, .15, .25, .35, .45, .6, .8]
E_GRID = [0, .15, .25, .4, .45, .6, .8]
B_GRID = [0, .25, .4, .5, .6, .75, 1]

def cv_f1(Sc, Yc, grp):
    _, per = gs.cv(Sc, Yc, grp); return float(np.mean(per))

def weights_analysis():
    c, f = cohort('calibration'), cohort('final')
    base_c = np.stack([S_fall(c['q']), S_ppe(c['q'])], 1); base_f = np.stack([S_fall(f['q']), S_ppe(f['q'])], 1)
    np.testing.assert_allclose(base_c, c['scores']['GROVE'], equal_nan=True)
    np.testing.assert_allclose(base_f, f['scores']['GROVE'], equal_nan=True)
    ref = f['pred']['GROVE']; rows = []
    def one(kind, params, Sc, Sf):
        r, p = fit_eval(Sc, c['Y'], Sf, f['Y'], f['groups'], ref)
        r.update(kind=kind, params=params, calibration_cv_F1=cv_f1(Sc, c['Y'], c['groups'])); rows.append(r); return r
    for a in A_GRID:
        for d in D_GRID:
            one('Fall', dict(a=a, d=d), np.stack([S_fall(c['q'], a, d), base_c[:, 1]], 1), np.stack([S_fall(f['q'], a, d), base_f[:, 1]], 1))
    for b in B_GRID:
        for gate in (True, False):
            one('PPE', dict(b=b, gate=gate), np.stack([base_c[:, 0], S_ppe(c['q'], b, gate)], 1), np.stack([base_f[:, 0], S_ppe(f['q'], b, gate)], 1))
    # Weights chosen jointly with the thresholds on calibration: best grouped cross-validated calibration F1.
    bf = max((r for r in rows if r['kind'] == 'Fall'), key=lambda r: r['calibration_cv_F1'])
    bp = max((r for r in rows if r['kind'] == 'PPE'), key=lambda r: r['calibration_cv_F1'])
    Sc = np.stack([S_fall(c['q'], bf['params']['a'], bf['params']['d']), S_ppe(c['q'], bp['params']['b'], bp['params']['gate'])], 1)
    Sf = np.stack([S_fall(f['q'], bf['params']['a'], bf['params']['d']), S_ppe(f['q'], bp['params']['b'], bp['params']['gate'])], 1)
    learned, _ = fit_eval(Sc, c['Y'], Sf, f['Y'], f['groups'], ref)
    learned.update(params=dict(**bf['params'], **bp['params']), calibration_cv_F1=cv_f1(Sc, c['Y'], c['groups']))
    submitted = [r for r in rows if r['kind'] == 'Fall' and r['params'] == dict(a=.5, d=.35)][0]
    f1s = np.array([r['metrics']['F1'][0] for r in rows]); fas = np.array([r['metrics']['False alarms'][0] for r in rows])
    fall_rows = [r for r in rows if r['kind'] == 'Fall']; ppe_rows = [r for r in rows if r['kind'] == 'PPE']
    summary = dict(grid_size=len(rows), final_F1_range=[f1s.min(), f1s.max()], final_false_alarm_range=[fas.min(), fas.max()],
                   within_002=int((np.abs(f1s - submitted['metrics']['F1'][0]) <= .02).sum()),
                   significant_worse_at_05=sum(1 for r in rows if r['minus_reference']['F1']['p'] is not None and r['minus_reference']['F1']['p'] < .05 and r['minus_reference']['F1']['diff'][0] < 0),
                   significant_better_at_05=sum(1 for r in rows if r['minus_reference']['F1']['p'] is not None and r['minus_reference']['F1']['p'] < .05 and r['minus_reference']['F1']['diff'][0] > 0),
                   fall_range=[min(r['metrics']['Fall F1'][0] for r in fall_rows), max(r['metrics']['Fall F1'][0] for r in fall_rows)],
                   ppe_range=[min(r['metrics']['Equipment F1'][0] for r in ppe_rows), max(r['metrics']['Equipment F1'][0] for r in ppe_rows)],
                   submitted=submitted, learned=learned)
    # Electrical (Eq. 3) exists only on the development images: grouped cross-validation there.
    dv = dev(); y = dv['Y3'][:, [gc.CATS3.index('Electrocution_Hazard')]]; elec = []
    for g in A_GRID:
        for e in E_GRID:
            S = S_elec(dv['q'], g, e)[:, None]; pi, per = gs.cv(S, y, dv['groups'])
            elec.append(dict(params=dict(g=g, e=e), cv_F1=float(np.mean(per)), cv_F1_sd=float(np.std(per))))
    np.testing.assert_allclose(S_elec(dv['q']), gc.f_elec(dv['q']), equal_nan=True)
    save('R2_weights', dict(label=R2, grids=dict(a=A_GRID, d=D_GRID, b=B_GRID), rows=rows, summary=summary, electrical_development=elec,
                            B3_logistic_reference=load('B3')['systems']['Logistic regression']['metrics']))
    # heat map figure
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    M = np.array([[r['metrics']['Fall F1'][0] for r in fall_rows if r['params']['a'] == a] for a in A_GRID])
    im = ax[0].imshow(M, cmap='viridis', origin='lower'); ax[0].set_xticks(range(len(D_GRID)), D_GRID); ax[0].set_yticks(range(len(A_GRID)), A_GRID)
    ax[0].set_xlabel('Protection discount (submitted 0.35)'); ax[0].set_ylabel('Weight of main question (submitted 0.5)'); ax[0].set_title('Fall F1, final set')
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): ax[0].text(j, i, f'{M[i, j]:.2f}', ha='center', va='center', fontsize=7, color='w')
    for k, gate in enumerate((True, False)):
        ax[1].plot(B_GRID, [r['metrics']['Equipment F1'][0] for r in ppe_rows if r['params']['gate'] == gate], marker='o', label='worker gate ' + ('on (submitted)' if gate else 'off'))
    ax[1].set_xlabel('Weight of main question (submitted 0.5)'); ax[1].set_title('Protective-equipment F1, final set'); ax[1].legend(fontsize=8)
    E = np.array([[x['cv_F1'] for x in elec if x['params']['g'] == g] for g in A_GRID])
    ax[2].imshow(E, cmap='viridis', origin='lower'); ax[2].set_xticks(range(len(E_GRID)), E_GRID); ax[2].set_yticks(range(len(A_GRID)), A_GRID)
    ax[2].set_xlabel('Testing discount (submitted 0.40)'); ax[2].set_title('Electrical F1, development (cross-validated)')
    for i in range(E.shape[0]):
        for j in range(E.shape[1]): ax[2].text(j, i, f'{E[i, j]:.2f}', ha='center', va='center', fontsize=7, color='w')
    fig.tight_layout(); fig.savefig(FIG / 'R2_weights.pdf'); fig.savefig(FIG / 'R2_weights.png', dpi=200)
    s = summary
    report('R2_weights', f"# Weight sensitivity (reviewer point 2)\n\n{R2}. Thresholds were refit on the 500 calibration images for every setting; final-set numbers only measure each setting.\n\n"
           f"Settings: {s['grid_size']}. Final micro-F1 range {s['final_F1_range'][0]:.3f} to {s['final_F1_range'][1]:.3f} (submitted {s['submitted']['metrics']['F1'][0]:.3f}); {s['within_002']} settings within 0.02. "
           f"False alarms per 100 hazard-free images {s['final_false_alarm_range'][0]:.1f} to {s['final_false_alarm_range'][1]:.1f}. "
           f"Significantly worse than submitted (p<0.05, uncorrected): {s['significant_worse_at_05']}; better: {s['significant_better_at_05']}.\n\n"
           f"Weights chosen with the thresholds on calibration (grouped cross-validation): {s['learned']['params']}; final F1 {fmt(s['learned']['metrics']['F1'])}, false alarms {fmt(s['learned']['metrics']['False alarms'])}, "
           f"difference from submitted {fmt(s['learned']['minus_reference']['F1']['diff'])} (p = {s['learned']['minus_reference']['F1']['p']}).\n\n"
           f"Electrical (development only, cross-validated F1): {min(x['cv_F1'] for x in elec):.3f} to {max(x['cv_F1'] for x in elec):.3f}; submitted {[x['cv_F1'] for x in elec if x['params'] == dict(g=.5, e=.4)][0]:.3f}.")

# ---------------------------------------------------------------- 2. calibration (reviewer point 3)
def ece(p, y, bins=15, adaptive=False):
    m = np.isfinite(p); p, y = p[m], y[m].astype(float)
    if adaptive: edges = np.unique(np.quantile(p, np.linspace(0, 1, bins + 1)))
    else: edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.searchsorted(edges, p, side='right') - 1, 0, len(edges) - 2); e = 0.0
    for b in range(len(edges) - 1):
        s = idx == b
        if s.any(): e += s.mean() * abs(p[s].mean() - y[s].mean())
    return float(e)
def brier(p, y):
    m = np.isfinite(p); return float(np.mean((p[m] - y[m]) ** 2))
def nll(p, y):
    m = np.isfinite(p); q = np.clip(p[m], 1e-6, 1 - 1e-6); return float(-np.mean(y[m] * np.log(q) + (1 - y[m]) * np.log(1 - q)))
def measures(p, y): return dict(ECE=ece(p, y), adaptive_ECE=ece(p, y, adaptive=True), Brier=brier(p, y), log_loss=nll(p, y))

class Recal:
    def __init__(self, kind, p, y):
        from scipy.optimize import minimize_scalar
        from sklearn.isotonic import IsotonicRegression
        from sklearn.linear_model import LogisticRegression
        m = np.isfinite(p); x = logit(np.clip(p[m], 1e-6, 1 - 1e-6)); t = y[m].astype(float); self.kind = kind
        if kind == 'temperature':
            r = minimize_scalar(lambda T: nll(expit(x / T), t), bounds=(0.05, 20), method='bounded'); self.T = float(r.x)
        elif kind == 'Platt':
            self.lr = LogisticRegression(C=1e6, max_iter=1000).fit(x[:, None], t); self.a, self.b = float(self.lr.coef_[0, 0]), float(self.lr.intercept_[0])
        elif kind == 'isotonic':
            self.iso = IsotonicRegression(out_of_bounds='clip', y_min=0, y_max=1).fit(p[m], t)
    def __call__(self, p):
        out = np.full(len(p), np.nan); m = np.isfinite(p); x = logit(np.clip(p[m], 1e-6, 1 - 1e-6))
        out[m] = expit(x / self.T) if self.kind == 'temperature' else expit(self.a * x + self.b) if self.kind == 'Platt' else self.iso.predict(p[m])
        return out
    def params(self): return dict(T=self.T) if self.kind == 'temperature' else dict(a=self.a, b=self.b) if self.kind == 'Platt' else dict(steps=int(len(self.iso.X_thresholds_)))

def calibration_analysis():
    c, f = cohort('calibration'), cohort('final')
    systems = {'GROVE (Eqs. 1-2)': (c['scores']['GROVE'], f['scores']['GROVE']), 'd3:27b main questions': (c['scores']['main_question'], f['scores']['main_question'])}
    for m in ('gemma4_31b', 'qwen3.5_27b', 'qwen3-vl_32b'):
        p = RES / f'C1_{m}_scores.npz'
        if p.exists():
            with np.load(p) as z: systems[m.replace('_', ':', 1) + ' main questions'] = (z['calibration'], z['final'])
    out = {}; curves = {}
    for name, (Sc, Sf) in systems.items():
        res = {}
        for j, cat in enumerate(CATS):
            yc, yf = c['Y'][:, j], f['Y'][:, j]; r = dict(raw=dict(calibration=measures(Sc[:, j], yc), final=measures(Sf[:, j], yf)))
            for kind in ('temperature', 'Platt', 'isotonic'):
                k = Recal(kind, Sc[:, j], yc); r[kind] = dict(params=k.params(), final=measures(k(Sf[:, j]), yf))
                curves[(name, cat, kind)] = k(Sf[:, j])
            curves[(name, cat, 'raw')] = Sf[:, j]; res[cat] = r
        # thresholds refit on recalibrated calibration scores; effect on the final trade-off
        ref = gs.ge(Sf, gs.fit(Sc, c['Y'])); res['operating_point'] = {'raw': dict(thresholds=gs.fit(Sc, c['Y']), metrics=intervals(ref, f['Y'], f['groups']))}
        for kind in ('temperature', 'Platt', 'isotonic'):
            ks = [Recal(kind, Sc[:, j], c['Y'][:, j]) for j in range(2)]
            Rc = np.stack([ks[j](Sc[:, j]) for j in range(2)], 1); Rf = np.stack([ks[j](Sf[:, j]) for j in range(2)], 1)
            th = gs.fit(Rc, c['Y']); p = gs.ge(Rf, th)
            # the same operating point expressed on the original score scale (smallest original score reaching the threshold)
            back = [float(np.nanmin(np.where(Rc[:, j] >= th[j], Sc[:, j], np.nan))) if (Rc[:, j] >= th[j]).any() else None for j in range(2)]
            res['operating_point'][kind] = dict(thresholds=th, original_scale_equivalent=back, metrics=intervals(p, f['Y'], f['groups']),
                                                minus_raw=compare(p, ref, f['Y'], f['groups']), decisions_changed=int((p != ref).sum()))
        out[name] = res
    save('R2_calibration', dict(label=R2, systems=out, bins=15))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    show = [s for s in ('GROVE (Eqs. 1-2)', 'd3:27b main questions', 'gemma4:31b main questions') if s in systems]
    fig, ax = plt.subplots(len(show), 2, figsize=(8, 3.2 * len(show)), squeeze=False)
    for i, name in enumerate(show):
        for j, cat in enumerate(CATS):
            a = ax[i, j]; y = f['Y'][:, j]; a.plot([0, 1], [0, 1], color='0.6', lw=1)
            for kind, st_ in (('raw', '-o'), ('temperature', '-s'), ('isotonic', '-^')):
                p = curves[(name, cat, kind)]; mk = np.isfinite(p); e = np.linspace(0, 1, 11); idx = np.clip(np.digitize(p[mk], e) - 1, 0, 9)
                xs = [p[mk][idx == b].mean() for b in range(10) if (idx == b).sum() >= 5]; ys = [y[mk][idx == b].mean() for b in range(10) if (idx == b).sum() >= 5]
                a.plot(xs, ys, st_, ms=3, label=f"{kind} (ECE {ece(p, y):.3f})")
            a.set_title(f"{name}: {'Fall' if j == 0 else 'Protective equipment'}", fontsize=9); a.set_xlabel('Predicted score'); a.set_ylabel('Observed violation rate'); a.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(FIG / 'R2_reliability.pdf'); fig.savefig(FIG / 'R2_reliability.png', dpi=200)
    lines = []
    for name, res in out.items():
        for cat in CATS:
            r = res[cat]
            lines.append([name, cat, *[f"{r[k]['final']['ECE']:.3f} / {r[k]['final']['Brier']:.3f}" for k in ('raw', 'temperature', 'Platt', 'isotonic')]])
    ops = [[name, k, fmt(v['metrics']['F1']), fmt(v['metrics']['False alarms']), v.get('decisions_changed', '—')] for name, res in out.items() for k, v in res['operating_point'].items()]
    report('R2_calibration', f"# Calibration of yes-probabilities (reviewer point 3)\n\n{R2}. Recalibration maps were fit per category on the 500 calibration images and applied once to the final set. ECE uses 15 equal-width bins.\n\n"
           + lines_table(['System', 'Category', 'Raw ECE / Brier', 'Temperature', 'Platt', 'Isotonic'], lines) + '\n\n'
           + lines_table(['System', 'Scores used for thresholds', 'Final micro-F1', 'False alarms per 100', 'Decisions changed'], ops))

# ---------------------------------------------------------------- 3. transfer between the development images and ConstructionSite10k
def transfer_analysis():
    c, f, d = cohort('calibration'), cohort('final'), dev()
    out = {}
    for name, Sc, Sf, Sd in (('GROVE', c['scores']['GROVE'], f['scores']['GROVE'], d['S']), ('main question', c['scores']['main_question'], f['scores']['main_question'], d['MQ'])):
        th_c, th_d = gs.fit(Sc, c['Y']), gs.fit(Sd, d['Y'])
        pi_cv, per = gs.cv(Sd, d['Y'], d['groups'])
        neg = ~d['Y'].any(1)
        out[name] = {
            'ConstructionSite10k final, own calibration thresholds': dict(thresholds=th_c, metrics=intervals(gs.ge(Sf, th_c), f['Y'], f['groups'])),
            'ConstructionSite10k final, development thresholds': dict(thresholds=th_d, metrics=intervals(gs.ge(Sf, th_d), f['Y'], f['groups']),
                                                                      minus_own=compare(gs.ge(Sf, th_d), gs.ge(Sf, th_c), f['Y'], f['groups'])),
            'development, ConstructionSite10k calibration thresholds': dict(thresholds=th_c, metrics=intervals(gs.ge(Sd, th_c), d['Y'], d['groups'])),
            'development, own thresholds (grouped cross-validation)': dict(F1=float(np.mean(per)), summary=gs.summary(pi_cv, d['Y'], CATS)),
        }
    save('R2_transfer_dev', dict(label=R2, note='Development labels follow the GROVE rules (vest at any time, falls from 1.8 m); ConstructionSite10k counts a missing vest only at night and falls from 3 m.', systems=out))
    rows = [[n, k, fmt(v['metrics']['F1']) if 'metrics' in v else f"{v['F1']:.3f}", fmt(v['metrics']['False alarms']) if 'metrics' in v else f"{v['summary']['false_alarms_per_100_negative']:.1f}"] for n, s in out.items() for k, v in s.items()]
    report('R2_transfer_dev', f"# Thresholds moved between image sources (reviewer point 1, part)\n\n{R2}.\n\n" + lines_table(['Scores', 'Setting', 'Micro-F1', 'False alarms per 100'], rows))

# ---------------------------------------------------------------- 4. significance tests (reviewer point 5, part)
def predictions(f):
    import revision_model_scores as rms, posthoc_partb as pb
    from revision_saved_controls import full_scores, valid_outputs
    P = {'main questions (d3:27b)': f['pred']['main_question'], 'gemma4:31b single-pass': f['pred']['single_pass']}
    term, _ = pb.ph_load('p06_final', 'qwen3.5:27b', 'sp')
    P['qwen3.5:27b single-pass'] = np.array([[bool(term[n]['output']['parsed'][k]['present']) if term[n]['status'] == 'valid' else False for k in CATS] for n in f['ids']])
    for m in ('gemma4_31b', 'qwen3.5_27b', 'qwen3-vl_32b'):
        if not (RES / f'C1_{m}_scores.npz').exists(): continue
        with np.load(RES / f'C1_{m}_scores.npz') as z: s = z['final']
        th = load(f'freeze_C1_{m}')['calibration_thresholds']; name = m.replace('_', ':', 1)
        P[f'{name} probabilities, standard grid'] = gs.ge(s, th)
        if exists(f'C1_logodds_{m}'):
            P[f'{name} probabilities, log-odds grid'] = logit(s) >= np.array(load(f'C1_logodds_{m}')['methods']['balanced']['logit_thresholds'])
        elif exists(f'C1_logodds_{m}_calibration'):
            q = logit(s) >= np.array(load(f'C1_logodds_{m}_calibration')['balanced'])
            if (q != P[f'{name} probabilities, standard grid']).any(): P[f'{name} probabilities, log-odds grid'] = q
    s16 = full_scores('final')
    P['gemma4:31b sixteen questions, standard grid'] = gs.ge(s16, load('C1full_gemma4_31b')['thresholds']['calibration_thresholds'])
    P['gemma4:31b sixteen questions, log-odds grid'] = logit(s16) >= np.array(load('C1full_logodds_calibration')['balanced'])
    rows = valid_outputs('C3_gemma4_31b', 'final')
    P['gemma4:31b three examples'] = np.array([[r['parsed'][c]['present'] for c in CATS] for r in rows], bool)
    for m in ('IDEA-Research/grounding-dino-tiny', 'google/owlv2-base-patch16-ensemble', 'iSEE-Laboratory/llmdet_tiny'):
        if not exists('freeze_C2_' + gc_safe(m)): continue
        s, _, _ = rms.scores('C2', m, 'final'); P[m.split('/')[-1] + ' alone'] = gs.ge(s, load('freeze_C2_' + gc_safe(m))['calibration_thresholds'])
    return P
def gc_safe(s): return s.replace(':', '_').replace('/', '_')

def significance_analysis():
    f = cohort('final'); P = predictions(f); y, g = f['Y'], f['groups']; G = f['pred']['GROVE']; rows = {}
    for name, p in P.items(): rows[name] = compare(G, p, y, g); rows[name]['metrics'] = intervals(p, y, g)
    # trained equipment detector: protective-equipment category only
    from revision_saved_controls import valid_outputs
    stem = 'C6_constructelligence_construction-site-safety-hazards'
    s6 = np.array([o['score'] for o in valid_outputs(stem, 'final')]); th6 = load('freeze_' + stem)['threshold']
    p6 = G.copy(); p6[:, 1] = s6 >= th6
    c6 = compare(G, p6, y, g); rows['trained equipment detector (equipment only)'] = {'Equipment F1': c6['Equipment F1']}
    fam = [(n, k) for n, r in rows.items() for k in ('F1', 'False alarms', 'Equipment F1') if k in r and r[k]['p'] is not None and (k != 'Equipment F1' or 'F1' not in r)]
    adj = holm([rows[n][k]['p'] for n, k in fam])
    for (n, k), a in zip(fam, adj): rows[n][k]['p_holm'] = float(a)
    save('R2_significance', dict(label=R2, direction='GROVE minus system', draws=4000, seed=gc.SEED, systems=rows))
    t = [[n, fmt(r['F1']['diff']) if 'F1' in r else '—', r.get('F1', {}).get('p', '—'), r.get('F1', {}).get('p_holm', '—'),
          fmt(r['False alarms']['diff']) if 'False alarms' in r else fmt(r['Equipment F1']['diff']) + ' (equipment F1)', r.get('False alarms', r.get('Equipment F1'))['p'], r.get('False alarms', r.get('Equipment F1')).get('p_holm', '—')] for n, r in rows.items()]
    report('R2_significance', f"# Paired significance tests (reviewer point 5)\n\n{R2}. GROVE minus each system on the 1,000 final images; grouped paired bootstrap, 4,000 draws; two-sided p-values; Holm adjustment over all tests in the table.\n\n"
           + lines_table(['System', 'Micro-F1 difference', 'p', 'Holm p', 'False-alarm difference', 'p', 'Holm p'], t))

# ---------------------------------------------------------------- 5. F1 by image condition (reviewer point 6, part)
def conditions_analysis():
    f = cohort('final'); meta = gd.meta(); out = {}
    systems = {'GROVE': f['pred']['GROVE'], 'main questions': f['pred']['main_question'], 'gemma4:31b single-pass': f['pred']['single_pass']}
    for field in ('illumination', 'camera_distance', 'view', 'quality_of_info'):
        vals = np.array([str(meta[i].get(field)) for i in f['ids']]); out[field] = {}
        for v in sorted(set(vals)):
            m = vals == v
            if m.sum() < 20: continue
            out[field][v] = dict(n=int(m.sum()), violations=int(f['Y'][m].any(1).sum()),
                                 systems={k: intervals(p[m], f['Y'][m], f['groups'][m]) for k, p in systems.items()})
    save('R2_conditions', dict(label=R2, conditions=out))
    rows = [[fld, v, d['n'], d['violations'], *[fmt(d['systems'][k]['F1']) for k in systems], fmt(d['systems']['GROVE']['False alarms'])] for fld, vs in out.items() for v, d in vs.items()]
    report('R2_conditions', f"# F1 by image condition (reviewer point 6)\n\n{R2}. Conditions are the ConstructionSite10k annotations. Strata with fewer than 20 images are omitted.\n\n"
           + lines_table(['Condition', 'Value', 'Images', 'With violation', *[k + ' F1' for k in systems], 'GROVE false alarms per 100'], rows))

# ---------------------------------------------------------------- 6. grounding ablation and identification x localization
def grounding_analysis():
    import revision_model_scores as rms
    f = cohort('final'); ids = f['ids']; idx = {n: i for i, n in enumerate(ids)}; T = st.true_cs(ids)
    items = read('results/e53_grounding_predictions.json')['items']
    G = f['pred']['GROVE']; qh = f['q']
    def ev(pred): e, _ = gs.box_eval(pred, T); return dict(F1_05=e['iou_0.5']['f1'], precision=e['iou_0.5']['precision'], recall=e['iou_0.5']['recall'], F1_03=e['iou_0.3']['f1'], predicted=e['iou_0.5']['pred_boxes'], matched=e['iou_0.5']['matched'])
    sub = {(v['image'], v['category']): v['boxes'][:1] for v in items if v['boxes']}
    rows = {'GROVE as submitted (GroundingDINO Swin-T, fallback DETR + OpenCLIP)': ev(sub)}
    rows['without the fallback'] = ev({(v['image'], v['category']): v['boxes'][:1] for v in items if v['boxes'] and v['source'] == 'GroundingDINO'})
    rows['up to five boxes per report'] = ev({(v['image'], v['category']): v['boxes'][:5] for v in items if v['boxes']})
    rows['no grounding'] = ev({})
    det = {}
    for m in ('IDEA-Research/grounding-dino-tiny', 'google/owlv2-base-patch16-ensemble', 'iSEE-Laboratory/llmdet_tiny'):
        p = rms.path_for('C2', m, 'final')
        if not p.exists(): continue
        ids_, R = rms.records('C2', m, 'final'); det[m.split('/')[-1]] = {n: r['output']['phrases'] for n, r in zip(ids_, R) if r['status'] == 'valid'}
    reports_ = [(v['image'], v['category'], v['phrase']) for v in items]
    for dn, D in det.items():
        rows[f'{dn}, GROVE phrase'] = ev({(n, c): [D[n][ph]['box']] for n, c, ph in reports_ if ph in (D.get(n) or {})})
        other = {}
        for n, c, ph in reports_:
            alts = [x for x in gc.FIXED_PHRASES[c].values() if x != ph and x != 'worker using power tool']
            if alts and n in D: other[(n, c)] = [D[n][alts[0]]['box']]
        rows[f'{dn}, the other phrase of the category'] = ev(other)
        best = {}
        for n, c, ph in reports_:
            if n not in D: continue
            cand = [D[n][x]['box'] for x in gc.FIXED_PHRASES[c].values()]
            ious = [gs.iou_matrix([b], T.get((n, c), [])).max() if T.get((n, c)) else 0 for b in cand]
            best[(n, c)] = [cand[int(np.argmax(ious))]]
        rows[f'{dn}, best phrase per report (upper bound)'] = ev(best)
        # localization independent of identification: every labeled category, phrase chosen by the fact questions
        orc = {}
        for (n, c) in T:
            ph, _ = st.fixed_phrase(qh, idx[n], c)
            if ph and n in D: orc[(n, c)] = [D[n][ph]['box']]
        rows[f'{dn}, all labeled violations (identification assumed correct)'] = ev(orc)
    # identification x localization
    lab = {(n, c): bool(f['Y'][idx[n], CATS.index(c)]) for n in ids for c in CATS}
    cross = {}
    for v in items:
        k = (v['image'], v['category']); correct = lab[k]
        if v['boxes']:
            best = gs.iou_matrix(v['boxes'][:1], T.get(k, [])).max() if T.get(k) else 0.0
            box = 'box IoU>=0.5' if best >= .5 else 'box IoU 0.3-0.5' if best >= .3 else 'box elsewhere'
            src = v['source']
        else: box, src = 'no box', 'none'
        cross.setdefault(v['category'], {}).setdefault('true report' if correct else 'false alarm', {}).setdefault(box, 0)
        cross[v['category']]['true report' if correct else 'false alarm'][box] += 1
        cross.setdefault('by source', {}).setdefault(src, [0, 0]); cross['by source'][src][0 if correct else 1] += 1
    from sklearn.metrics import roc_auc_score
    lg = [(max(v.get('logits') or [0]), lab[(v['image'], v['category'])]) for v in items if v['boxes'] and v['source'] == 'GroundingDINO']
    auc = roc_auc_score([b for _, b in lg], [a for a, _ in lg]) if len({b for _, b in lg}) > 1 else None
    # gate identification on the primary detector finding a box (drop reports boxed only by the fallback)
    gated = G.copy()
    for v in items:
        if v['source'] != 'GroundingDINO': gated[idx[v['image']], CATS.index(v['category'])] = False
    gate = dict(rule='report only when GroundingDINO returns a box', metrics=intervals(gated, f['Y'], f['groups']), minus_GROVE=compare(gated, G, f['Y'], f['groups']))
    # are violations that GROVE misses harder to localize? GroundingDINO tiny box for the phrase chosen by the fact questions
    loc = {}
    if 'grounding-dino-tiny' in det:
        D = det['grounding-dino-tiny']
        for (n, c), tb in T.items():
            i, j = idx[n], CATS.index(c); ph, _ = st.fixed_phrase(qh, i, c)
            if not ph or n not in D: continue
            hit = gs.iou_matrix([D[n][ph]['box']], tb).max() >= .5
            key = (c, 'reported' if G[i, j] else 'missed'); a = loc.setdefault('%s / %s' % key, [0, 0]); a[0] += int(hit); a[1] += 1
    save('R2_grounding', dict(label=R2, ablation=rows, identification_by_localization=cross, localization_rate_by_identification=loc, detector_confidence_AUC_true_vs_false_reports=auc, require_a_box=gate))
    t = [[k, v['predicted'], v['matched'], f"{v['precision']:.3f}", f"{v['recall']:.3f}", f"{v['F1_05']:.3f}", f"{v['F1_03']:.3f}"] for k, v in rows.items()]
    report('R2_grounding', f"# Grounding ablation (reviewer point 6)\n\n{R2}. Final set; boxes are scored as in the paper (one-to-one matching, IoU 0.5 and 0.3).\n\n"
           + lines_table(['Setting', 'Boxes', 'Matched at 0.5', 'Precision', 'Recall', 'F1 at 0.5', 'F1 at 0.3'], t)
           + '\n\nLocalization (GroundingDINO tiny, IoU 0.5) of labeled violations by identification: ' + json.dumps(loc) + f"\n\nDetector confidence separating true reports from false alarms (area under the curve): {auc}.\n\nReporting only when GroundingDINO finds a box: F1 {fmt(gate['metrics']['F1'])}, false alarms {fmt(gate['metrics']['False alarms'])}; minus GROVE {fmt(gate['minus_GROVE']['F1']['diff'])} (p={gate['minus_GROVE']['F1']['p']}).\n\n"
           + '```\n' + json.dumps(cross, indent=1) + '\n```')

# ---------------------------------------------------------------- 7. stratified error sample for author coding
TAXONOMY = {
    'L1': 'Label rule: the condition is visible but outside the dataset rule (for example, no vest in daylight, fall height under 3 m)',
    'L2': 'Label error: the dataset label is wrong (missed or false violation)',
    'M1': 'Model saw something that is not there (no such condition in the photo)',
    'M2': 'Model misread a visible object (for example, clothing colour, a harness, a guardrail)',
    'M3': 'Model missed a clearly visible violation',
    'V1': 'Small or distant worker or object',
    'V2': 'Occlusion or crowding',
    'V3': 'Night, glare or low light',
    'U': 'Cannot judge from the photo',
}
def sample_analysis(n_per_cell=40):
    f = cohort('final'); G = f['pred']['GROVE']; Y = f['Y']; meta = gd.meta(); rng = np.random.RandomState(gc.SEED + 2)
    import csv
    b4 = {(r['image_id'], r['category']) for r in csv.DictReader((ROOT / 'private' / 'B4_review_form.csv').open())}
    cells = {}
    for i, n in enumerate(f['ids']):
        for j, c in enumerate(CATS):
            if G[i, j] != Y[i, j] and (n, c) not in b4:
                kind = 'false alarm' if G[i, j] else 'miss'; night = str(meta[n].get('illumination')) == 'night'
                cells.setdefault((c, kind), []).append((n, night))
    rows = []
    for (c, kind), lst in sorted(cells.items()):
        night = [x for x in lst if x[1]]; day = [x for x in lst if not x[1]]
        k_n = min(len(night), max(8, round(n_per_cell * len(night) / len(lst)))) if night else 0; k_d = min(len(day), n_per_cell - k_n)
        pick = [night[t] for t in rng.choice(len(night), k_n, replace=False)] + [day[t] for t in rng.choice(len(day), k_d, replace=False)]
        for n, nt in pick:
            i = f['ids'].index(n); j = CATS.index(c)
            reason = ' / '.join(str((meta[n]['rules'][r] or {}).get('reason') or '') for r in (('2', '3') if j == 0 else ('1',)) if meta[n]['rules'][r])
            rows.append(dict(image=n, category=c, error=kind, night=nt, cell_size=len(lst), cell_night=len(night), weight=(len(night) / k_n if nt else len(day) / max(k_d, 1)),
                             GROVE_score=float(f['scores']['GROVE'][i, j]), dataset_reason=reason, illumination=meta[n].get('illumination'),
                             camera_distance=meta[n].get('camera_distance'), view=meta[n].get('view'), code='', second_code='', note=''))
    private = ROOT / 'private' / 'R2_error_sample'; private.mkdir(parents=True, exist_ok=True)
    with (private / 'R2_error_sample.csv').open('w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (private / 'R2_taxonomy.json').write_text(json.dumps(TAXONOMY, indent=1))
    save('R2_error_sample_design', dict(label=R2, cells={f'{c} / {k}': len(v) for (c, k), v in cells.items()}, n_sampled=len(rows), excluded_B4=len(b4), taxonomy=TAXONOMY,
                                        seed=gc.SEED + 2, note='Images are private (MOCS licence); the coding sheet lists identifiers only.'))
    print('sample', len(rows), {f'{c}/{k}': len(v) for (c, k), v in cells.items()})

if __name__ == '__main__':
    todo = sys.argv[1:] or ['weights', 'calibration', 'transfer', 'significance', 'conditions', 'grounding', 'sample']
    fns = dict(weights=weights_analysis, calibration=calibration_analysis, transfer=transfer_analysis, significance=significance_analysis,
               conditions=conditions_analysis, grounding=grounding_analysis, sample=sample_analysis)
    for t in todo:
        print('==', t, flush=True); fns[t]()
