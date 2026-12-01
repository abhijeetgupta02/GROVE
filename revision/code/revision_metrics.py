from revision_data import *
def band(v,draws):
    a=np.asarray(draws,dtype=float)
    a=a[np.isfinite(a)]
    return [float(v),*map(float,np.percentile(a,[2.5,97.5]))] if len(a) else [None,None,None]
def fmt(t):
    if t[0] is None:return '—'
    return f'{t[0]:.3f} [{t[1]:.3f}, {t[2]:.3f}]'
def weights(groups,seed=gc.SEED):
    u,inv=np.unique(groups,return_inverse=True)
    return gs._wmat(len(u),4000,seed)[:,inv]
def draws_metrics(P,Y,W):
    pi=gs.fixed(P,Y)
    C=(W@pi.reshape(len(Y),-1)).reshape(-1,Y.shape[1],3)
    neg=~Y.any(1)
    T=C.sum(1)
    fa=W@(pi[:,:,1].sum(1)*neg)
    return {'F1':gs.micro_f1_rows(T),'Fall F1':gs.micro_f1_rows(C[:,0]),'Equipment F1':gs.micro_f1_rows(C[:,1]),'Recall':T[:,0]/np.maximum(T[:,0]+T[:,2],1e-12),'False alarms':np.divide(100*fa,W@neg,out=np.full(len(W),np.nan),where=W@neg>0)}
def intervals(P,Y,grp,ref=None):
    W=np.vstack([np.ones(len(Y)),weights(grp)])
    v=draws_metrics(P,Y,W)
    if ref is not None:
        b=draws_metrics(ref,Y,W)
        v={k:a-b[k] for k,a in v.items()}
    return {k:band(a[0],a[1:]) for k,a in v.items()}
def lines_table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'---|'*len(headers)]+['| '+' | '.join(map(str,row))+' |' for row in rows])
def grouped_note():
    return 'Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.'

