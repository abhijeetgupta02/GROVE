import warnings
from revision_metrics import *
from revision_thresholds import grid_counts,select_counts
from offline_20261110 import curve,prec_at_recall,point
def signed_scores(d,part,model):
    base=INPUT/'runs_posthoc'/('p07_cal' if part=='calibration' else 'p07_final')/(model.replace(':','_')+'__spc')
    h=json.loads(base.with_suffix('.config.json').read_bytes())['config_hash'] if '.' not in base.name else json.loads(Path(str(base)+'.config.json').read_bytes())['config_hash']
    term=st.gcl.read_job(str(base)+'.jsonl',h)[0];S=np.full((len(d['ids']),2),np.nan)
    for i,n in enumerate(d['ids']):
        v=term[n]
        if v['status']!='valid':continue
        for j,k in enumerate(CATS):
            data=v['output']['parsed'][k];p=data['confidence']/100
            S[i,j]=p if data['present'] else 1-p
    return S
def summarize(S,P,Y,grp,scope,base_recall):
    ids=[0,1] if scope=='Micro' else [CATS.index(scope)]
    x=S[:,ids].ravel();yy=Y[:,ids].ravel();W=np.vstack([np.ones(len(Y)),weights(grp)])
    mask=np.isfinite(x);ss=x[mask];ya=yy[mask];neg=np.repeat(~Y.any(1),len(ids))[mask]
    z=[];targets=['GROVE recall','0.5','0.7','0.9'];order=np.argsort(-ss,kind='stable');sort=ss[order];last=np.r_[sort[1:]!=sort[:-1],True]
    for start in range(0,len(W),100):
        w=W[start:start+100];wr=np.repeat(w,len(ids),axis=1);wm=wr[:,mask]
        _,pr,re=curve(ss,ya,wm)
        # Keep false negatives from incomplete outputs in the recall denominator.
        pos=wr@yy;valid_pos=wm@ya
        re*=np.divide(valid_pos,pos,out=np.zeros_like(pos),where=pos>0)[:,None]
        _,gr=point(base_recall[:,ids].ravel(),yy,wr)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            z.extend(np.stack([prec_at_recall(pr,re,t) for t in [gr,*[np.full(len(w),r) for r in (.5,.7,.9)]]],1))
        if start==0:
            alarms=np.cumsum(neg[order])[last]/(~Y.any(1)).sum()*100
            p1,r1=point(P[:,ids].ravel(),yy,wr[:1])
            plot=dict(threshold=sort[last],precision=np.nan_to_num(pr[0]),recall=re[0],false_alarms=alarms,chosen=[p1[0],r1[0],100*P[~Y.any(1)][:,ids].sum()/(~Y.any(1)).sum()])
    z=np.asarray(z)
    return {t:band(z[0,k],z[1:,k]) if np.isfinite(z[0,k]) else [None]*3 for k,t in enumerate(targets)},plot
def standardized(P,Y,grp,r=.118):
    pi=gs.fixed(P,Y);v=Y.any(1);W=np.vstack([np.ones(len(Y)),weights(grp)])
    a=(W@(pi.sum(1)*v[:,None]))*(r/(W@v))[:,None];b=(W@(pi.sum(1)*~v[:,None]))*((1-r)/(W@(~v)))[:,None];t=a+b;pr=t[:,0]/np.maximum(t[:,0]+t[:,1],1e-12);re=t[:,0]/np.maximum(t[:,0]+t[:,2],1e-12);alerts=100*(t[:,0]+t[:,1])
    check=gs.prevalence_std(pi,v,r);assert np.allclose([pr[0],re[0]],[check['precision'],check['recall']])
    return {k:band(s[0],s[1:]) for k,s in [('Precision',pr),('Recall',re),('Alerts',alerts)]}
