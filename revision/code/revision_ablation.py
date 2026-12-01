from revision_metrics import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
def scores(d):
    q=d['q'];mq=d['scores']['main_question'];g=d['scores']['GROVE']
    fall=[q[k] for k in ('f_fall_edge','f_fall_opening')]
    ppe=[q[k] for k in ('f_ppe_nohat','f_ppe_novest','f_ppe_noeye_glove')]
    avg=np.stack([np.mean([q['Fall_Hazard'],*fall,1-q['ok_fall_protected']],0),np.mean([q['PPE_Violation'],q['f_worker'],*ppe],0)],1)
    return {'Main questions, refit':mq,'Main questions, 0.5':mq,'Main questions, development thresholds':mq,'Mean of category questions':avg,'Maximum violation fact':np.stack([np.max(fall,0),np.max(ppe,0)],1),'Submitted formula':g,'Main questions, shared threshold':mq,'Submitted formula, shared threshold':g}
def run():
    c=cohort('calibration');f=cohort('final')
    S=scores(c);T=scores(f);keys=list(c['q']);x=np.stack(list(c['q'].values()),1);xf=np.stack([f['q'][k] for k in keys],1)
    valid=np.isfinite(x).all(1);test=np.isfinite(xf).all(1)
    splits=gs.splits(c['groups'][valid],5,np.random.RandomState(gc.SEED))
    fit=[];out=[];models=[]
    for j in range(2):
        y=c['Y'][valid,j];vals=x[valid]
        losses={}
        for C in (0.01,0.1,1,10,100):
            pred=np.empty(len(y))
            for tr,te in splits:
                model=LogisticRegression(C=C,max_iter=1000).fit(vals[tr],y[tr]);pred[te]=model.predict_proba(vals[te])[:,1]
            losses[C]=float(log_loss(y,pred))
        C=min(losses,key=losses.get);model=LogisticRegression(C=C,max_iter=1000).fit(vals,y)
        a=np.full(len(x),np.nan);z=np.full(len(xf),np.nan)
        a[valid]=model.predict_proba(vals)[:,1];z[test]=model.predict_proba(xf[test])[:,1];fit.append(a);out.append(z)
        models.append(dict(category=CATS[j],C=C,cv_log_loss=losses,intercept=model.intercept_[0],weights=dict(zip(keys,model.coef_[0]))))
    S['Logistic regression']=np.stack(fit,1);T['Logistic regression']=np.stack(out,1)
    ff=read('freeze/final_thresholds.json')['thresholds']['main_question']['first_freeze']
    settings={n:(np.array([0.5,0.5]) if n.endswith('0.5') else np.array([ff[k] for k in CATS]) if n.endswith('development thresholds') else gs.fit(a,c['Y'],per_category='shared threshold' not in n)) for n,a in S.items()}
    ref=f['pred']['main_question'];result={}
    for n,th in settings.items():
        p=gs.ge(T[n],th);result[n]=dict(thresholds=th,metrics=intervals(p,f['Y'],f['groups']),difference=intervals(p,f['Y'],f['groups'],ref))
    save('B3',dict(label=TAG,systems=result,logistic=models))
    h=['System','Fall / equipment thresholds','Micro-F1','Fall F1','Equipment F1','False alarms per 100','Difference in micro-F1 vs main']
    table=lines_table(h,[[n,' / '.join(f'{x:.3f}' for x in v['thresholds']),*[fmt(v['metrics'][k]) for k in ('F1','Fall F1','Equipment F1','False alarms')],fmt(v['difference']['F1'])] for n,v in result.items()])
    wtable=lines_table(['Question','Fall coefficient','Equipment coefficient'],[[k,f"{models[0]['weights'][k]:.3f}",f"{models[1]['weights'][k]:.3f}"] for k in keys])
    report('B3',f'# Score and threshold ablation\n\n{TAG}. All new settings were chosen on calibration. The mean uses all in-category questions, reversing the protective Fall question to put it in the risk direction. The maximum uses violation facts only. Logistic regression uses the 16 raw probabilities, an intercept and L2 regularization selected by held-out log loss in five grouped calibration folds. Thresholds were fit on all 500 calibration images after refitting the regression.\n\n'+table+'\n\n'+grouped_note()+' Full paired differences for every metric are in the JSON.\n\n'+wtable+'\n\n'+lines_table(['Category','Intercept','Inverse regularization'],[[m['category'],f"{m['intercept']:.3f}",f"{m['C']:.3f}"] for m in models]))
if __name__=='__main__':run()

