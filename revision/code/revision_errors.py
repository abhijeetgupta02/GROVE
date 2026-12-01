from collections import Counter
import csv, textwrap
from revision_images import *
from revision_metrics import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
def contact(filename,items):
    font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
    pages=[]
    for start in range(0,len(items),4):
        page=Image.new('RGB',(1440,1510),'white');draw=ImageDraw.Draw(page)
        for k,(name,label,pred,true) in enumerate(items[start:start+4]):
            x=25+(k%2)*715;y=22+(k//2)*746
            with Image.open(image_path(name)) as source:
                im=source.convert('RGB');overlay=ImageDraw.Draw(im)
                width=max(3,round(im.width/300))
                for b in true:overlay.rectangle(b,outline='lime',width=width)
                if pred:overlay.rectangle(pred,outline='magenta',width=width)
                im.thumbnail((680,555));page.paste(im,(x+(680-im.width)//2,y))
            draw.multiline_text((x,y+565),'\n'.join(textwrap.wrap(name+'   '+label,55)),font=font,fill='black',spacing=5)
        pages.append(page)
    pages[0].save(ROOT/'private'/filename,save_all=True,append_images=pages[1:],resolution=150)
def b4(d,cal):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    dev=gd.g203();q=st.load_q('e12','d3:27b','h',dev['names'])[0]
    sc=np.stack([gc.f_fall(q),gc.f_ppe(q)],1)
    sets=[('Development',sc,dev['Y'](CATS)),('Calibration',cal['scores']['GROVE'],cal['Y']),('Final',d['scores']['GROVE'],d['Y'])]
    fig,ax=plt.subplots(2,3,figsize=(12,6),sharex=True,layout='constrained');dist={}
    grid=np.linspace(0,1,21)
    for col,(n,s,y) in enumerate(sets):
        dist[n]={}
        for j,c in enumerate(CATS):
            dist[n][c]={}
            for flag,color in [(False,'#296b85'),(True,'#c34d2e')]:
                v=s[(y[:,j]==flag)&np.isfinite(s[:,j]),j];h,_=np.histogram(v,bins=grid)
                dist[n][c][str(flag)]=dict(n=len(v),counts=h,median=np.median(v))
                ax[j,col].stairs(h/len(v),grid,color=color,label='Violation' if flag else 'No violation')
            ax[j,col].set_title(n+' · '+('Fall' if j==0 else 'Equipment'));ax[j,col].set(xlabel='GROVE score',ylabel='Fraction within label');ax[j,col].legend()
    fig.suptitle('GROVE scores by dataset label · '+TAG);fig.savefig(ROOT/'reports/B4_distributions.png',dpi=145);plt.close(fig)
    p=d['pred']['GROVE'];Y=d['Y'];S=d['scores']['GROVE'];meta=gd.meta()
    keys=[['f_fall_edge','f_fall_opening'],['f_ppe_nohat','f_ppe_novest','f_ppe_noeye_glove']]
    counts=Counter({(CATS[j],k):0 for j,seq in enumerate(keys) for k in seq});illum=Counter();den=Counter()
    for idx,name in enumerate(d['ids']):
        light=meta[name]['illumination'];den[light]+=1
        for j in range(2):
            if p[idx,j] and not Y[idx,j]:
                k=max(keys[j],key=lambda key:d['q'][key][idx]);counts[(CATS[j],k)]+=1;illum[(light,CATS[j])]+=1
    rng=np.random.RandomState(gc.SEED);rows=[];pics=[]
    for err,mask,n in [('false alarm',p&~Y,60),('miss',~p&Y,40)]:
        pairs=np.argwhere(mask)
        for index in rng.choice(len(pairs),n,replace=False):
            i,j=pairs[index];name=d['ids'][i];rules=meta[name]['rules']
            reasons=' | '.join(f"Rule {rule}: {row['reason']}" for rule,row in rules.items() if row and row.get('reason')) or 'No violation reason recorded.'
            pic=ROOT/'private/B4_images';pic.mkdir(exist_ok=True)
            dest=pic/(name+'.jpg')
            if not dest.exists():os.link(image_path(name),dest)
            rows.append([name,('B4_images/'+name+'.jpg'),err,CATS[j],S[i,j],reasons,'','','',''])
            pics.append((name,err+' · '+CATS[j]+f' · score {S[i,j]:.3f}',[],[]))
    # The author may have entered judgments after first delivery.
    if not (ROOT/'private/B4_review_form.csv').exists():
        with (ROOT/'private/B4_review_form.csv').open('x') as f:
            w=csv.writer(f);w.writerow(['image_id','private_image','error_type','category','GROVE_score','dataset_reason','visible hazard under OSHA but not a dataset violation','dataset annotation miss','model error','unclear']);w.writerows(rows)
    contact('B4_contact_sheet.pdf',pics)
    medians=[[n,c,f"{dist[n][c]['False']['median']:.3f}",f"{dist[n][c]['True']['median']:.3f}"] for n,_,_ in sets for c in CATS]
    night=np.array([meta[i]['illumination']=='night' for i in d['ids']])
    lightrows=[];lightres={}
    for lab,mask in [('Night',night),('Other illumination',~night)]:
        for j,cat in enumerate(CATS):
            neg=mask & ~Y[:,j];z=p[neg,j].astype(float);w=weights(d['groups'][neg]);rate=band(z.mean(),(w@z)/w.sum(1))
            lightres[lab+' | '+cat]=dict(negatives=int(neg.sum()),false_reports=int(z.sum()),rate=rate)
            lightrows.append([lab,cat,neg.sum(),int(z.sum()),fmt(rate)])
    save('B4',dict(label=TAG,distribution=dist,histogram_edges=grid,false_alarms=[[*k,v] for k,v in counts.items()],night_comparison=lightres,illumination_counts=[[*k,v] for k,v in illum.items()],illumination_images=dict(den),review_sample={'false_alarms':60,'misses':40,'sampling_unit':'image-category pair','seed':gc.SEED}))
    report('B4',f'# Score transfer and errors\n\n{TAG}. The figure shows the distribution of saved scores within each annotated label. False alarms below include an incorrect category on an image that has another scored violation. They use a different denominator from alarms per 100 violation-free images. The two source datasets apply different rules. These counts identify candidates for inspection and cannot establish the cause of a label disagreement.\n\n![Score distributions](B4_distributions.png)\n\n'+lines_table(['Category','Highest violation fact','False alarms'],[[*k,v] for k,v in sorted(counts.items())])+'\n\n'+lines_table(['Illumination','Images','Fall false alarms','Equipment false alarms'],[[k,v,illum[k,CATS[0]],illum[k,CATS[1]]] for k,v in den.items()])+'\n\n'+lines_table(['Set','Category','Median negative score','Median positive score'],medians)+'\n\nThe development negatives often receive lower scores than negatives from the target source. This observed distribution shift helps explain why the low development thresholds produce false alarms after transfer. The images do not identify how much of that shift is due to label policy, source, or scene content.\n\n'+lines_table(['Lighting','Category','Category-negative images','False reports','Fraction flagged [95% interval]'],lightrows)+'\n\nOnly night is explicit in the illumination metadata. The other group combines normal, underexposed, and overexposed images.\n\nThe private author form contains 60 false alarms and 40 misses drawn without replacement within each type, with original images and the annotation reason for each recorded rule. All four author judgment columns are blank.')
def b5(d):
    raw=read('results/e53_grounding_predictions.json')['items']
    lookup={(v['image'],v['category']):v for v in raw}
    reference={ (m['image'],m['category']) for m in gc.read_jsonl(str(INPUT/'results/e54_matches.jsonl')) if m['cutoff']==.5 }
    import pyarrow.parquet as pq
    object_keys=['excavator','rebar','worker_with_white_hard_hat']
    objects={};requested=set(d['ids'])
    for file in gd.parquet_files():
        for batch in pq.ParquetFile(file).iter_batches(columns=['image_id',*object_keys],batch_size=512):
            for item in batch.to_pylist():
                n=str(item['image_id'])
                if n not in requested:continue
                mm=gd.meta()[n];scale=np.array([mm['W'],mm['H'],mm['W'],mm['H']])
                objects[n]=[(key,(np.array(b)*scale).tolist()) for key in object_keys for b in (item[key] or []) if len(b)==4]
    assert set(objects)==requested
    n=len(d['ids']);rows=[];pics=[];byphrase={};correct=set()
    for i,name in enumerate(d['ids']):
        true=gd.cs_boxes(name);meta=gd.meta()[name]
        for j,c in enumerate(CATS):
            v=lookup.get((name,c))
            if not v:continue
            phrase=v['phrase'];pred=v['boxes'][:1];t=true[c];iou=gs.iou_matrix(pred,t);hit=len(gs.match_iou(iou,.5));is_tp=bool(d['Y'][i,j])
            # Conditional phrase denominator: all GT boxes of this category on images where this phrase was issued.
            mat=byphrase.setdefault(phrase,np.zeros((n,3)))
            mat[i]+=[hit,len(pred)-hit,len(t)-hit]
            if not is_tp:continue
            top=pred[0] if pred else [];best=float(iou.max()) if iou.size else 0.
            other=list(true[CATS[1-j]])
            r4=meta['rules']['4']
            if r4:other += [[b[0]*meta['W'],b[1]*meta['H'],b[2]*meta['W'],b[3]*meta['H']] for b in r4['boxes'] if len(b)==4]
            candidates=[('other rule',b) for b in other]+objects[name]
            # An object annotation exactly duplicating the target is not another box.
            matches=[(kind,b) for kind,b in candidates if pred and not any(np.allclose(b,gt,atol=1e-6) for gt in t) and gs.iou_matrix(pred,[b])[0,0]>0]
            ov=bool(matches)
            disjoint=any(not (gs.iou_matrix([b],t)>0).any() for _,b in matches)
            status='no box' if not pred else 'correct' if best>=.5 else 'loose' if best>=.3 else 'overlaps another annotated box' if ov else 'low overlap, object unverified'
            point=bool(top and any(b[0]<=(top[0]+top[2])/2<=b[2] and b[1]<=(top[1]+top[3])/2<=b[3] for b in t))
            rows.append(dict(image=name,category=c,phrase=phrase,best_iou=best,classification=status,pointing_hit=point,other_overlapping_annotation_types=sorted({k for k,b in matches}),has_other_box_disjoint_from_targets=disjoint))
            if best>=.5:correct.add((name,c))
            else:pics.append((name,phrase+' · '+status+' · green: label; magenta: prediction',top,t))
    assert correct==reference,(len(correct),len(reference))
    assert len(rows)==int((d['pred']['GROVE']&d['Y']).sum())
    count=Counter(dict.fromkeys(['correct','loose','overlaps another annotated box','low overlap, object unverified','no box'],0));count.update(x['classification'] for x in rows);W=weights(d['groups']);lookup_id={s:i for i,s in enumerate(d['ids'])}
    def ratio_ci(test):
        a=np.zeros(n);b=np.zeros(n)
        for x in rows:
            i=lookup_id[x['image']];a[i]+=test(x);b[i]+=1
        return band(a.sum()/b.sum(),(W@a)/(W@b))
    wrong=ratio_ci(lambda x:x['classification']!='correct');point=ratio_ci(lambda x:x['pointing_hit'])
    phrase_results={p:band(gs.f1(a.sum(0)),gs.micro_f1_rows(W@a)) for p,a in byphrase.items()}
    rng=np.random.RandomState(gc.SEED);contact('B5_grounding_failures.pdf',[pics[i] for i in rng.choice(len(pics),30,replace=False)])
    save('B5',dict(label=TAG,counts=dict(count),failed_top_box_rate=wrong,pointing_rate=point,phrase_conditional_f1=phrase_results,phrase_box_counts={p:dict(matched=int(a[:,0].sum()),predicted=int(a[:,:2].sum()),reference=int(a[:,[0,2]].sum())) for p,a in byphrase.items()},records=rows))
    report('B5',f'# Localization on correctly reported categories\n\n{TAG}. Among {len(rows)} true positive image–category decisions, {fmt(wrong)} had no correct top box at intersection over union 0.5. The box centre fell inside a same-category ground-truth box in {fmt(point)} of decisions, counting missing boxes as failures. All successful 0.5 matches reproduce the archived matching file.\n\n'+lines_table(['Top-box outcome','Count'],sorted(count.items()))+'\n\nA loose box has overlap from 0.3 to below 0.5. Other-region candidates use the three normalized training-parquet object columns (worker with white hard hat, excavator, rebar) plus other rule boxes. A non-identical box with positive overlap qualifies. This is a wrong-object proxy: overlapping annotations may describe the same person, and the three annotated object types do not cover every visible object. Per-record details include whether a candidate is disjoint from all true target boxes. Low overlap without such a match is explicitly unresolved.\n\n'+lines_table(['Phrase','Predicted','Reference','Matched','Conditional box F1 [95% interval]'],[[p,int(byphrase[p][:,:2].sum()),int(byphrase[p][:,[0,2]].sum()),int(byphrase[p][:,0].sum()),fmt(v)] for p,v in phrase_results.items()])+'\n\nPhrase F1 counts predicted boxes and all same-category reference boxes on the image–category pairs where that phrase was issued, including false reports. The power-tool phrase was issued only once, on a category-negative example. Its localization ability on positive examples is unestimated. Missed categories have no issued phrase. The conditional phrase results therefore use a narrower denominator than overall detection F1. Private contact sheet: 30 failures, green for reference, magenta for prediction.')
def b7(d):
    Y=d['Y'];p=d['pred']['GROVE'];m=gd.meta();res={};out=[]
    share=np.array([gd.largest_scored_share(i) for i in d['ids']]);viol=Y.any(1)
    masks={}
    for key in ('illumination','camera_distance'):
        v=np.array([str(m[i][key]) for i in d['ids']])
        for item in np.unique(v):masks[key+' = '+item]=v==item
    for lo,hi,lab in [(0,.01,'<1%'),(.01,.1,'1% to <10%'),(.1,1.01,'10% or larger')]:masks['Size '+lab]=(share>=lo)&(share<hi)&viol
    for lab,mask in masks.items():
        for scope,I in [('Both categories',[0,1]),('Fall',[0]),('Equipment',[1])]:
            y=Y[mask][:,I];z=p[mask][:,I];pi=gs.fixed(z,y).sum(1);W=weights(d['groups'][mask]);C=W@pi;s=pi.sum(0);pos=int(y.sum())
            rr=np.divide(C[:,0],C[:,0]+C[:,2],out=np.full(len(C),np.nan),where=C[:,0]+C[:,2]>0)
            recall=band(gs.rec(s),rr) if pos else [None]*3;f1=band(gs.f1(s),gs.micro_f1_rows(C))
            positives=int(y.any(1).sum());flag='Descriptive' if positives<30 else ''
            res[lab+' | '+scope]=dict(images=int(mask.sum()),positive_pairs=pos,positive_images=positives,recall=recall,f1=f1,descriptive=bool(flag))
            out.append([lab,scope,mask.sum(),positives,pos,fmt(recall),fmt(f1),flag])
    save('B7',dict(label=TAG,groups=res))
    report('B7',f'# GROVE performance by inspection condition\n\n{TAG}. Size is the largest labeled scored box as a fraction of image area. Size groups contain only violation-positive images, so their F1 excludes false alarms on violation-free images. Other groups include all sampled images in that condition. Groups with fewer than 30 positive images are descriptive.\n\n'+lines_table(['Condition','Scope','Images','Positive images','Positive pairs','Recall [95% interval]','F1 [95% interval]','Interpretation'],out)+'\n\n'+grouped_note())
if __name__=='__main__':
    f=cohort('final');b7(f);b4(f,cohort('calibration'));b5(f)

