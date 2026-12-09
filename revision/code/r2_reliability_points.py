"""Points for the reliability diagrams (10 equal-width bins, bins with at least 5 images)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r2_saved import *  # noqa
c, f = cohort('calibration'), cohort('final'); out = {}
systems = {'GROVE': (c['scores']['GROVE'], f['scores']['GROVE']), 'main': (c['scores']['main_question'], f['scores']['main_question'])}
with np.load(RES / 'C1_gemma4_31b_scores.npz') as z: systems['gemma'] = (z['calibration'], z['final'])
for name, (Sc, Sf) in systems.items():
    for j, cat in enumerate(CATS):
        y = f['Y'][:, j]
        for kind in ('raw', 'isotonic'):
            p = Sf[:, j] if kind == 'raw' else Recal('isotonic', Sc[:, j], c['Y'][:, j])(Sf[:, j])
            m = np.isfinite(p); idx = np.clip((p[m] * 10).astype(int), 0, 9); pts = []
            for b in range(10):
                s = idx == b
                if s.sum() >= 5: pts.append([round(float(p[m][s].mean()), 3), round(float(y[m][s].mean()), 3), int(s.sum())])
            out[f'{name}|{cat}|{kind}'] = dict(points=pts, ECE=round(ece(p, y), 3))
(RES / 'R2_reliability_points.json').write_text(json.dumps(out, indent=1)); print('ok', len(out))
