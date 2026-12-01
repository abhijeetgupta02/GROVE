"""Local revision jobs. Inputs and outputs are keyed by a configuration and model digest."""
import base64, collections, fcntl, functools, hashlib, http.client, math, time
from revision_images import *
from revision_metrics import *
import requests
from PIL import Image
MODELS=['gemma4:31b','qwen3.5:27b','d3:27b']
DETECTORS=['IDEA-Research/grounding-dino-tiny','google/owlv2-base-patch16-ensemble']
def safe(s):return s.replace(':','_').replace('/','_')
def post(path,body):
    r=requests.post('http://127.0.0.1:11436'+path,json=body,timeout=(10,600))
    if not r.ok:
        try: detail=str(r.json().get('error',''))[:250]
        except ValueError: detail=r.reason
        raise RuntimeError(f'Local Ollama {path} HTTP {r.status_code}: {detail}')
    return r.json()
def get(path):
    r=requests.get('http://127.0.0.1:11436'+path,timeout=10);r.raise_for_status();return r.json()
def unload():
    for m in get('/api/ps').get('models',[]):post('/api/generate',dict(model=m['name'],keep_alive=0,stream=False))
    for _ in range(60):
        if not get('/api/ps').get('models'):return
        time.sleep(1)
    raise RuntimeError('Model unload timed out')
def digest(model):
    if model in DETECTORS or model.startswith('constructelligence/'):
        p=local_weights(model);return p.name
    return next(m['digest'] for m in get('/api/tags')['models'] if m['name']==model)
def local_weights(model):
    p=ROOT/'private/hf/hub'/('models--'+model.replace('/','--'))
    commit=(p/'refs/main').read_text().strip();return p/'snapshots'/commit
def seeded(ids,n):
    return list(np.random.RandomState(gc.SEED).choice(sorted(ids),n,replace=False))
def select_ids(job,part,model):
    if part=='pilot':return seeded(gd.list_ids('calibration'),10)
    if part=='development':return gd.g203()['names']
    ids=gd.list_ids(part)
    if job=='C0':return seeded(ids,100)
    if job=='C4':return [i for i,y in zip(ids,gd.Ycs(ids).any(1)) if y]
    return ids
def examples():
    ids=gd.list_ids('calibration');Y=gd.Ycs(ids);rng=np.random.RandomState(gc.SEED);examples=[]
    for mask in [Y[:,0]&~Y[:,1],Y[:,1]&~Y[:,0],~Y.any(1)]:
        name=str(rng.choice(np.array(ids)[mask]));boxes=gd.cs_boxes(name);rules=gd.meta()[name]['rules'];out={}
        for j,k in enumerate(CATS):
            relevant=[v for key,v in rules.items() if key in (('2','3') if j==0 else ('1',)) and v]
            out[k]=dict(present=bool(relevant),evidence=' '.join(str(v['reason'] or '') for v in relevant),bbox=[round(v) for v in boxes[k][0]] if boxes[k] else [])
        examples.append((name,out))
    return examples
def config(job,model,part):
    kind='device' if model in DETECTORS or job=='C6' else 'ollama'
    ordered=list(gc.SETS['h']['questions'].items())
    if job=='C5rev':ordered=ordered[::-1]
    if job=='C5shuffle':
        perm=np.random.RandomState(gc.SEED).permutation(len(ordered));ordered=[ordered[t] for t in perm]
    full=job=='C1full';short=gc.CATS3 if part=='development' else CATS
    qs=ordered if full or model=='d3:27b' else [(k,read('freeze/set_m.json')['questions'][k]) for k in short]
    return dict(version=1,job=job,model=model,part=part,model_digest=digest(model),runtime=get('/api/version')['version'] if kind=='ollama' else ('ONNX Runtime '+__import__('onnxruntime').__version__ if job=='C6' else 'torch 2.6.0 / transformers 4.45.2'),seed=gc.SEED,state=gc.SETS['h']['state'],questions=qs,single_pass=gc.SP_PROMPT,sp_options=gc.SP_OPTIONS,sp_schema=gc.SP_SCHEMA,sp_ladder=gc.SP_PREDICT_LADDER,token_options={'temperature':0,'num_predict':1,'seed':gc.SEED},token_suffix='Answer yes or no.',top_logprobs=20,on_invalid='no category decision; report completion',phrases={k:gc.FIXED_PHRASES[k] for k in CATS},examples=examples() if job=='C3' else [],coord_prompt='Use bounding boxes as integer coordinates from 0 to 1000 relative to image width and height.' if job=='C4' else None,encoding='Pillow 13 quality 95; verified against archived SHA-256',ids=select_ids(job,part,model))
def bhash(cfg):return hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()
def validate_logprobs(r):
    entries=r.get('logprobs') or r.get('message',{}).get('logprobs') or []
    if isinstance(entries,dict):entries=entries.get('content',[])
    top=entries[0].get('top_logprobs',[]) if entries else []
    if not top:return None,[]
    vals=collections.defaultdict(float)
    for t in top:
        token=t['token'].strip().casefold()
        if token in ('yes','no'):vals[token]+=math.exp(t['logprob'])
    den=vals['yes']+vals['no']
    return (vals['yes']/den if den>0 else None),top
