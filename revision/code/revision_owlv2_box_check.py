"""Check C2 square padding from saved final predictions. Run in the revision venv."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pyarrow.parquet as pq
from PIL import Image, ImageDraw, ImageFont

from revision_model_scores import boxes_metrics, scores
from revision_saved_controls import SEED, box_counts, box_scores, journal, load
from revision_metrics import CATS, ROOT, TAG, band, cohort, gd, gs, intervals, st
from revision_data import json_default, read
from revision_images import image_path
from revision_models import local_weights, safe

OWL = 'google/owlv2-base-patch16-ensemble'
DINO = 'IDEA-Research/grounding-dino-tiny'
PRIVATE = ROOT / 'private/C2_owlv2_box_check'
EXTRA = 'OWLv2 hypothetical extra stretch'
OUTPUT = ROOT / 'results/C2_owlv2_boxfix.json'


def source_check():
    def function(text):
        nodes = ast.parse(text).body
        return ast.dump(next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == 'detector'))
    with ZipFile(ROOT / 'GROVE_revision_results.zip') as z:
        archived = function(z.read('code/revision_models.py'))
    assert archived == function((ROOT / 'code/revision_models.py').read_text())
    return sha256(archived.encode()).hexdigest()


def parquet_sizes(ids):
    wanted = set(ids)
    sizes = {}
    for path in gd.parquet_files():
        for batch in pq.ParquetFile(path).iter_batches(columns=['image_id', 'image'], batch_size=16):
            for i, n in enumerate(batch.column(0).to_pylist()):
                n = str(n)
                if n not in wanted:
                    continue
                assert n not in sizes
                image = batch.column(1)[i].as_py()
                with Image.open(BytesIO(image['bytes'])) as src:
                    sizes[n] = src.size
                meta = gd.meta()[n]
                assert sizes[n] == (meta['W'], meta['H'])
                with Image.open(image_path(n)) as src:
                    assert sizes[n] == src.size
    assert set(sizes) == wanted
    return sizes


def audit_detector(model, ids, sizes, y, groups):
    stem = 'C2_' + safe(model)
    rows = journal(stem, 'final')
    cfg = json.loads((ROOT / 'runs' / (stem + '_final.config.json')).read_bytes())['config']
    assert cfg['model_digest'] == local_weights(model).name
    S, top, status = scores('C2', model, 'final')
    saved = load(stem)
    threshold = load('freeze_' + stem)['calibration_thresholds']
    assert threshold == saved['thresholds']['calibration_thresholds'] and status == {'valid': len(ids)}
    flags = gs.ge(S, threshold)
    ident = intervals(flags, y, groups)['F1']
    assert ident == saved['metrics']['F1']
    selected = {(n, c): top[n, c] for i,n in enumerate(ids) for j,c in enumerate(CATS) if flags[i,j]}
    counts = Counter()
    for n, row in zip(ids, rows):
        assert row['key'] == n
        w,h = sizes[n]
        side, short = np.float32(max(w,h)), np.float32(min(w,h))
        for entry in row['output']['phrases'].values():
            b = entry['box']
            assert 0 <= b[0] <= b[2] <= w and 0 <= b[1] <= b[3] <= h
            counts['in_bounds_phrase_boxes'] += 1
            for v, dim in zip(b, (w,h,w,h)):
                if dim == short < side and 0 < v < short:
                    value = np.float32(v)
                    counts['interior_short_axis_coordinates'] += 1
                    counts['roundtrip_square_side'] += int(value / side * side == value)
                    counts['roundtrip_short_side'] += int(value / short * short == value)
    expected = 'roundtrip_square_side' if model == OWL else 'roundtrip_short_side'
    assert counts[expected] == counts['interior_short_axis_coordinates']
    return selected, dict(runtime=cfg['runtime'], checkpoint=cfg['model_digest'], thresholds=threshold,
                          identification_micro_F1=ident, **counts)


def extra_stretch(box, size):
    w,h = size
    limits = np.array([w,h,w,h])
    return np.clip(np.asarray(box) * max(w,h) / limits, 0, limits).tolist()


def illustrative_cases(ids, truth, owl, sizes):
    order = np.random.RandomState(SEED).permutation(sorted(ids)).tolist()
    cells = [(orientation, cat) for orientation in ('landscape','portrait') for cat in CATS]
    chosen, used = [], set()
    while len(chosen) < 10:
        before = len(chosen)
        for orientation,cat in cells:
            for n in order:
                w,h = sizes[n]
                if n not in used and (w>h if orientation=='landscape' else h>w) and (n,cat) in truth and (n,cat) in owl:
                    chosen.append((n,cat))
                    used.add(n)
                    break
            if len(chosen)==10:
                break
        assert len(chosen)>before
    return chosen


def verify_processors(examples, sizes):
    import torch
    import transformers
    from transformers import AutoImageProcessor
    from transformers.models.owlv2.modeling_owlv2 import Owlv2ObjectDetectionOutput
    assert transformers.__version__ == '4.45.2'
    owl, dino = [AutoImageProcessor.from_pretrained(local_weights(m), local_files_only=True) for m in (OWL,DINO)]
    assert owl.do_pad and owl.size == {'height':960,'width':960}
    raw = Owlv2ObjectDetectionOutput(logits=torch.tensor([[[1.]]]), pred_boxes=torch.tensor([[[.5,.375,.25,.25]]]))
    for n,_ in examples:
        w,h = sizes[n]
        # The pinned OWLv2 postprocessor takes max(H,W) internally.
        scaled = owl.post_process_object_detection(raw, threshold=0., target_sizes=torch.tensor([[h,w]]))[0]['boxes']
        torch.testing.assert_close(scaled,torch.tensor([[.375,.25,.625,.5]])*max(h,w),rtol=0,atol=0)
        with Image.open(image_path(n)) as img:
            inputs = dino(images=img.convert('RGB'),return_tensors='np')
        mask = inputs['pixel_mask'][0]
        assert mask.all() and tuple(mask.shape) == tuple(inputs['pixel_values'].shape[-2:])
        rh,rw = mask.shape
        assert abs(rh/h-rw/w) <= 1.01/min(h,w)
    return dict(transformers=transformers.__version__, OWLv2_reference_checks=len(examples),
                GroundingDINO_single_image_masks_all_valid=len(examples))


def panels(chosen, sizes, methods, truth):
    PRIVATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    fontdir = Path('/System/Library/Fonts/Supplemental')
    header = ImageFont.truetype(str(fontdir/'Arial Bold.ttf'), 24)
    font = ImageFont.truetype(str(fontdir/'Arial.ttf'), 19)
    manifest = []
    for n,c in chosen:
        k = (n,c)
        w,h = sizes[n]
        with Image.open(image_path(n)) as im:
            photo = im.convert('RGB')
        photo.thumbnail((780,600),Image.Resampling.LANCZOS)
        pw,ph = photo.size
        tw,th = max(520,pw+24),ph+79
        sheet = Image.new('RGB',(2*tw,2*th+55),'#f3f4f2')
        draw = ImageDraw.Draw(sheet)
        draw.text((12,12),f'{n}    {c}    |    Original {w} × {h} px',font=header,fill='#15261c')
        parts = [('Dataset reference',truth[k],'#57f985'),('OWLv2 • saved pixel coordinates',methods[OWL][k],'#ffd43b'),
                 ('OWLv2 • hypothetical extra stretch',methods[EXTRA][k],'#ff70be'),
                 ('GroundingDINO • saved pixel coordinates',methods[DINO].get(k,[]),'#59d7ff')]
        for j,(title,boxes,color) in enumerate(parts):
            x = (j%2)*tw
            y = 55 + (j//2)*th
            ox,oy = x+(tw-pw)//2,y+38
            draw.text((x+12,y+4),title,font=header,fill='#17251e')
            sheet.paste(photo,(ox,oy))
            for box in boxes:
                pts = [ox + min(pw-1,max(0,round(v/w*pw))) if i%2==0 else oy+min(ph-1,max(0,round(v/h*ph))) for i,v in enumerate(box)]
                draw.rectangle(pts,outline='black',width=5)
                draw.rectangle(pts,outline=color,width=3)
            if not j:
                detail = f'{len(boxes)} same-category reference box' + ('es' if len(boxes)!=1 else '')
            elif boxes:
                detail = f'Maximum same-category IoU  {gs.iou_matrix(boxes,truth[k]).max():.3f}'
            else:
                detail = 'No category report at its calibration threshold'
            draw.text((x+12,oy+ph+7),detail,font=font,fill='#33443b')
        name = f'{len(manifest)+1:02d}_{n}_{c}.png'
        sheet.save(PRIVATE/name)
        with Image.open(PRIVATE/name) as verified:
            assert verified.size == sheet.size
            verified.verify()
        manifest.append({'image_id':n,'category':c,'original_size':[w,h],'filename':name,
                         'reference':truth[k],'saved_OWLv2':methods[OWL][k],'extra_stretch':methods[EXTRA][k],
                         'GroundingDINO':methods[DINO].get(k,[])})
    (PRIVATE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main(write):
    final = cohort('final')
    ids,y,groups = (final[k] for k in ('ids','Y','groups'))
    sizes = parquet_sizes(ids)
    truth = st.true_cs(ids)
    methods = {'GROVE': {(r['image'],r['category']):r['boxes'][:1] for r in read('results/e53_grounding_predictions.json')['items']}}
    evidence = {}
    for model in (OWL,DINO):
        methods[model],evidence[model] = audit_detector(model,ids,sizes,y,groups)
    methods[EXTRA] = {key:[extra_stretch(box[0],sizes[key[0]])] for key,box in methods[OWL].items()}
    scores_by_cut = {}
    prior = load('C2_geometry_C3_paired_C6_sensitivity')['C2']['boxes']
    for cut in (.5,.3):
        out, distributions = {}, {}
        for m,p in methods.items():
            counts = box_counts(ids,p,truth,cut)
            f = box_scores(counts,groups)
            distributions[m] = f
            out[m] = dict(zip(('matched','predicted','reference'),counts.sum(0).tolist()))
            out[m]['F1'] = band(f[0],f[1:])
        for m,f in distributions.items():
            delta = distributions['GROVE']-f
            out[m]['GROVE_minus'] = band(delta[0],delta[1:])
            if m != EXTRA:
                base = prior[str(cut)][safe(m)]
                assert out[m]['F1'] == base['F1'] and out[m]['GROVE_minus'] == base['GROVE_minus']
        scores_by_cut[str(cut)] = out
    for model in (OWL,DINO):
        reproduced = boxes_metrics(ids,methods[model],truth,groups)
        assert reproduced == load('C2_'+safe(model))['grounding']
    chosen = illustrative_cases(ids,truth,methods[OWL],sizes)
    # Upper bound on possible IoU from areas alone, regardless of box position.
    comparable = [k for k in methods[OWL] if k in truth]
    def area(b): return (b[2]-b[0])*(b[3]-b[1])
    too_small = sum(area(methods[OWL][k][0]) < .5*min(map(area,truth[k])) for k in comparable)
    result = dict(label=TAG, model=OWL, conclusion='Previously reported coordinates and results verified.',
                  correction_applied=False, target_sizes_argument=None, normalized_xyxy_scale='[S,S,S,S], S=max(W,H); clip to [W,H,W,H]',
                  archived_and_current_detector_ast_sha256=source_check(), parquet_vs_input_and_metadata_size_matches=len(sizes),
                  non_square=sum(w!=h for w,h in sizes.values()), images=len(ids), near_copy_groups=len(set(groups)),
                  draws=4000,seed=SEED,interval='Paired by near-copy group, 95% percentile.',
                  selection='Highest-scoring fixed phrase within a category, retained when its score reaches the original calibration threshold.',
                  matching='One-to-one within image and category at each IoU cutoff.',
                  models=evidence,processor_checks=verify_processors(chosen,sizes),results=scores_by_cut,
                  size_diagnostic={'reported_image_categories_with_reference':len(comparable),
                                   'predicted_area_below_half_of_smallest_reference_area':too_small},
                  visual_check={'directory':'private/C2_owlv2_box_check/', 'images':len(chosen),
                                'sample':'Seeded shuffled IDs, cycled through orientation and category, distinct nonsquare final images with a reference and a thresholded OWLv2 prediction; selected without IoU.'},
                  extra_stretch_status='Diagnostic only. The saved coordinates already use square-side scaling.')
    if write:
        panels(chosen,sizes,methods,truth)
        OUTPUT.write_text(json.dumps(result,indent=2,default=json_default,allow_nan=False)+'\n')
    print(json.dumps(result,indent=2,default=json_default,allow_nan=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Save the private panels and aggregate JSON in the revision directory.')
    main(parser.parse_args().write)
