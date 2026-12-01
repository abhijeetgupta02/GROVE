"""Draw the planned operating curves from saved C1 and archived scores."""
import json
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from revision_metrics import ROOT, CATS, TAG, gs, cohort
from revision_c1_logodds import MODELS, key
from offline_20261110 import curve

def points(scores,pred,y,cols):
    x=scores[:,cols].ravel()
    target=y[:,cols].ravel()
    valid=np.isfinite(x)
    t,pr,re=curve(x[valid],target[valid],np.ones((1,valid.sum())))
    re=re[0]*target[valid].sum()/max(target.sum(),1)
    negatives=~y.any(axis=1)
    n=np.repeat(negatives,len(cols))[valid]
    sort=np.argsort(-x[valid],kind='stable')
    v=x[valid][sort];ends=np.r_[v[1:]!=v[:-1],True]
    fa=100*np.cumsum(n[sort])[ends]/negatives.sum()
    tp,fp,fn=gs.c3(pred[:,cols],y[:,cols])
    chosen=[tp/max(tp+fp,1),tp/max(tp+fn,1),100*pred[negatives][:,cols].sum()/negatives.sum()]
    assert len(t)==len(fa)
    return dict(precision=pr[0],recall=re,false_alarms=fa,chosen=chosen)

def run(both):
    models=MODELS if both else MODELS[:1];part='both' if both else 'gemma'
    base=json.loads((ROOT/'results/B2.json').read_bytes())
    curves={k:v for k,v in base['curves'].items() if not k.endswith('token probability')}
    final=cohort('final');y=final['Y'];scopes=['Micro',*CATS]
    for m in models:
        result=json.loads((ROOT/'results'/f'C1_{key(m)}.json').read_bytes())
        with np.load(ROOT/'results'/f'C1_{key(m)}_scores.npz') as f:
            s=f['final']
        pred=gs.ge(s,result['thresholds']['calibration_thresholds'])
        curves[m+' token probability']={sk:points(s,pred,y,cs) for sk,cs in zip(scopes,[[0,1],[0],[1]])}
    colors=['#1b1b1b','#0072B2','#D55E00','#009E73','#884488','#A86C00']
    labels=['GROVE','Main questions','Gemma stated confidence','Qwen stated confidence','Gemma token score','Qwen token score']
    styles=['-','--',':','-.','-','--']
    markers=['o','s','v','P','D','^']
    for metric,ylabel in [('precision','Precision'),('false_alarms','Category alarms per 100 hazard-free images')]:
        fig,axes=plt.subplots(1,3,figsize=(14.5,5.0),sharex=True)
        for j,(scope,cols,title) in enumerate(zip(scopes,[[0,1],[0],[1]],['Both categories','Fall','Protective equipment'])):
            ax=axes[j]
            for i,(name,c) in enumerate(curves.items()):
                d=c[scope]
                ax.step(d['recall'],d[metric],where='post',color=colors[i],ls=styles[i],lw=1.7,alpha=.9)
                p,r,fa=d['chosen']
                ax.scatter(r,p if metric=='precision' else fa,s=56,color=colors[i],marker=markers[i],zorder=5,edgecolors='white',linewidths=.6)
            binary=final['pred']['single_pass']
            tp,fp,fn=gs.c3(binary[:,cols],y[:,cols]);neg=~y.any(axis=1)
            val=tp/(tp+fp) if metric=='precision' else 100*binary[neg][:,cols].sum()/neg.sum()
            ax.scatter(tp/(tp+fn),val,marker='x',s=56,color='#555555',zorder=6)
            ax.set(title=title,xlabel='Recall',xlim=(-.01,1.01))
            ax.set_ylim((-.02,1.02) if metric=='precision' else (0,205 if j==0 else 103))
            ax.grid(alpha=.18);ax.spines[['right','top']].set_visible(False)
        axes[0].set_ylabel(ylabel)
        handles=[Line2D([0],[0],color=colors[i],ls=styles[i],marker=markers[i],label=labels[i]) for i in range(len(curves))]
        handles.append(Line2D([0],[0],color='#555555',marker='x',ls='none',label='Gemma fixed answer'))
        fig.suptitle(ylabel+' versus recall',fontsize=17)
        fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.065),ncol=4,frameon=False)
        fig.text(.5,.03,'Markers show decisions at the primary operating point. '+TAG+'.',ha='center',fontsize=9)
        fig.subplots_adjust(left=.075,right=.985,top=.83,bottom=.34,wspace=.21)
        name='B2_probability_'+metric+'_'+part+'.png'
        fig.savefig(ROOT/'reports'/name,dpi=170);plt.close(fig)
    (ROOT/'reports'/('B2_probability_curves_'+part+'.md')).write_text(
        '# Operating curves with general-model token scores\n\n'+TAG+'. Each line varies a common decision threshold. Its marker gives the operating point selected on calibration with one threshold per category. That marker may lie off the pooled curve. The fixed Gemma answer has one point. A false alarm is a reported category on an image free of both scored violations.\n\n'+
        '\n\n'.join('!['+label+'](B2_probability_'+k+'_'+part+'.png)' for k,label in [('precision','Precision versus recall'),('false_alarms','False alarms versus recall')])+
        '\n\nSources: results/B2.json, results/acceptance.json and '+', '.join('results/C1_'+key(m)+'_scores.npz and results/C1_'+key(m)+'.json' for m in models)+'.\n')
if __name__=='__main__':run('--both' in sys.argv)