def tiny(model):
    r=post('/api/chat',dict(model=model,stream=False,think=False,logprobs=True,top_logprobs=20,options={'temperature':0,'num_predict':1,'seed':gc.SEED},messages=[{'role':'user','content':'Is one plus one two? Answer yes or no.'+('\n/nothink' if model.startswith('qwen') else '')}]))
    score,top=validate_logprobs(r);info=dict(version=get('/api/version')['version'],model=model,returned=len(top),score=score,done_reason=r.get('done_reason'))
    (ROOT/'logs'/('logprobs_'+safe(model)+'.json')).write_text(json.dumps(info,indent=2))
    if not top:raise RuntimeError('Ollama returned no token log probabilities')
def as64(n):return base64.b64encode(image_path(n).read_bytes()).decode()
def execute(cfg,name,det=None):
    job=cfg['job'];model=cfg['model'];part=cfg['part']
    if det:return det(name)
    img=as64(name);suffix='\n/nothink' if model.startswith('qwen') else ''
    if job in ('C1','C1full'):
        scores={};tokens={};statuses={}
        for k,q in cfg['questions']:
            msg=cfg['state']+'\n'+q+'\n'+cfg['token_suffix']+suffix
            r=post('/api/chat',dict(model=model,messages=[dict(role='user',images=[img],content=msg)],stream=False,keep_alive='15m',think=False,logprobs=True,top_logprobs=20,options=cfg['token_options']))
            score,top=validate_logprobs(r);scores[k]=score;tokens[k]=top;statuses[k]='valid' if score is not None else 'parse_failure'
        return ('valid' if all(v=='valid' for v in statuses.values()) else 'parse_failure'),dict(probs=scores,token_alternatives=tokens,category_status=statuses)
    if model=='d3:27b':
        qs={k:{'type':'noul','instructions':q} for k,q in cfg['questions']}
        r=post('/v1/systemone',{'model':model,'state':cfg['state'],'images':[img],'keep_alive':'15m','questions':qs})
        probs={k:(r.get('answers',{}).get(k) or {}).get('noul') for k in qs}
        return ('valid' if all(st.gcl._num(v) for v in probs.values()) else 'parse_failure'),dict(probs=probs,usage=r.get('usage'),loaded_context=[m.get('context_length') for m in get('/api/ps').get('models',[])])
    with Image.open(image_path(name)) as im:W,H=im.size
    prompt=cfg.get('target_prompt',cfg['single_pass']).format(W=W,H=H)
    messages=[]
    for n,answer in cfg['examples']:
        messages.extend([dict(role='user',content=cfg['demonstration_prompt'],images=[as64(n)]),dict(role='assistant',content=json.dumps(answer))])
    messages.append(dict(role='user',content=prompt+suffix,images=[img]))
    for limit in cfg['sp_ladder']:
        r=post('/api/chat',dict(model=model,messages=messages,format=cfg['sp_schema'],stream=False,keep_alive='15m',think=False,options={**cfg['sp_options'],'num_predict':limit}))
        if r.get('done_reason')!='length':break
    if r.get('done_reason')=='length':return 'cut_off',{}
    try:p=json.loads(r['message']['content'])
    except (ValueError,KeyError):return 'parse_failure',{}
    if not st.gcl._valid_sp(p):return 'parse_failure',{}
    return 'valid',{'parsed':p}
def detector(model):
    import torch
    from transformers import AutoProcessor,AutoModelForZeroShotObjectDetection
    p=local_weights(model);processor=AutoProcessor.from_pretrained(p,local_files_only=True);net=AutoModelForZeroShotObjectDetection.from_pretrained(p,local_files_only=True).eval()
    device='mps' if torch.backends.mps.is_available() else 'cpu';net.to(device)
    phrases=[v for k in CATS for v in gc.FIXED_PHRASES[k].values()]
    @torch.inference_mode()
    def infer(name):
        with Image.open(image_path(name)) as src:im=src.convert('RGB')
        W,H=im.size;best={}
        if model.startswith('google/'):
            data=processor(images=im,text=[phrases],return_tensors='pt').to(device)
            out=net(**data);prob=out.logits[0].float().sigmoid().cpu().numpy();box=out.pred_boxes[0].float().cpu().numpy()
            for j,phrase in enumerate(phrases):
                loc=int(np.argmax(prob[:,j]));x,y,w,h=box[loc];side=max(W,H);best[phrase]={'score':float(prob[loc,j]),'box':np.clip([(x-w/2)*side,(y-h/2)*side,(x+w/2)*side,(y+h/2)*side],[0,0,0,0],[W,H,W,H]).tolist()}
        else:
            # Separate fixed phrases; phrases do not compete for a text label.
            for phrase in phrases:
                data=processor(images=im,text=phrase+'.',return_tensors='pt').to(device);out=net(**data)
                # Raw max token confidence matches HF GroundingDINO box scoring.
                logits=out.logits[0].float().sigmoid().amax(-1);j=int(logits.argmax());score=float(logits[j]);x,y,w,h=out.pred_boxes[0,j].float().cpu().numpy()
                best[phrase]=dict(score=score,box=np.clip([(x-w/2)*W,(y-h/2)*H,(x+w/2)*W,(y+h/2)*H],[0,0,0,0],[W,H,W,H]).tolist())
        return 'valid',dict(phrases=best,device=device)
    return infer
