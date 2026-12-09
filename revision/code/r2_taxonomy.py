"""Reviewer point 6: error taxonomy from the stratified sample coded by the authors, weighted to all final-set errors. Post hoc."""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_metrics import *  # noqa: F401,F403
import openpyxl

R2 = 'post hoc (second revision round, Mac); stratified sample coded by the first author'
OUT = ROOT / 'private' / 'R2_error_sample'
NICE = {'Fall': 'Fall_Hazard', 'Protective equipment': 'PPE_Violation'}
MAIN = ['L1', 'L2', 'M1', 'M2', 'M3', 'U']

def main():
    f = cohort('final'); G, Y = f['pred']['GROVE'], f['Y']; meta = gd.meta()
    total = {}
    for i, n in enumerate(f['ids']):
        for j, c in enumerate(CATS):
            if G[i, j] != Y[i, j]:
                k = (c, 'false alarm' if G[i, j] else 'miss'); night = str(meta[n].get('illumination')) == 'night'
                total.setdefault(k, [0, 0])[0 if night else 1] += 1
    design = list(csv.DictReader((OUT / 'R2_error_sample.csv').open()))
    ws = openpyxl.load_workbook(OUT / 'R2_error_sample_coding.xlsx')['Coding']
    coded = {(str(r[1]), NICE[r[2]]): (r[8], r[9]) for r in ws.iter_rows(min_row=2, values_only=True) if r[1]}
    rows = []
    for d in design:
        code, second = coded[(d['image'], d['category'])]
        assert code in MAIN, (d['image'], code)
        rows.append(dict(cell=(d['category'], d['error']), night=d['night'] == 'True', code=code, second=second or ''))
    # weight = (errors of that cell and lighting stratum) / (sampled of that stratum)
    cnt = {}
    for r in rows: cnt.setdefault((r['cell'], r['night']), 0); cnt[(r['cell'], r['night'])] += 1
    for r in rows: r['w'] = total[r['cell']][0 if r['night'] else 1] / cnt[(r['cell'], r['night'])]
    rng = np.random.RandomState(gc.SEED + 3)
    def shares(sub, key='code', labels=MAIN):
        W = sum(r['w'] for r in sub)
        return {m: sum(r['w'] for r in sub if r[key] == m) / W for m in labels}
    def boot(sub, key='code', labels=MAIN, B=4000):
        strata = {}
        for r in sub: strata.setdefault((r['cell'], r['night']), []).append(r)
        draws = []
        for _ in range(B):
            s = [x for g in strata.values() for x in (g[t] for t in rng.randint(0, len(g), len(g)))]
            draws.append(shares(s, key, labels))
        return {m: list(np.percentile([d[m] for d in draws], [2.5, 97.5])) for m in labels}
    out = {}
    for cell in sorted(total):
        sub = [r for r in rows if r['cell'] == cell]
        out[' / '.join(cell)] = dict(errors=sum(total[cell]), sampled=len(sub), share=shares(sub), interval=boot(sub),
                                     condition=shares(sub, 'second', ['V1', 'V2', 'V3', '']))
    out['all errors'] = dict(errors=sum(sum(v) for v in total.values()), sampled=len(rows), share=shares(rows), interval=boot(rows),
                             condition=shares(rows, 'second', ['V1', 'V2', 'V3', '']))
    # F1 if the errors of one mode were absent (estimated counts; a fixed miss becomes a correct report)
    tp = int((G & Y).sum()); fp = int((G & ~Y).sum()); fn = int((~G & Y).sum()); f1 = 2 * tp / (2 * tp + fp + fn)
    est = {m: {k: sum(r['w'] for r in rows if r['code'] == m and r['cell'][1] == k) for k in ('false alarm', 'miss')} for m in MAIN}
    per_mode = {}
    for m in MAIN:
        a, b = est[m]['false alarm'], est[m]['miss']
        per_mode[m] = dict(estimated_false_alarms=a, estimated_misses=b, F1_without_mode=2 * (tp + b) / (2 * (tp + b) + (fp - a) + (fn - b)))
    lab = [m for m in ('L1', 'L2')]
    a = sum(est[m]['false alarm'] for m in lab); b = sum(est[m]['miss'] for m in lab)
    res = dict(label=R2, taxonomy=json.loads((OUT / 'R2_taxonomy.json').read_text()), cells=out, F1=f1, TP=tp, FP=fp, FN=fn, per_mode=per_mode,
               F1_without_label_modes=2 * (tp + b) / (2 * (tp + b) + (fp - a) + (fn - b)),
               note='Shares are weighted to all final-set errors of each category, error type and lighting stratum. Intervals: stratified bootstrap, 4,000 draws.')
    save('R2_taxonomy', res)
    t = [[k, v['errors'], v['sampled'], *[f"{100 * v['share'][m]:.0f}" for m in MAIN]] for k, v in out.items()]
    pm = [[m, f"{v['estimated_false_alarms']:.0f}", f"{v['estimated_misses']:.0f}", f"{v['F1_without_mode']:.3f}"] for m, v in per_mode.items()]
    report('R2_taxonomy', f"# Error taxonomy (reviewer point 6)\n\n{R2}. GROVE final F1 {f1:.3f}.\n\n" + lines_table(['Cell', 'Errors', 'Coded', *[m + ' %' for m in MAIN]], t)
           + '\n\n' + lines_table(['Mode', 'Estimated false alarms', 'Estimated misses', 'F1 without this mode'], pm)
           + f"\n\nF1 if label-rule and label errors (L1, L2) were not counted: {res['F1_without_label_modes']:.3f}.")

if __name__ == '__main__': main()
