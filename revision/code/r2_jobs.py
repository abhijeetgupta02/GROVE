"""Second-round revision jobs (December 2026), all post hoc.

Pictor-v3 transfer images, the LLMDet tiny detector and qwen3-vl:32b probability scores.
Existing code and results are only read; new runs and results use new file names.
"""
import json, os, re, subprocess, sys, time, types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_models as rm
from revision_models import ROOT, gc, gd, gs, np, Image, safe, path_for, read_records, CATS, TAG, save, intervals, cohort

PICTOR = ROOT / 'private/round2/pictor'
PQ95 = ROOT / 'private/round2/pictor_q95'
LLMDET = 'iSEE-Laboratory/llmdet_tiny'
PPE_KEYS = ['PPE_Violation', 'f_worker', 'f_ppe_nohat', 'f_ppe_novest', 'f_ppe_noeye_glove']
rm.DETECTORS.append(LLMDET)

# ---------------------------------------------------------------- Pictor-v3 images and labels
def pid(fname):
    m = re.search(r'\((\d+)\)', fname)
    return 'pictor_' + (m.group(1) if m else re.sub(r'\W+', '_', Path(fname).stem))

def parse_label_file(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        parts = line.strip().split()
        if not parts: continue
        name = parts[0]; boxes = []
        for t in parts[1:]:
            v = t.split(',')
            if len(v) == 5: boxes.append(([float(x) for x in v[:4]], int(v[4])))
        out[Path(name).name] = boxes
    return out

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i
    return i / u if u > 0 else 0.0

def inside(small, big):
    ix = max(0, min(small[2], big[2]) - max(small[0], big[0])); iy = max(0, min(small[3], big[3]) - max(small[1], big[1]))
    a = (small[2] - small[0]) * (small[3] - small[1])
    return ix * iy / a if a > 0 else 0.0

def prepare_pictor():
    """Labels from approach-02 (one class per worker). The class order is checked against approach-01
    (separate worker, hat and vest boxes) before use."""
    lab = PICTOR / 'Labels'
    a2, a1 = {}, {}
    for s in ('train', 'valid', 'test'):
        a2.update(parse_label_file(lab / f'pictor_ppe_crowdsourced_approach-02_{s}.txt'))
        a1.update(parse_label_file(lab / f'pictor_ppe_crowdsourced_approach-01_{s}.txt'))
    imgs = {p.name: p for p in (PICTOR / 'Images').iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png')}
    names = sorted(n for n in a2 if n in imgs)
    # Approach-01 boxes: 0 hard hat, 1 vest, 2 worker (read from the files: workers are the large boxes, hats sit at their top).
    # Infer the meaning of each approach-02 worker class from the hat and vest boxes inside the same worker.
    votes = {}
    for n in names:
        if n not in a1: continue
        objs = a1[n]
        for box, c in a2[n]:
            w = [b for b, k in objs if k == 2 and iou(b, box) > 0.7]
            if not w: continue
            hat = any(k == 0 and inside(b, box) > 0.6 for b, k in objs)
            vest = any(k == 1 and inside(b, box) > 0.6 for b, k in objs)
            votes.setdefault(c, {}).setdefault((hat, vest), 0)
            votes[c][(hat, vest)] += 1
    mapping = {c: max(v, key=v.get) for c, v in votes.items()}
    agreement = {c: v[mapping[c]] / sum(v.values()) for c, v in votes.items()}
    assert len(set(mapping.values())) == len(mapping) == 4, (mapping, votes)
    PQ95.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in names:
        i = pid(n); out = PQ95 / f'{i}.q95.jpg'
        if not out.exists():
            with Image.open(imgs[n]) as im: im.convert('RGB').save(out, format='JPEG', quality=95)
        workers = [dict(box=b, hat=mapping[c][0], vest=mapping[c][1]) for b, c in a2[n]]
        rows.append(dict(id=i, file=n, workers=len(workers), no_hat=sum(not w['hat'] for w in workers),
                         no_vest=sum(not w['vest'] for w in workers),
                         label_ppe=any(not (w['hat'] and w['vest']) for w in workers),
                         label_no_hat=any(not w['hat'] for w in workers), boxes=workers))
    meta = dict(source='Pictor-v3 crowd-sourced images (Nath, Behzadan and Paal, Automation in Construction 112, 103085, 2020)',
                label_rule='An image is positive for protective equipment when any labeled worker lacks a hard hat or a safety vest.',
                class_mapping={str(c): dict(hat=m[0], vest=m[1]) for c, m in mapping.items()},
                class_mapping_agreement=agreement, class_mapping_votes={str(c): {str(k): n for k, n in v.items()} for c, v in votes.items()},
                n_images=len(rows), n_positive=sum(r['label_ppe'] for r in rows), images=rows)
    (ROOT / 'results/R2_pictor_labels.json').write_text(json.dumps(meta, indent=1))
    print('Pictor prepared', len(rows), 'images,', meta['n_positive'], 'positive; mapping', meta['class_mapping'], agreement, flush=True)

def pictor_ids():
    return [r['id'] for r in json.loads((ROOT / 'results/R2_pictor_labels.json').read_bytes())['images']]

# ---------------------------------------------------------------- patches for the existing job runner
_image_path, _select_ids, _config = rm.image_path, rm.select_ids, rm.config
def image_path(i):
    return PQ95 / f'{i}.q95.jpg' if str(i).startswith('pictor_') else _image_path(i)
def select_ids(job, part, model):
    return pictor_ids() if part == 'pictor' else _select_ids(job, part, model)
def config(job, model, part):
    if model == LLMDET:
        import torch, transformers
        cfg = _config(job, model, part)
        cfg['runtime'] = f'torch {torch.__version__} / transformers {transformers.__version__}'
        return cfg
    cfg = _config(job, model, part)
    if part == 'pictor' and model == 'd3:27b':
        cfg['questions'] = [(k, q) for k, q in cfg['questions'] if k in PPE_KEYS]
        cfg['note'] = 'Protective-equipment questions only; the other questions do not enter the protective-equipment score.'
    return cfg
rm.image_path, rm.select_ids, rm.config = image_path, select_ids, config

def run_part(job, model, part, detector_queue=False):
    """Retry wrapper like revision_run_full.call, with the patches applied in the child process."""
    env = dict(os.environ)
    for delay in (0,) + (30,) * 20:
        if delay: time.sleep(delay)
        p = subprocess.run([sys.executable, '-B', __file__, 'job', job, model, part] + (['--detector-queue'] if detector_queue else []), env=env)
        if not p.returncode: return
        path = path_for(job, model, part)
        if not path.exists(): break
        last = gc.read_jsonl(str(path))[-1]; message = last.get('error', '').lower()
        if last.get('terminal') or not any(k in message for k in ('timeout', 'timed out', 'connection', 'http 500', 'http 502', 'http 503', 'http 504', 'eof')): break
    raise RuntimeError(f'{job} {model} {part} stopped')

def job_child(job, model, part, detector_queue):
    if detector_queue:
        # The detector runs on the GPU through PyTorch beside the Ollama queue: separate lock, no Ollama unload.
        rm.fcntl = types.SimpleNamespace(flock=lambda *a: None, LOCK_EX=0, LOCK_NB=0, LOCK_UN=0)
        rm.unload = lambda: None
        if os.environ.get('R2_DETECTOR_DEVICE') == 'cpu':
            import torch; torch.backends.mps.is_available = lambda: False; torch.set_num_threads(int(os.environ.get('R2_THREADS', '8')))
    rm.job_run(job, model, part)

# ---------------------------------------------------------------- evaluations
def eval_c1(model):
    """Same as revision_model_scores.evaluate for C1, without a same-model single-pass comparison
    (no single-pass run of this model exists on the final set)."""
    import revision_model_scores as rms
    rms.freeze('C1', model)
    fr = json.loads((ROOT / 'results' / f'freeze_C1_{safe(model)}.json').read_bytes())
    d = cohort('final'); y = d['Y']; grp = d['groups']
    s, _, statuses = rms.scores('C1', model, 'final'); sc, _, _ = rms.scores('C1', model, 'calibration')
    p = gs.ge(s, fr['calibration_thresholds']); fixed = gs.ge(s, 0.5)
    res = dict(label=TAG + ', second round', model=model, thresholds=fr, metrics=intervals(p, y, grp), statuses=statuses,
               fixed_05=intervals(fixed, y, grp), comparisons={})
    for k in ('GROVE', 'main_question'): res['comparisons'][k + ' minus new'] = intervals(d['pred'][k], y, grp, p)
    res['comparisons']['target-fit minus 0.5'] = intervals(p, y, grp, fixed)
    np.savez_compressed(ROOT / 'results' / f'C1_{safe(model)}_scores.npz', name=model + ' token probability', calibration=sc, final=s)
    save(f'C1_{safe(model)}', res)

def eval_c2(model):
    import revision_model_scores as rms
    rms.freeze('C2', model); rms.evaluate('C2', model)

# ---------------------------------------------------------------- compute measurement (reviewer point 5)
def tokens(n=12):
    """Tokens, time and memory per image for every model-based system, on the same seeded final images, models warm."""
    calls = []; _post = rm.post
    def post(path, body):
        r = _post(path, body)
        calls.append({k: r.get(k) for k in ('prompt_eval_count', 'eval_count', 'total_duration', 'load_duration', 'prompt_eval_duration', 'eval_duration', 'usage')})
        return r
    rm.post = post
    ids = rm.seeded(gd.list_ids('final'), n + 1)
    m_questions = [(k, q) for k, q in rm.read('freeze/set_m.json')['questions'].items()]
    systems = [('GROVE decision step (d3:27b, 16 questions)', 'C0', 'd3:27b', 'calibration', None),
               ('Main questions (d3:27b, 4 questions)', 'C0', 'd3:27b', 'calibration', m_questions),
               ('gemma4:31b single-pass', 'C0', 'gemma4:31b', 'final', None),
               ('qwen3.5:27b single-pass', 'C0', 'qwen3.5:27b', 'final', None),
               ('gemma4:31b three examples', 'C3', 'gemma4:31b', 'final', None),
               ('gemma4:31b probabilities, 2 questions', 'C1', 'gemma4:31b', 'final', None),
               ('gemma4:31b probabilities, 16 questions', 'C1full', 'gemma4:31b', 'final', None),
               ('qwen3.5:27b probabilities, 2 questions', 'C1', 'qwen3.5:27b', 'final', None),
               ('qwen3-vl:32b probabilities, 2 questions', 'C1', 'qwen3-vl:32b', 'final', None)]
    part_file = ROOT / 'results' / 'R2_compute_ollama_partial.json'
    out = json.loads(part_file.read_bytes()) if part_file.exists() else {}
    for label, job, model, part, qs in systems:
        if label in out: continue
        cfg = rm.config(job, model, part)
        if qs is not None: cfg['questions'] = qs
        if job == 'C3': cfg['demonstration_prompt'] = 'Example. Judge the two dataset-labeled categories, Fall and protective equipment.'
        rm.unload(); rm.execute(cfg, ids[0])  # warm-up, not counted
        rec = []
        for name in ids[1:]:
            for attempt in range(4):
                try:
                    calls.clear(); t0 = time.perf_counter(); status, _ = rm.execute(cfg, name); sec = time.perf_counter() - t0; break
                except RuntimeError as e:
                    print('retry', label, name, str(e)[:120], flush=True); time.sleep(30); rm.unload()
            else: raise RuntimeError('tokens failed ' + label)
            pin = sum((c.get('prompt_eval_count') or (c.get('usage') or {}).get('input_tokens') or 0) for c in calls)
            pout = sum((c.get('eval_count') or (c.get('usage') or {}).get('output_tokens') or 0) for c in calls)
            rec.append(dict(image=name, status=status, calls=len(calls), input_tokens=pin, output_tokens=pout, seconds=sec))
        ps = rm.get('/api/ps').get('models', [])
        show = _post('/api/show', dict(model=model)); params = (show.get('model_info') or {}).get('general.parameter_count')
        tin = float(np.mean([r['input_tokens'] for r in rec])); tout = float(np.mean([r['output_tokens'] for r in rec]))
        out[label] = dict(model=model, images=len(rec), calls_per_image=float(np.mean([r['calls'] for r in rec])), input_tokens=tin, output_tokens=tout,
                          seconds_mean=float(np.mean([r['seconds'] for r in rec])), seconds_median=float(np.median([r['seconds'] for r in rec])),
                          parameters=params, approx_TFLOPs=(2 * params * (tin + tout) / 1e12) if params else None,
                          loaded_size_GB=[m.get('size') / 1e9 for m in ps], loaded_vram_GB=[m.get('size_vram') / 1e9 for m in ps], records=rec)
        print(label, {k: v for k, v in out[label].items() if k != 'records'}, flush=True)
        part_file.write_text(json.dumps(out))
    rm.unload()
    save('R2_compute_ollama', dict(label=TAG + ', second round', note='Apple MacBook Pro, 64 GB, Ollama 0.40.18, models warm; approximate FLOPs = 2 x parameters x processed tokens (language model only).', systems=out))

def detector_flops():
    import torch, transformers
    from torch.utils.flop_counter import FlopCounterMode
    from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection
    name = rm.seeded(gd.list_ids('final'), 1)[0]; out = {}
    for model in ('IDEA-Research/grounding-dino-tiny', 'google/owlv2-base-patch16-ensemble', LLMDET):
        p = rm.local_weights(model); proc = AutoProcessor.from_pretrained(p, local_files_only=True); net = AutoModelForZeroShotObjectDetection.from_pretrained(p, local_files_only=True).eval()
        with Image.open(image_path(name)) as src: im = src.convert('RGB')
        text = [['worker without hard hat']] if model.startswith('google/') else 'worker without hard hat.'
        data = proc(images=im, text=text, return_tensors='pt')
        with torch.inference_mode(), FlopCounterMode(display=False) as fc: net(**data)
        out[model] = dict(parameters=int(sum(x.numel() for x in net.parameters())), GFLOPs_per_phrase=fc.get_total_flops() / 1e9)
        print(model, out[model], flush=True)
    save('R2_compute_detectors', dict(label=TAG + ', second round', runtime=f'torch {torch.__version__} / transformers {transformers.__version__}', image=name, systems=out))

def main():
    a = sys.argv[1:]
    if a[0] == 'prepare_pictor': prepare_pictor()
    elif a[0] == 'job': job_child(a[1], a[2], a[3], '--detector-queue' in a)
    elif a[0] == 'part': run_part(a[1], a[2], a[3], '--detector-queue' in a)
    elif a[0] == 'c1_full':
        m = a[1]
        for part in ('calibration', 'development', 'final'):
            if part == 'final': __import__('revision_model_scores').freeze('C1', m)
            run_part('C1', m, part)
        eval_c1(m)
    elif a[0] == 'c2_full':
        m = a[1]
        run_part('C2', m, 'calibration', True); __import__('revision_model_scores').freeze('C2', m)
        run_part('C2', m, 'final', True); eval_c2(m)
    elif a[0] == 'tokens': tokens()
    elif a[0] == 'detector_flops': detector_flops()
    else: raise SystemExit('unknown command')

if __name__ == '__main__': main()