def path_for(job,model,part):return ROOT/'runs'/f'{job}_{safe(model)}_{part}.jsonl'
def read_records(path,h):
    return st.gcl.read_job(str(path),h)[0] if path.exists() else {}
def job_run(job,model,part):
    cfg=config(job,model,part)
    if job=='C3':
        cfg['demonstration_prompt']='Example. Judge the two dataset-labeled categories, Fall and protective equipment.'
    if job=='C4':
        original='integer pixel coordinates of the violation'
        assert original in cfg['single_pass']
        cfg['target_prompt']=cfg['single_pass'].replace(original,'integer coordinates of the violation on a 0 to 1000 grid relative to image width and height')
    if job=='C6':
        cfg['detector_scoring']={'classes':['no-hardhat','no-safety vest'],'assignment':'highest scoring class per anchor','no_selected_anchor':0.0,'box_confidence_prefilter':None,'resize':'publisher letterbox 640; bilinear RGB; pad 114'}
    if model in MODELS:cfg['ollama_build']='Official darwin tgz 015261f434d31d7f0781f8ba6b59cc8e1f70ecb562a4e6db44dfdd5e02f7e562'
    h=bhash(cfg);path=path_for(job,model,part)
    cp=path.with_suffix('.config.json')
    if cp.exists() and json.loads(cp.read_bytes())['config_hash']!=h:raise RuntimeError('Existing job configuration differs')
    if not cp.exists():cp.write_text(json.dumps(dict(config_hash=h,config=cfg),indent=2,default=json_default))
    lock=(ROOT/'private/model-job.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if part=='final' and job in ('C1','C2','C1full','C6'):
        freeze=ROOT/'results'/f'freeze_{job}_{safe(model)}.json'
        if not freeze.exists():raise RuntimeError('Calibration freeze missing')
    t0=time.perf_counter();det=None
    try:
        unload()
        if job=='C1' and part=='pilot':tiny(model)
        if job=='C2':det=detector(model)
        if job=='C6':
            from revision_additional_scores import equipment_detector
            det=equipment_detector(model)
        old=read_records(path,h);names=cfg['ids']
        if part=='pilot' and job=='C3' and set(names)&{n for n,_ in cfg['examples']}:raise RuntimeError('Pilot overlaps demonstration')
        if path.exists() and path.stat().st_size:
            with path.open('rb') as previous:
                previous.seek(-1,os.SEEK_END);terminated=previous.read(1)==b'\n'
            if not terminated:
                with path.open('ab') as record:record.write(b'\n')
        completed=len(old)
        with path.open('a',buffering=1) as f:
            for name in names:
                if name in old:continue
                start=time.perf_counter()
                try:status,out=execute(cfg,name,det)
                except Exception as err:
                    row=dict(image_name=name,key=name,config_hash=h,status='call_failure',terminal=False,error=str(err)[:350],seconds=time.perf_counter()-start)
                    f.write(json.dumps(row)+'\n');f.flush();raise
                row=dict(image_name=name,key=name,config_hash=h,status=status,terminal=True,output=out,seconds=time.perf_counter()-start)
                f.write(json.dumps(row,default=json_default)+'\n');f.flush()
                completed+=1
                if det is None and part!='pilot' and completed%(1 if job=='C1full' else int(os.environ.get('GROVE_UNLOAD_EVERY','8')))==0:unload()  # 25 Nov: MLX runner memory grows with every call; reload every image for C1full (16 calls), every 8 images otherwise, to keep memory low while the Mac is in use
                if part!='pilot' and (completed%50==0 or completed==len(names)):
                    print(time.strftime('%Y-%m-%d %H:%M:%S'),job,model,part,f'{completed}/{len(names)} images',flush=True)
    finally:
        if not det:unload()
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
    result=read_records(path,h)
    if part=='pilot':
        sec=sum(v['seconds'] for v in result.values())/len(result)
        save(f'pilot_{job}_{safe(model)}',dict(job=job,model=model,mean_seconds=sec,n=len(result),valid=sum(v['status']=='valid' for v in result.values()),statuses=dict(collections.Counter(v['status'] for v in result.values())),digest=cfg['model_digest'],runtime=cfg['runtime']))
    print(job,model,part,len(result),f'{time.perf_counter()-t0:.1f}s',flush=True)
if __name__=='__main__':job_run(*sys.argv[1:4])

