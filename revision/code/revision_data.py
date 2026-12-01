"""Read frozen evidence, write only new analyses under the revision directory."""
import os, sys, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'source/GROVE'
INPUT = ROOT / 'private/input'
PACKET = SOURCE / '06_pc_packet/GROVE_PC_complete_2026-11-10/GROVE_PC/packet'
os.environ['GROVE_ROOT'] = str(INPUT)
sys.path.insert(0, str(PACKET/'code/reference_mac'))
import grove_common as gc, grove_data as gd, grove_stages as st, grove_score as gs
gd.DCS = str(SOURCE/'04_data/constructionsite10k')
gd.D203 = str(INPUT/'packet/data/grove203')
CATS = gc.CATS2
TAG = 'post hoc (revision, Mac)'
def read(file):
    return json.loads((INPUT/file).read_bytes())
def json_default(x):
    if isinstance(x, np.ndarray): return x.tolist()
    if isinstance(x, np.generic): return x.item()
    raise TypeError(type(x).__name__)
def save(name, obj):
    path = ROOT/'results'/f'{name}.json'
    gc.write_text(str(path),json.dumps(obj, indent=2, default=json_default, allow_nan=False)+'\n')
def report(name, content):
    gc.write_text(str(ROOT/'reports'/f'{name}.md'),content.rstrip()+'\n')
def cohort(part):
    final=part=='final'
    ids=gd.list_ids(part)
    q,v,_=st.load_q('e50' if final else 'e40','d3:27b','h',ids)
    m,vm,_=st.load_q('e51' if final else 'e41','d3:27b','m',ids)
    sp,vsp,_,_,_,_=st.load_sp('e52' if final else 'e43','gemma4:31b',ids,CATS)
    scores={'GROVE':np.stack([gc.f_fall(q),gc.f_ppe(q)],1),'main_question':st.mq_S(m,CATS)}
    pred={k:gs.ge(S,st.final_th(k)) for k,S in scores.items()}
    pred['single_pass']=sp
    return dict(ids=ids,Y=gd.Ycs(ids),groups=gd.cs_groups(ids),q=q,scores=scores,pred=pred,valid=[v,vm,vsp])

