from revision_model_scores import *
PPE='constructelligence/construction-site-safety-hazards'
def equipment_detector(model):
    import onnxruntime as ort
    w=local_weights(model);cfg=json.loads((w/'config.json').read_bytes());opt=ort.SessionOptions();opt.intra_op_num_threads=4
    sess=ort.InferenceSession(str(w/cfg['onnx']),sess_options=opt,providers=['CPUExecutionProvider'])
    classes=[cfg['classes'].index(k) for k in ('no-hardhat','no-safety vest')]
    sz=cfg['imgsz']
    def infer(n):
        with Image.open(image_path(n)) as src:
            im=src.convert('RGB');scale=sz/max(im.size);nw,nh=round(im.width*scale),round(im.height*scale)
            canvas=Image.new('RGB',(sz,sz),(114,114,114));canvas.paste(im.resize((nw,nh),Image.Resampling.BILINEAR),((sz-nw)//2,(sz-nh)//2))
        x=np.asarray(canvas,dtype=np.float32).transpose(2,0,1)[None]/255.
        out=sess.run(None,{sess.get_inputs()[0].name:x})[0][0,4:]
        predicted_class=out.argmax(axis=0)
        scores=[float(out[c,predicted_class==c].max(initial=0.0)) for c in classes]
        return 'valid',dict(score=max(scores),missing_hard_hat=scores[0],missing_vest=scores[1])
    return infer
def ppe_freeze():
    ids,R=records('C6',PPE,'calibration');th=gs.fit(np.array([[r['output']['score']] for r in R]),gd.Ycs(ids)[:,[1]])
    name='freeze_C6_'+safe(PPE)
    payload=dict(threshold=float(th[0]),calibration_images=len(ids),calibration_hash=R[0]['config_hash'])
    target=ROOT/'results'/(name+'.json')
    if target.exists():
        if json.loads(target.read_bytes())!=payload:raise RuntimeError('C6 freeze conflict')
    else:save(name,payload)
def ppe_score():
    th=json.loads((ROOT/'results'/('freeze_C6_'+safe(PPE)+'.json')).read_bytes())['threshold']
    ids,R=records('C6',PPE,'final');d=cohort('final');assert ids==d['ids'];P=np.array([r['output']['score']>=th for r in R]);Y=d['Y'][:,1];ref=d['pred']['GROVE'][:,1]
    pi=gs.fixed(P[:,None],Y[:,None]);rpi=gs.fixed(ref[:,None],Y[:,None]);W=weights(d['groups']);A=W@pi[:,0];B=W@rpi[:,0];D=gs.micro_f1_rows(A)-gs.micro_f1_rows(B)
    summary=gs.summary(pi,Y[:,None],['Equipment']);t=pi[:,0].sum(0);valid=Y.sum();res=dict(label=TAG,images=len(ids),threshold=th,summary=summary,F1=gs.boot_ci(pi,d['groups']),precision=band(gs.prec(t),A[:,0]/(A[:,0]+A[:,1])),recall=band(gs.rec(t),A[:,0]/(A[:,0]+A[:,2])),difference_vs_GROVE=gs.boot_diff(pi,rpi,d['groups']))
    save('C6',res);report('C6',f"# Trained protective-equipment detector\n\n{TAG}. BuildVision v0.3 assigns each box the highest scoring class as in the publisher’s decoder. We take the largest score among boxes assigned missing hard hat or missing vest, or zero when neither class is present. The maximum is unchanged by class-wise suppression of lower-scoring boxes. We use raw scores before the publisher’s display cutoff so that calibration can choose the threshold. Its threshold of {th:.3f} was selected on equipment labels on 500 calibration images. On the final 1,000, equipment F1 was {fmt(res['F1'])}, precision {fmt(res['precision'])}, and recall {fmt(res['recall'])}. Detector minus GROVE equipment F1 was {fmt(res['difference_vs_GROVE'])}. Eye and glove violations lie outside this detector baseline's two selected classes.")
def c0():
    rows=[];out={}
    for model,part,exp,stn in [(MODELS[0],'final','e52','sp'),(MODELS[2],'calibration','e40','h')]:
        ids,R=records('C0',model,part);old=st.gcl.load_results(exp,model,stn,ids);valid=np.array([r['status']=='valid' and old[n]['status']=='valid' for n,r in zip(ids,R)]);W=weights(gd.cs_groups(ids));both=W@valid;diff=None
        if model==MODELS[0]:
            cats=gc.CATS3
            a=np.array([[bool(r['output']['parsed'][k]['present']) if r['status']=='valid' else False for k in cats] for r in R]);b=np.array([[old[n]['output']['parsed'][k]['present'] if old[n]['status']=='valid' else False for k in cats] for n in ids])
        else:
            cats=CATS;qs=list(gc.SETS['h']['questions'])
            a0=np.array([[r['output'].get('probs',{}).get(k,np.nan) for k in qs] for r in R],dtype=float);b0=np.array([[old[n]['output']['probs'][k] for k in qs] for n in ids])
            def decisions(v):
                q=dict(zip(qs,v.T));return gs.ge(np.stack([gc.f_fall(q),gc.f_ppe(q)],1),st.final_th('GROVE'))
            a=decisions(a0);b=decisions(b0);v=np.nan_to_num(np.abs(a0-b0).mean(1))*valid;diff=band(v.sum()/valid.sum(),W@v/both)
        same=(a==b);acc=(same.mean(1)*valid);exact=same.all(1)*valid
        av=band(acc.sum()/valid.sum(),W@acc/both);ex=band(exact.sum()/valid.sum(),W@exact/both)
        out[model]=dict(part=part,n=len(ids),both_valid=int(valid.sum()),agreement=av,all_categories_same=ex,mean_absolute_probability_difference=diff)
        rows.append([model,part,len(ids),int(valid.sum()),fmt(av),fmt(ex),fmt(diff) if diff else 'Binary answers'])
    save('C0',dict(label=TAG,systems=out))
    report('C0',f'# Mac and workstation agreement\n\n{TAG}. The seeded 100-image samples were compared on identical image bytes. Agreement is evaluated on paired valid answers. Gemma includes three original category decisions, and d3 uses the two target-category decision thresholds.\n\n'+lines_table(['Model','Set','Images','Paired valid','Category agreement','All categories agree','Mean absolute probability difference'],rows)+'\n\n'+grouped_note())
def c3():
    ids,R=records('C3',MODELS[0],'final');d=cohort('final');p=np.array([[r['status']=='valid' and r['output']['parsed'][k]['present'] for k in CATS] for r in R]);m=intervals(p,d['Y'],d['groups']);diff=intervals(p,d['Y'],d['groups'],d['pred']['single_pass']);demo=examples()
    save('C3',dict(label=TAG,examples=demo,metrics=m,difference_vs_single_pass=diff,valid=sum(r['status']=='valid' for r in R)))
    report('C3',f"# Few-shot single-pass Gemma\n\n{TAG}. Three calibration demonstrations used only the two categories supplied by the dataset. Example identifiers: {', '.join(n for n,a in demo)}. The final query retained the original three-category schema. Micro-F1 {fmt(m['F1'])}, Fall F1 {fmt(m['Fall F1'])}, equipment F1 {fmt(m['Equipment F1'])}, and false alarms per 100 {fmt(m['False alarms'])}. The F1 change from the original single-pass Gemma was {fmt(diff['F1'])}.")
def c4():
    gr=read('results/e53_grounding_predictions.json')['items'];res={};rows=[]
    for model in MODELS[:2]:
        ids,R=records('C4',model,'final');iset=set(ids);pred={};meta=gd.meta();g={(v['image'],v['category']):v['boxes'][:1] for v in gr if v['image'] in iset}
        for i,r in zip(ids,R):
            if r['status']!='valid':continue
            for c in CATS:
                v=r['output']['parsed'][c];b=v['bbox']
                if v['present'] and st.gcl._box(b,1000,1000):pred[(i,c)]=[[float(x)*meta[i]['W' if j%2==0 else 'H']/1000 for j,x in enumerate(b)]]
        gt=st.true_cs(ids);grp=gd.cs_groups(ids);m=boxes_metrics(ids,pred,gt,grp);base=boxes_metrics(ids,g,gt,grp);W=weights(grp);deltas={}
        for cut in (.5,.3):
            def counts(p):
                return np.array([[sum(len(gs.match_iou(gs.iou_matrix(p.get((n,c),[]),gt.get((n,c),[])),cut)) for c in CATS),sum(len(p.get((n,c),[]))+len(gt.get((n,c),[])) for c in CATS)] for n in ids])
            def values(p):
                a=W@counts(p);return 2*a[:,0]/np.maximum(a[:,1],1)
            k=str(cut);deltas[k]=band(m['F1_intervals'][k][0]-base['F1_intervals'][k][0],values(pred)-values(g))
        res[model]=dict(model=m,GROVE=base,delta=deltas);rows.append([model,fmt(m['F1_intervals']['0.5']),fmt(base['F1_intervals']['0.5']),fmt(deltas['0.5']),fmt(deltas['0.3'])])
    save('C4',dict(label=TAG,systems=res))
    report('C4',f'# Explicit 0–1000 coordinate prompts\n\n{TAG}. Restricted to the same 500 violation-positive final images for each system, so box F1 omits false boxes on violation-free images.\n\n'+lines_table(['System','Native box F1 at 0.5','GROVE box F1 at 0.5','Native minus GROVE at 0.5','Difference at 0.3'],rows))
def c5():
    dev=gd.g203();ids=dev['names'];y=dev['Y'](gc.CATS3);grp=dev['groups'];q=st.load_q('e12',MODELS[2],'h',ids)[0]
    th=np.array([.12,.32,.50])
    base=gs.ge(st.grove_S(q,gc.f_elec(q),gc.CATS3),th)
    orders={};decisions={};W=np.vstack([np.ones(len(ids)),weights(grp)])
    def changes(left,right):
        per_image=(left!=right).sum(1)
        rates=(W@per_image)/(len(gc.CATS3)*W.sum(1))
        return dict(count=int(per_image.sum()),fraction=band(rates[0],rates[1:]),total=int(base.size))
    for job in ['C5rev','C5shuffle']:
        names,R=records(job,MODELS[2],'development');assert ids==names
        data={k:np.array([r['output'].get('probs',{}).get(k,np.nan) for r in R],float) for k in q}
        p=gs.ge(st.grove_S(data,gc.f_elec(data),gc.CATS3),th)
        valid=[r for r in R if r['status']=='valid']
        contexts=sorted({v for r in valid for v in r['output']['loaded_context'] if v is not None})
        usage=[r['output']['usage']['input_tokens'] for r in valid if r['output'].get('usage',{}).get('input_tokens') is not None]
        records_all=gc.read_jsonl(str(path_for(job,MODELS[2],'development')))
        errors=[row.get('error','').lower() for row in records_all if row.get('status')=='call_failure']
        ctx_failures=sum('context' in err or ('tokens' in err and 'limit is' in err) for err in errors)
        upper_bound=len(valid)==len(R) and len(usage)==len(R) and contexts and max(usage)<min(contexts)
        decisions[job]=p
        orders[job]=dict(changes_from_workstation=changes(base,p),micro_f1=gs.boot_ci(gs.fixed(p,y),grp),
                         delta=gs.boot_diff(gs.fixed(p,y),gs.fixed(base,y),grp),runtime_context=contexts,
                         valid=len(valid),maximum_request_tokens=max(usage,default=None),context_errors=ctx_failures,all_request_totals_below_context=bool(upper_bound))
    delta=gs.boot_diff(gs.fixed(decisions['C5shuffle'],y),gs.fixed(decisions['C5rev'],y),grp)
    within=changes(decisions['C5rev'],decisions['C5shuffle'])
    save('C5',dict(orders=orders,same_Mac_decisions=within,same_Mac_shuffle_minus_reverse=delta))
    table=lines_table(['Order','Decisions changed / 609','Fraction changed','Micro-F1','Change from workstation','Loaded context','Maximum total input tokens','Context errors'],
                      [[k,v['changes_from_workstation']['count'],fmt(v['changes_from_workstation']['fraction']),fmt(v['micro_f1']),fmt(v['delta']),
                        str(v['runtime_context']),v['maximum_request_tokens'],v['context_errors']] for k,v in orders.items()])
    report('C5','# Development question order\n\nThe original-order reference used the workstation. Its model digest and runtime also differ from this Mac. The two new orders can be compared directly on the same Mac. The tagged d3 implementation retains the supplied order and constructs one independently scored prompt per question. The 16 questions do not share a conversational history. [Ollama 0.40.18 d3 implementation](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)\n\n'+table+f"\n\nOn the same Mac, reverse versus shuffle changed {within['count']} of {within['total']} category decisions, a fraction of {fmt(within['fraction'])}. Shuffled minus reversed micro-F1 was {fmt(delta)}. The Mac scorer checks each complete prompt against the loaded context, returns an error for an over-limit prompt, and sums the accepted prompt lengths. [Tagged context-limit check](https://github.com/ollama/ollama/blob/v0.40.18/mlxrunner/model/d3/score.go#L92-L116) "+('All request totals were smaller than the context, so even the largest individual prompt stayed below it. ' if all(v['all_request_totals_below_context'] for v in orders.values()) else 'A total sums 16 prompts and cannot by itself identify a prompt exactly at the limit. ')+""+grouped_note())

if __name__=='__main__':{'C0':c0,'C3':c3,'C4':c4,'C5':c5,'freeze_C6':ppe_freeze,'C6':ppe_score}[sys.argv[1]]()

