"""Add the numbers of the "More checks" section to src/data/numbers.json.

Sources are files in this repository (revision/results/), so every entry carries "in_repo": true and
tools/check_numbers.py re-reads it on every run, also on GitHub. Standard library only.
Run from website/:  python3 tools/export_more_checks.py
"""
import json, os
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(SITE)
P = os.path.join(SITE, 'src', 'data', 'numbers.json')

def jget(o, path):
    for k in path: o = o[k]
    return o

PIC = ['labels', 'missing hard hat', 'd3:27b hard-hat fact question']
GOP = ['systems', 'GROVE (Eqs. 1-2)']
E = {
    # key: (source, key_path, unit, interval_key_path or None)
    'more.pictor.n_test': ('revision/results/R2_pictor.json', ['test_images'], 'images', None),
    'more.pictor.n_all': ('revision/results/R2_pictor.json', ['images'], 'images', None),
    'more.pictor.fact.cs10k': ('revision/results/R2_pictor.json', PIC + ['ConstructionSite10k calibration threshold', 'F1'], 'F1', PIC + ['ConstructionSite10k calibration threshold', 'F1_95']),
    'more.pictor.fact.dev': ('revision/results/R2_pictor.json', PIC + ['development threshold', 'F1'], 'F1', PIC + ['development threshold', 'F1_95']),
    'more.pictor.fact.p400': ('revision/results/R2_pictor.json', PIC + ['Pictor threshold, 400 labeled images', 'F1'], 'F1', PIC + ['Pictor threshold, 400 labeled images', 'F1_95']),
    'more.pictor.fact.p25': ('revision/results/R2_pictor.json', PIC + ['learning curve', '25', 'F1_mean'], 'mean F1 over 200 draws', None),
    'more.weights.n': ('revision/results/R2_weights.json', ['summary', 'grid_size'], 'settings', None),
    'more.weights.f1_lo': ('revision/results/R2_weights.json', ['summary', 'final_F1_range', 0], 'F1', None),
    'more.weights.f1_hi': ('revision/results/R2_weights.json', ['summary', 'final_F1_range', 1], 'F1', None),
    'more.weights.learned.f1': ('revision/results/R2_weights.json', ['summary', 'learned', 'metrics', 'F1', 0], 'F1', None),
    'more.weights.learned.fa': ('revision/results/R2_weights.json', ['summary', 'learned', 'metrics', 'False alarms', 0], 'false alarms per 100 hazard-free images', None),
    'more.cal.ece.fall.raw': ('revision/results/R2_calibration.json', GOP + ['Fall_Hazard', 'raw', 'final', 'ECE'], 'expected calibration error', None),
    'more.cal.ece.ppe.raw': ('revision/results/R2_calibration.json', GOP + ['PPE_Violation', 'raw', 'final', 'ECE'], 'expected calibration error', None),
    'more.cal.ece.fall.iso': ('revision/results/R2_calibration.json', GOP + ['Fall_Hazard', 'isotonic', 'final', 'ECE'], 'expected calibration error', None),
    'more.cal.ece.ppe.iso': ('revision/results/R2_calibration.json', GOP + ['PPE_Violation', 'isotonic', 'final', 'ECE'], 'expected calibration error', None),
    'more.cal.iso.f1': ('revision/results/R2_calibration.json', GOP + ['operating_point', 'isotonic', 'metrics', 'F1', 0], 'F1', None),
    'more.cal.iso.fa': ('revision/results/R2_calibration.json', GOP + ['operating_point', 'isotonic', 'metrics', 'False alarms', 0], 'false alarms per 100 hazard-free images', None),
    'more.qwen3vl.f1': ('revision/results/C1_qwen3-vl_32b.json', ['metrics', 'F1', 0], 'F1', ['metrics', 'F1']),
    'more.qwen3vl.fa': ('revision/results/C1_qwen3-vl_32b.json', ['metrics', 'False alarms', 0], 'false alarms per 100 hazard-free images', None),
    'more.llmdet.f1': ('revision/results/C2_iSEE-Laboratory_llmdet_tiny.json', ['metrics', 'F1', 0], 'F1', ['metrics', 'F1']),
    'more.llmdet.fa': ('revision/results/C2_iSEE-Laboratory_llmdet_tiny.json', ['metrics', 'False alarms', 0], 'false alarms per 100 hazard-free images', None),
    'more.tokens.grove': ('revision/results/R2_compute_ollama.json', ['systems', 'GROVE decision step (d3:27b, 16 questions)', 'input_tokens'], 'input tokens per image', None),
    'more.tokens.gemma': ('revision/results/R2_compute_ollama.json', ['systems', 'gemma4:31b single-pass', 'input_tokens'], 'input tokens per image', None),
    'more.errors.f1_without_rule': ('revision/results/R2_taxonomy.json', ['per_mode', 'L1', 'F1_without_mode'], 'estimated F1', None),
    'more.errors.f1_without_miss': ('revision/results/R2_taxonomy.json', ['per_mode', 'M3', 'F1_without_mode'], 'estimated F1', None),
    'more.box.grove': ('revision/results/R2_grounding.json', ['ablation', 'GROVE as submitted (GroundingDINO Swin-T, fallback DETR + OpenCLIP)', 'F1_05'], 'box F1 at overlap 0.5', None),
    'more.box.all_labeled': ('revision/results/R2_grounding.json', ['ablation', 'grounding-dino-tiny, all labeled violations (identification assumed correct)', 'F1_05'], 'box F1 at overlap 0.5', None),
}

data = json.load(open(P, encoding='utf-8'))
cache = {}
for key, (src, kp, unit, ikp) in E.items():
    if src not in cache: cache[src] = json.load(open(os.path.join(REPO, *src.split('/')), encoding='utf-8'))
    e = {'unit': unit, 'source': src, 'key_path': kp, 'post_hoc': True, 'in_repo': True, 'value': jget(cache[src], kp)}
    if ikp:
        iv = jget(cache[src], ikp); e['interval_key_path'] = ikp
        e['interval'] = [iv[-2], iv[-1]]
    data['numbers'][key] = e
open(P, 'w', encoding='utf-8').write(json.dumps(data, indent=1, ensure_ascii=False, separators=(',', ': ')))
print('added', len(E), 'entries; total', len(data['numbers']))
