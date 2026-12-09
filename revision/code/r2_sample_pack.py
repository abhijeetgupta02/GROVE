"""Private review pack for the stratified error sample: annotated images, a PDF contact sheet and an Excel coding sheet."""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_metrics import ROOT, CATS, gd, st, read
from revision_images import image_path
from PIL import Image, ImageDraw, ImageFont

OUT = ROOT / 'private' / 'R2_error_sample'
rows = list(csv.DictReader((OUT / 'R2_error_sample.csv').open()))
tax = json.loads((OUT / 'R2_taxonomy.json').read_text())
items = {(v['image'], v['category']): v for v in read('results/e53_grounding_predictions.json')['items']}
NICE = {'Fall_Hazard': 'Fall', 'PPE_Violation': 'Protective equipment'}
(OUT / 'images').mkdir(exist_ok=True)
try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
except Exception: font = ImageFont.load_default()
pages = []
for k, r in enumerate(rows, 1):
    n, c = r['image'], r['category']
    with Image.open(image_path(n)) as src: im = src.convert('RGB')
    d = ImageDraw.Draw(im)
    for b in gd.cs_boxes(n)[c]: d.rectangle(b, outline=(0, 200, 0), width=5)
    v = items.get((n, c))
    if v and v['boxes']: d.rectangle(v['boxes'][0], outline=(230, 0, 200), width=5)
    im.thumbnail((1400, 1000))
    canvas = Image.new('RGB', (1400, im.height + 150), 'white'); canvas.paste(im, (0, 150))
    t = ImageDraw.Draw(canvas)
    t.text((10, 8), f"#{k}  image {n}  |  {NICE[c]}  |  GROVE {r['error']}  |  illumination: {r['illumination']}  |  distance: {r['camera_distance']}", fill='black', font=font)
    t.text((10, 44), f"GROVE score {float(r['GROVE_score']):.3f}.  Dataset reason: {r['dataset_reason'][:150] or 'none recorded'}", fill='black', font=font)
    t.text((10, 80), 'Green = dataset box for this category.  Magenta = GROVE evidence box (false alarms only have magenta).', fill=(90, 90, 90), font=font)
    canvas.save(OUT / 'images' / f'{k:03d}_{n}_{c}.jpg', quality=85); pages.append(canvas)
pages[0].save(OUT / 'R2_error_sample_contact_sheet.pdf', save_all=True, append_images=pages[1:], resolution=100)

from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, Alignment
wb = Workbook(); ws = wb.active; ws.title = 'Coding'
head = ['#', 'image', 'category', 'GROVE error', 'illumination', 'camera distance', 'GROVE score', 'dataset reason', 'main code', 'second code (optional)', 'note']
ws.append(head)
for k, r in enumerate(rows, 1):
    ws.append([k, r['image'], NICE[r['category']], r['error'], r['illumination'], r['camera_distance'], round(float(r['GROVE_score']), 3), r['dataset_reason'], '', '', ''])
for c in ws[1]: c.font = Font(bold=True)
dv = DataValidation(type='list', formula1='"' + ','.join(tax) + '"', allow_blank=True); ws.add_data_validation(dv)
dv.add(f'I2:J{len(rows) + 1}')
for col, w in zip('ABCDEFGHIJK', (5, 10, 20, 12, 16, 15, 11, 50, 11, 11, 40)): ws.column_dimensions[col].width = w
t = wb.create_sheet('Codes'); t.append(['Code', 'Meaning', 'Use for'])
use = {'L1': 'false alarms', 'L2': 'both', 'M1': 'false alarms', 'M2': 'false alarms', 'M3': 'misses', 'V1': 'both (second code)', 'V2': 'both (second code)', 'V3': 'both (second code)', 'U': 'both'}
for k, v in tax.items(): t.append([k, v, use[k]])
for c in t[1]: c.font = Font(bold=True)
t.column_dimensions['B'].width = 100; t.column_dimensions['C'].width = 22
h = wb.create_sheet('How to code')
for line in ['Open R2_error_sample_contact_sheet.pdf. Each page is one row of the Coding sheet (same number).',
             'Pick ONE main code that explains the error best. L codes = the dataset label; M codes = the model; U = cannot tell.',
             'Optionally add a second code for the viewing condition (V1 small or distant, V2 occlusion, V3 night or glare).',
             'False alarm: GROVE reported the category but the dataset has no violation for it. Miss: the dataset has a violation that GROVE did not report.',
             'These images come from ConstructionSite10k (MOCS licence) and must stay private.']:
    h.append([line])
h.column_dimensions['A'].width = 140
wb.save(OUT / 'R2_error_sample_coding.xlsx')
print('pack', len(rows), OUT)
