"""Vectorize the archived grid search over bootstrap samples; retain its ordered tie rule."""
from revision_metrics import *
def grid_counts(S,Y,W):
    # Each group weight applies to the whole image including both categories.
    outputs=[]
    for t in gs.GRID:
        pi=gs.fixed(gs.ge(S,t),Y)
        outputs.append((W@pi.reshape(len(Y),-1)).reshape(len(W),Y.shape[1],3))
    return np.array(outputs).transpose(1,2,0,3)
def fgrid(A):
    return gs.micro_f1_rows(A.reshape(-1,3)).reshape(A.shape[:-1])
def select_counts(C):
    n,k,g,_=C.shape
    d=np.arange(n);shared=np.argmax(fgrid(C.sum(axis=1)),axis=1)
    t=np.broadcast_to(shared[:,None],(n,k)).copy()
    for _ in range(2):
        for j in range(k):
            other=sum(C[d,c,t[:,c]] for c in range(k) if c!=j)
            scores=fgrid(C[:,j]+other[:,None,:])
            t[:,j]=np.argmax(scores>=scores.max(1)[:,None]-1e-12,axis=1)
    return t
def run():
    ca=cohort('calibration');fe=cohort('final')
    # Independent streams, with the original seed on the final side for the fixed comparison.
    child=int(np.random.SeedSequence(gc.SEED).spawn(1)[0].generate_state(1)[0])
    wc=weights(ca['groups'],child);wf=weights(fe['groups'])
    b=draws_metrics(fe['pred']['single_pass'],fe['Y'],wf)['F1'];result={};allf={}
    for name in ca['scores']:
        c=grid_counts(ca['scores'][name],ca['Y'],wc)
        t=select_counts(c)
        for i in [0,1,19]:
            ix=np.repeat(np.arange(len(ca['Y'])),wc[i].astype(int))
            assert np.array_equal(gs.fit(ca['scores'][name][ix],ca['Y'][ix]),gs.GRID[t[i]])
        counts=grid_counts(fe['scores'][name],fe['Y'],wf)
        df=gs.micro_f1_rows(sum(counts[np.arange(len(wf)),j,t[:,j]] for j in range(2)))
        fixed=gs.fixed(fe['pred'][name],fe['Y'])
        single=gs.fixed(fe['pred']['single_pass'],fe['Y'])
        orig=gs.boot_ci(fixed,fe['groups']);od=gs.boot_diff(fixed,single,fe['groups'])
        result[name]=dict(fixed=orig,refit=band(orig[0],df),fixed_difference=od,refit_difference=band(od[0],df-b),threshold_percentiles=np.percentile(gs.GRID[t],[2.5,50,97.5],axis=0),calibration_rng_seed=child)
        allf[name]=df
    orig=gs.boot_diff(gs.fixed(fe['pred']['GROVE'],fe['Y']),gs.fixed(fe['pred']['main_question'],fe['Y']),fe['groups'])
    pairs=band(orig[0],allf['GROVE']-allf['main_question'])
    save('B1',dict(label=TAG,systems=result,GROVE_minus_main_refit=pairs,GROVE_minus_main_fixed=orig))
    report('B1',f'# Threshold-fitting uncertainty\n\n{TAG}. Calibration and final near-copy groups were redrawn independently 4,000 times. Each draw repeats the archived two-round threshold search on calibration and evaluates both systems and the same fixed single-pass baseline on one paired final resample. The point estimate uses the original 500 and 1,000 images.\n\n'+lines_table(['System','Fixed F1','Refit F1','Fixed difference vs single-pass','Refit difference vs single-pass'],[[n,*[fmt(v[key]) for key in ('fixed','refit','fixed_difference','refit_difference')]] for n,v in result.items()])+f'\n\nGROVE minus the main questions with threshold refitting was {fmt(pairs)}.')
if __name__=='__main__':run()