def run():
    import matplotlib
    matplotlib.use('Agg');import matplotlib.pyplot as plt
    c=cohort('calibration');f=cohort('final')
    for m in ('gemma4:31b','qwen3.5:27b'):
        for d,part in [(c,'calibration'),(f,'final')]:d['scores'][m+' signed']=signed_scores(d,part,m)
    for npz in sorted((ROOT/'results').glob('C1_*_scores.npz')):
        data=np.load(npz);c['scores'][str(data['name'])]=data['calibration'];f['scores'][str(data['name'])]=data['final']
    y=c['Y'];v=y.any(1);w=np.where(v,.118/v.mean(),.882/(1-v.mean()))
    rows=[];pt=[];result={};curves={};fig,axes=plt.subplots(2,3,figsize=(14,8),layout='constrained')
    for k,sc in c['scores'].items():
        s=f['scores'][k];th=gs.fit(sc,y);p=gs.ge(s,th)
        tw=gs.GRID[select_counts(grid_counts(sc,y,w[None,:]))[0]]
        if k.endswith(' token probability'):
            model=k.removesuffix(' token probability')
            frozen=json.loads((ROOT/'results'/('freeze_C1_'+model.replace(':','_')+'.json')).read_bytes())
            assert np.array_equal(th,frozen['calibration_thresholds'])
            assert np.array_equal(tw,frozen['prevalence_118_thresholds'])
        m=standardized(gs.ge(s,tw),f['Y'],f['groups']);result[k]=dict(weighted_thresholds=tw,balanced_thresholds=th,weighted=m,balanced_at_118=standardized(p,f['Y'],f['groups']),precision_at={})
        rows.append([k,' / '.join(f'{t:.3f}' for t in tw),*[fmt(m[x]) for x in ('Precision','Recall','Alerts')]])
        curves[k]={}
        for j,scope in enumerate(['Micro',*CATS]):
            prec,pl=summarize(s,p,f['Y'],f['groups'],scope,f['pred']['GROVE'])
            result[k]['precision_at'][scope]=prec;curves[k][scope]=pl
            pt.append([k,scope,*[fmt(val) for val in prec.values()]])
            for i,key in enumerate(['precision','false_alarms']):
                ax=axes[i,j];line=ax.step(pl['recall'],pl[key],where='post',label=k,alpha=.83,lw=1.4)[0]
                ax.scatter(pl['chosen'][1],pl['chosen'][0 if i==0 else 2],color=line.get_color(),s=36)
                ax.set(xlabel='Recall',ylabel='Precision' if i==0 else 'Category alarms per 100 negative images',title=['Pooled categories','Fall','Protective equipment'][j])
    p=f['pred']['single_pass'];m=standardized(p,f['Y'],f['groups']);rows.append(['Gemma fixed answers','Fixed',*[fmt(m[x]) for x in ('Precision','Recall','Alerts')]])
    for j,cols in enumerate([[0,1],[0],[1]]):
        pi=gs.fixed(p[:,cols],f['Y'][:,cols]);a=pi.sum((0,1));neg=~f['Y'].any(1)
        for i,val in enumerate([gs.prec(a),100*p[neg][:,cols].sum()/neg.sum()]):axes[i,j].scatter(gs.rec(a),val,c='black',marker='x',s=45,label='Gemma fixed')
    axes[0,0].legend(fontsize=7);fig.suptitle('Final-set operating curves · '+TAG);fig.savefig(ROOT/'reports/B2_operating_points.png',dpi=160);plt.close(fig)
    save('B2',dict(label=TAG,systems=result,gemma_fixed=m,curves=curves))
    report('B2',f'# Prevalence and operating points\n\n{TAG}. These plots extend the archived precision–recall figures with false alarms per 100 images free of both violations and signed-confidence curves. Markers show the frozen balanced-calibration operating points. In the pooled panels, the curves sweep one common threshold and the markers can lie off the curves because the chosen thresholds differ by category.\n\n![Precision and false alarms by recall](B2_operating_points.png)\n\n## Thresholds fit for 11.8 percent violation prevalence\n\n'+lines_table(['System','Fall / equipment thresholds','Weighted precision','Weighted recall','Category alerts per 100 images'],rows)+'\n\nThe same 11.8% image prevalence weights were used to fit thresholds on calibration and evaluate the frozen choices on final. The expected number of category alerts can exceed the number of alerted images.\n\n## Precision at matched recall\n\n'+lines_table(['System','Scope','At GROVE recall','At 0.500','At 0.700','At 0.900'],pt)+'\n\nRead-outs take the highest precision attained at or above each target recall, recomputing GROVE recall and each curve within every draw. These describe final-set curves and do not define deployment thresholds. Fixed binary answers yield one operating point, so no sweep or arbitrary matched-recall estimate exists for them. '+grouped_note())
if __name__=='__main__':run()

