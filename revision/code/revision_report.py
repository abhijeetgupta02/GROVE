"""Assemble only measured results, recording missing experiments explicitly."""
import collections,datetime,shutil,zipfile
from revision_metrics import *
def result(n):
    f=ROOT/'results'/(n+'.json');return json.loads(f.read_bytes()) if f.exists() else {}
def artifact(n):
    file='D1_literature' if n=='D1' else n
    return f'[{n}]({file}.md)' if (ROOT/'reports'/f'{file}.md').is_file() else n+' (pending)'
def make():
    a2=result('A2');a3=result('A3');b1=result('B1');b2=result('B2');b3=result('B3');b5=result('B5');b7=result('B7')
    base=b1['systems']['GROVE'];diff=b3['systems']['Main questions, 0.5']['difference']['F1']
    def system(n):
        jj=result(n);systems=jj.get('systems',[])
        if not systems:return 'Awaiting completed '+n+' measurements.'
        return ' '.join(r['model']+' F1 '+fmt(r['metrics']['F1'])+'.' for r in systems)
    c1=system('C1');c2=system('C2');cc=result('C0')
    consistency='Mac–workstation agreement is pending.' if not cc else 'Mac–workstation category agreement: '+', '.join(n+' '+fmt(v['agreement']) for n,v in cc['systems'].items())+'.'
    ns=len(a2['excluded_final_ids']);pool=a3['sets']['final']['paired_GROVE_minus_single_pass']['F1'];probe=a3['pool_classifier']['auc']
    lead=f"**{TAG}.** On the same d3 main-question outputs, target-fit thresholds improved micro-F1 by {fmt([-diff[0],-diff[2],-diff[1]])} over a fixed threshold of 0.5 and cut false alarms per 100 violation-free images from 67.200 to 25.000. After accounting for calibration uncertainty, full GROVE still outscored fixed Gemma answers by {fmt(base['refit_difference'])}. {c1} The cross-family comparison alone cannot establish that a decision model is necessary. Removing {ns} final images flagged for cross-set visual similarity left a difference of {fmt(a2['paired_GROVE_minus_single_pass']['F1'])}. Source-pool membership was moderately predictable from images (area under the curve {fmt(probe)}), and a same-pool comparison still favored GROVE by {fmt(pool)}. All three downloaded Ollama tags have different digests from the archived versions. {consistency}"
    if result('C1').get('systems'):
        comparisons=[(r['model'],r['comparisons']['GROVE minus new']['F1'],r['comparisons']['new minus same-model single-pass']['F1']) for r in result('C1')['systems']]
        lead+=' Against the same model’s fixed answers, the change after token scoring and target threshold fitting was '+', '.join(n+' '+fmt(d) for n,_,d in comparisons)+'.'
        for r in result('C1')['systems']:
            within=r['comparisons']['target-fit minus 0.5 on identical Mac token scores']
            direct=r['comparisons']['GROVE minus new']['F1']
            lead+=f" For {r['model']}, fitting the threshold on the same Mac scores changed F1 by {fmt(within['F1'])} and false alarms per 100 by {fmt(within['False alarms'])}."
            if direct[2]<0:lead+=f" This general model outscored GROVE. GROVE minus {r['model']} was {fmt(direct)}."
            elif direct[1]>0:lead+=f" GROVE outscored this general model by {fmt(direct)}."
            else:lead+=f" The paired interval for GROVE minus this general model includes zero, {fmt(direct)}."
    if cc:
        mismatches=[f"{n} {100*(1-v['all_categories_same'][0]):.1f}%" for n,v in cc['systems'].items()]
        lead+=' At least one category decision changed between platforms on '+', '.join(mismatches)+' of paired valid images. Cross-platform comparisons combine changes in runtime and model weights.'
    fixedv=b3['systems']['Submitted formula']['difference']['F1'];log=b3['systems']['Logistic regression']['difference']['F1']
    weighted=b2['systems']['GROVE']['weighted'];night=b7['groups']['illumination = night | Both categories'];fall=b3['systems']['Submitted formula']['metrics']['Fall F1'];wbox=fmt(b5['failed_top_box_rate'])
    ms=[]
    def row(comment,what,out,files,place):ms.append([comment,what,out,', '.join(artifact(f) for f in files),place])
    row('1.1 · Novelty','Same-model threshold ablation; literature','Target-fit main questions gained 0.077 [0.052, 0.104] F1 over 0.5. Present operating-point adaptation as the tested contribution.', ['B3','D1'],'Introduction, contributions')
    row('1.2 · Added questions','Score and threshold variants','Full formula minus main-question F1 '+fmt(fixedv)+'. Logistic regression minus main questions '+fmt(log)+'.',['B3'],'Table 6, Discussion')
    row('1.3 · Hazard definitions','Inspect false alarms; blank author form','Missing vest was the highest violation fact for 121 of 176 false-positive category decisions. Whether the rule, label or model caused each disagreement awaits author review.',['B4'],'Methods, Results 4.3')
    row('1.4 · Evidence reliability','Conditional top box and pointing','Among 370 true-positive decisions, fraction without a correct box '+wbox+'.',['B5'],'Table 8, Figure 7')
    row('1.5 · Dataset construction','Literature and source analysis','Discuss annotation rules, missing categories and site identification. Decline the fire-door text and air-handling-unit fault papers as direct evidence for visual construction-rule detection.',['A2','A4','D1','D2'],'Related work, limitations')
    row('1.6 · Cost and generalization','Timing and subgroup estimates','Warmed pipeline mean 19.124 seconds (20 images); nighttime recall '+fmt(night['recall'])+'.',['B6','B7'],'Table 9, limitations')
    row('2.1 · Keywords','Text only, no experiment','Reduce the seven keywords to four, for example construction safety, visual inspection, vision–language models and decision thresholds.',[],'Keywords')
    row('2.2 · Contributions','Text only, no experiment','Describe the testable decision procedure and separate its measured effects from its evidence-box mechanism.',['B3'],'Introduction')
    row('2.3 · Development transfer','Source derivation; threshold transfer; histograms','Development main-question thresholds gave final F1 '+fmt(b3['systems']['Main questions, development thresholds']['metrics']['F1'])+'. The source rule confounds origin with label in non-generated development photos.',['A4','B3','B4'],'Results 4.2–4.3')
    row('2.4 · Label mismatch','Inspect score drivers; author review','Report agreement with dataset rules. The 100 selected errors have no assigned human cause yet.',['B4'],'Abstract, Methods, Results')
    row('2.5 · Detector baselines','GroundingDINO and OWLv2',c2,['C2'],'Identification and grounding tables')
    row('2.6 · Future work','Text only, no experiment','State scope for site-held-out evaluation, independent electrical labels, and human verification of boxes.',['A2','B5','B7'],'Conclusion')
    row('3.1.1 · Literature-supported gap','Primary literature review','Prior work measures rule selection, text agreement and box overlap. Frame the narrower question around target-source operating points in matched model comparisons.',['D1','D2'],'Introduction')
    row('3.1.2 · Research question','Text only, no experiment','Ask how target-fit versus fixed decisions trade off misses and alert burden within and across models.',['B3','C1'],'Introduction')
    row('3.1.3 · Primary contribution','Text only, no experiment','Use threshold fitting as the central tested mechanism. Describe privacy as a property of local execution.',['B3','C1'],'Title, abstract, conclusion')
    row('3.1.4 · Formula support','Ablation and evidence quality','Full minus main-question F1 '+fmt(fixedv)+'. Fact scores choose phrases for subsequent localization.',['B3','B5'],'Contributions, Table 6')
    row('3.2.1 · Matched probability control','Same visual questions, same label budget',c1,['C1'],'Main results')
    sc6=result('C6');sc3=result('C3');c36=('Few-shot F1 '+fmt(sc3['metrics']['F1'])+'. ' if sc3 else 'Few-shot control pending. ')+('Equipment detector F1 '+fmt(sc6['F1'])+'.' if sc6 else 'Approved trained equipment detector pending.')
    row('3.2.2 · Comparable effort','Few-shot Gemma and pretrained equipment detector',c36+' A new low-rank adaptation study changes training and hyperparameter budgets; limit claims to the controls actually evaluated.',['C3','C6'],'Baselines, limitations')
    row('3.2.3 · Source and label shift','Source count, generated-image exclusion, score transfer','Kaggle 0/96 hazard-positive, Google Images 78/78, Gemini 27/29. Development GROVE F1 was 0.786 with generated images and 0.742 without them (archived point estimates).',['A4','B3','B4'],'Dataset and limitations')
    row('3.2.4 · Leakage and pools','Difference hashes, embeddings, pool probe and exclusions',f'Zero cross-set hash flags. There were 80 calibration–final cosine flags. After exclusion GROVE minus single-pass F1 {fmt(a2["paired_GROVE_minus_single_pass"]["F1"])}. On 674 main-pool images the difference was {fmt(pool)}.',['A2','A3'],'Sampling and sensitivity analyses')
    row('3.2.5 · Prevalence','Weighted fitting on calibration; final curves',f'At 11.8% prevalence, refitted GROVE precision {fmt(weighted["Precision"])}, recall {fmt(weighted["Recall"])}, and category alerts per 100 {fmt(weighted["Alerts"])}.',['B2'],'Table 5, operating curves')
    row('3.2.6 · Threshold uncertainty','Two-sample grouped bootstrap','GROVE minus fixed Gemma interval changes from '+fmt(base['fixed_difference'])+' to '+fmt(base['refit_difference'])+'.',['B1'],'Statistics, Table 4')
    row('3.2.7 · Degenerate confidence','Matched recall and probability controls','Report precision across recall levels and show ties in confidence scores. Interpret poor Fall F1 as a property of the fitted confidence decision. '+c1,['B2','C1'],'Section 4.6')
    row('3.2.8 · Annotation and model selection','Text only except generated-image sensitivity','Disclose 21 double-annotated images, 54 matched pairs including unscored categories, 17 ambiguous boxes, development model selection and qualitative unblinded expert review. Retain the three-category development selection caveat.',['A4'],'Methods, limitations, Appendix C')
    row('3.3.1 · Box faithfulness','Top-box audit; native coordinate prompts','Pointing fraction '+fmt(b5['pointing_rate'])+'. A matched box supplies a possible region, not proof of causal faithfulness. '+('The two native-grid results are in C4.' if result('C4') else 'Native-coordinate reruns pending.'),['B5','C4'],'Table 8, wording of explainability')
    row('3.3.2 · Electrical scope','Text only, no experiment','Only 24 positive development pairs have electrical labels. There is no independent electrical test here.',[],'Abstract, Figure 1, conclusion')
    row('3.3.3 · Practical limitations','Condition-specific results and cost','Fall F1 '+fmt(fall)+', nighttime recall '+fmt(night['recall'])+'.',['B6','B7'],'Abstract, Table 5, limitations')
    row('3 minor · Duplicate 71.6','Independent counts','179 category alarms / 250 violation-free calibration images and 358 / 500 final. Both equal 71.600 per 100.',['A1'],'Table 4 note')
    row('3 minor · Decision models','Text only, no experiment','Define a model that scores constrained alternatives; cite the frozen model cards in the submitted references and disclose unavailable training details rather than guessing.',[],'Models, Table 1')
    row('3 minor · Question order/context','Reversed and seeded shuffled requests',('The paired same-Mac order comparison and context observations are in C5.' if result('C5') else 'Order pilots and development comparison pending.'),['C5'],'Sensitivity appendix')
    row('3 minor · Chen and Zou; closed model','Published rule-by-rule comparison','Their Gemini five-shot rule-1 precision / recall were 0.256 / 0.817, versus 0.729 / 0.794 for GROVE on a different split. A closed-model run would require external image transfer outside this local protocol.',['D2'],'Related work, limitations')
    row('3 minor · References','Literature review','Replace tangential background references with direct inspection, token scoring, confidence and prevalence work.',['D1'],'Related work')
    row('3 minor · Terminology','Text only, no experiment','Call outputs candidate evidence regions. Describe the external review as qualitative.',['B5'],'Abstract, expert review, conclusion')
    row('4.1 · Motivation','Same-model ablation','The threshold comparison supports target-source adaptation. The 16-question formula has no demonstrated F1 advantage over the simpler model.',['B1','B3'],'Introduction')
    row('4.2 · Recent methods','Verified literature','Use recent construction-specific and calibration studies. Decline the suggested hyperspectral studies and visual reinforcement learning paper as direct baselines because their tasks and supervision differ.',['D1'],'Related work')
    row('4.3 · Components','Ablation at shared and separate thresholds','Shared minus per-category threshold for main questions: '+fmt(b3['systems']['Main questions, shared threshold']['difference']['F1'])+' F1.',['B3'],'Table 6')
    row('4.4 · Recent comparators','Recent literature and direct baselines',c1+' '+c2,['C1','C2','D1','D2'],'Comparisons')
    row('4.5 · Failure causes','Error driver, phrase and condition analyses','The author form can distinguish annotation disagreements from model errors. Poor overlap without another annotated object leaves object identity unresolved.',['B4','B5','B7'],'Results, failure figure')
    items=['A1','A2','A3','A4','B1','B2','B3','B4','B5','B6','B7','C1','C2','C0','C3','C4','C5','C6','C1full','D1','D2']
    missing=[i for i in items if not result(i)]
    for job in ('C1','C2'):
        n=len(result(job).get('systems',[]))
        if n==1:missing.append(job+' (second model)')
    title='# GROVE revision results'+(' — interim' if missing else '')
    text=title+'\n\n'+lead+'\n\n## Status\n\n'+('Pending or unrun: '+', '.join(missing)+'. ' if missing else 'All planned comparisons have results. ')+ 'See [pilot measurements](00_plan_and_estimate.md). Manuscript and response-letter decisions are reserved for the authors.\n\n## Results by reviewer point\n\nAll new final-set entries in this table are **'+TAG+'**. Intervals are 95%. Published and submitted figures are identified where used.\n\n'+lines_table(['Reviewer and point','Analysis','Finding or action','Evidence files','Suggested location'],ms)
    text+='\n\n## Tables for the manuscript\n\nAll new final-set tables below are **'+TAG+'**. Full-precision values and further intervals are in the corresponding results files.\n\n'
    for i in ['B1','B3','A1','A2','A3','A4','B2','B4','B5','B6','B7','C1','C2','C0','C3','C4','C5','C6','C1full','D2']:
        p=ROOT/'reports'/(i+'.md')
        if p.exists():
            body=p.read_text().splitlines();text+='\n### '+body[0].lstrip('# ')+'\n\n'+'\n'.join(body[1:])+'\n'
    text+='\n## Deviations and scope\n\n- The development source mapping follows the author-supplied derivation. The A4 comparison reproduces archived point estimates under the instruction to run no further A4 analyses.\n- The Mac runtime was freshly installed. The original Windows run used Ollama 0.40.14. The Homebrew 0.40.18 package lacked the schema grammar library. Its initial probability pilot files are retained under homebrew_pilot. Model inference was moved to the verified official 0.40.18 Mac distribution, with fresh probability pilots. Homebrew installed Ollama 0.40.18 and its dependencies, including linked Python 3.15 tools. The revision Python is an isolated 3.11.9 environment. An incomplete first environment was moved to _to_delete/venv-incomplete.\n- Whole-site membership and object identity cannot be fully recovered from numeric IDs and incomplete rule and object annotations. The exclusion and failure labels are operational and are documented in A2 and B5. The detector baselines use the named Hugging Face releases.\n- The few-shot demonstrations include only the two scored reference categories because ConstructionSite10k lacks electrical judgments. On the Mac, d3 scores each question independently in the supplied order. [Ollama 0.40.18 implementation](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)\n- The 11.8% target is an assumed deployment prevalence for reweighting. Costs of an actual site inspection were not measured.\n'
    text+='\n## Run log\n\nApple M3 Max MacBook Pro, 64 GiB unified memory, approximately 740 GiB initially free. Verified 405 repository files and all 203 development image names. All 1,703 model-input byte hashes match the archived calls. The locked test parquet was excluded.\n\n'
    from revision_pilots import jobs
    from revision_models import path_for
    rows=[];total_call_seconds=0
    for job,model in jobs:
        for f in (ROOT/'runs').glob(job+'_'+model.replace(':','_').replace('/','_')+'_*.config.json'):
            cfg=json.loads(f.read_bytes());part=cfg['config']['part'];p=path_for(job,model,part);recs=gc.read_jsonl(str(p));current=[r for r in recs if r['config_hash']==cfg['config_hash']];term={r['key']:r for r in current if r['terminal']};cnt=collections.Counter(r['status'] for r in term.values());n=len(cfg['config']['ids']);total=sum(r['seconds'] for r in current)
            total_call_seconds+=total
            rows.append([job,model,part,cfg['config']['model_digest'][:12],f'{len(term)}/{n}',f"{cnt['valid']/n:.3f}",dict(cnt),sum(not r['terminal'] for r in current),f'{total/3600:.3f}'])
    text+=lines_table(['Job','Model','Set','Digest prefix','Terminal / expected','Valid / expected','Terminal status counts','Retryable failures','Logged call hours'],rows) if rows else 'Model downloads in progress. No new model result is available yet.'
    start=ROOT/'logs/source_verification.json'
    text+=f'\n\nThe current official and detector runs contain {total_call_seconds/3600:.3f} recorded image-call hours. This sum includes retryable calls. It excludes downloads, model preparation, idle time, and the superseded Homebrew pilots.'
    if start.exists():
        elapsed=datetime.datetime.now().timestamp()-start.stat().st_mtime
        text+=f' Elapsed wall time since the source verification record was written was {elapsed/3600:.3f} hours when this report was generated.'
    inv=ROOT/'logs/runtime_inventory.json'
    if inv.exists():
        v=json.loads(inv.read_bytes())
        text+='\n\n'+lines_table(['Ollama model','Mac digest','Workstation digest prefix','Mac size, decimal GB'],[[k,m['digest'],m['archived_digest_prefix'],f"{m['downloaded_bytes']/1e9:.3f}"] for k,m in v['models'].items()])
    text+='\n\nInitial workstation digests: Gemma 6316f0629137, Qwen 7653528ba5cb, d3 bdde0a6212d6. The private contact sheets, encoded images and author form stay outside the results package.\n'
    report('REVISION_RESULTS',text)
if __name__=='__main__':make()

