from revision_metrics import *
from revision_images import *
import csv
from PIL import Image,ImageDraw,ImageFont
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,balanced_accuracy_score
def sheet(pairs):
    pages=[];font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
    for start in range(0,len(pairs),4):
        page=Image.new('RGB',(1240,1600),'white');draw=ImageDraw.Draw(page)
        for row,(s,a,b,cos,dh) in enumerate(pairs[start:start+4]):
            y=400*row
            for x,name in [(10,a),(625,b)]:
                with Image.open(image_path(name)) as im:
                    im.thumbnail((600,350));page.paste(im,(x,y))
            draw.text((12,y+356),f'{s}    {a} / {b}     cosine {cos:.4f}    hash distance {dh}',fill='black',font=font)
        pages.append(page)
    pages[0].save(ROOT/'private/A2_cross_set_pairs.pdf',save_all=True,append_images=pages[1:],resolution=150)
def main():
    f=np.load(ROOT/'private/clip_features.npz');names=f['names'];v=f['vectors']
    hashes=json.loads((ROOT/'private/hashes.json').read_bytes());cut=read('results/e06_scene_check.json')['cutoff_bits']
    ids={'development':gd.g203()['names'],'calibration':gd.list_ids('calibration'),'final':gd.list_ids('final')}
    idx={n:i for i,n in enumerate(names)};hi=[];near=[];top=[];stats={};sus=set()
    for a,b in [('development','calibration'),('development','final'),('calibration','final')]:
        l,r=ids[a],ids[b];s=a+' vs '+b;cos=v[[idx[n] for n in l]]@v[[idx[n] for n in r]].T
        lh=[int(hashes[n],16) for n in l];rh=[int(hashes[n],16) for n in r]
        dh=np.array([[(x^y).bit_count() for y in rh] for x in lh],dtype=np.uint16)
        def record(i,j):return [s,l[i],r[j],float(cos[i,j]),int(dh[i,j])]
        hp=[record(i,j) for i,j in zip(*np.where(cos>.95))];dp=[record(i,j) for i,j in zip(*np.where(dh<=cut))]
        hi.extend(hp);near.extend(dp);t=np.argsort(cos,axis=None)[-40:];top.extend(record(i,j) for i,j in zip(*np.unravel_index(t,cos.shape)))
        if b=='final':sus.update(row[2] for row in hp+dp)
        stats[s]=dict(pairs=int(cos.size),hash_at_or_below_66=len(dp),cosine_above_095=len(hp),max_cosine=float(cos.max()),min_hash_distance=int(dh.min()))
    top=sorted(top,key=lambda x:-x[3])[:40];sheet(top)
    d=cohort('final');mask=~np.isin(d['ids'],list(sus));sens={n:intervals(p[mask],d['Y'][mask],d['groups'][mask]) for n,p in d['pred'].items()}
    compar=intervals(d['pred']['GROVE'][mask],d['Y'][mask],d['groups'][mask],d['pred']['single_pass'][mask])
    meta_file=next((SOURCE/'04_data/constructionsite10k/upstream_code').rglob('dataset10k_metadata.json'))
    up=json.loads(meta_file.read_bytes())
    info={'keys':list(up),'example_training_identifier':up['training_split'][0],'ids_all_numeric':all(n.isdigit() for n in ids['calibration']+ids['final'])}
    save('A2',dict(label=TAG,counts=stats,cosine_above_095=hi,hash_at_or_below_66=near,top40=top,upstream_metadata=info,excluded_final_ids=sorted(sus),kept_final=int(mask.sum()),sensitivity=sens,paired_GROVE_minus_single_pass=compar))
    report('A2',f'# Cross-set image similarity\n\n{TAG}. We recomputed 256-bit difference hashes on the actual encoded inputs and used cosine similarity of unit-normalized OpenAI ViT-B-32 embeddings. A pair was flagged at hash distance at most {cut} or cosine strictly above 0.95. The upstream metadata contains split names and numeric image IDs without a site, video, or sequence identifier. Same-site photographs from different viewpoints may remain.\n\n'+lines_table(['Sets','Compared','Hash flags','Cosine flags','Largest cosine'],[[k,v['pairs'],v['hash_at_or_below_66'],v['cosine_above_095'],f"{v['max_cosine']:.3f}"] for k,v in stats.items()])+f'\n\nRemoving every final image with either cross-set flag excluded {len(sus)} images and retained {mask.sum()}. This conservative rule uses no final labels.\n\n'+lines_table(['System','Micro-F1 [95% interval]','False alarms per 100 [95% interval]'],[[n,fmt(m['F1']),fmt(m['False alarms'])] for n,m in sens.items()])+f"\n\nGROVE minus single-pass after exclusion: {fmt(compar['F1'])}. All flagged pairs are listed in A2.json. The 40 most similar cross-set pairs are in the private contact sheet.")
    c=cohort('calibration');X=v[[idx[n] for n in c['ids']]];target=np.isin(c['ids'],gd.splits()['tuning_rest']);oof=np.empty(len(X));folds=gs.splits(c['groups'],5,np.random.RandomState(gc.SEED))
    for tr,te in folds:
        model=make_pipeline(StandardScaler(),LogisticRegression(C=1,class_weight='balanced',max_iter=2000)).fit(X[tr],target[tr])
        oof[te]=model.predict_proba(X[te])[:,1]
    W=weights(c['groups']);pred=oof>=.5
    b=[];auc=[]
    from sklearn.metrics import roc_auc_score
    for w in W:
        b.append(balanced_accuracy_score(target,pred,sample_weight=w));auc.append(roc_auc_score(target,oof,sample_weight=w))
    probe=dict(auc=band(roc_auc_score(target,oof),auc),balanced_accuracy=band(balanced_accuracy_score(target,pred),b),positives_only_auc=float(roc_auc_score(target[c['Y'].any(1)],oof[c['Y'].any(1)])),n=len(target))
    dest=ROOT/'results/A3.json';a3=json.loads(dest.read_bytes());a3['pool_classifier']=probe;save('A3',a3)
    dest=ROOT/'reports/A3.md';t=dest.read_text().split('\n## Image-only pool prediction')[0];dest.write_text(t+f"\n## Image-only pool prediction\n\nFive grouped calibration folds gave area under the receiver operating characteristic curve {fmt(probe['auc'])} and balanced accuracy {fmt(probe['balanced_accuracy'])}. Intervals resample held-out predictions by group and condition on the fitted folds. This is moderate, above-chance discrimination, with considerable overlap between pools. Every top-up image was positive, so this probe may detect violation-related image content rather than a collection artifact.\n")
if __name__=='__main__':main()

