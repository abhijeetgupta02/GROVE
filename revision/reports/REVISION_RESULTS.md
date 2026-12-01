# GROVE revision results

**post hoc (revision, Mac).** GROVE raised 22.8 category alarms per 100 hazard-free images, compared with 71.6 for fixed Gemma answers and 38.2 for three-shot Gemma. Micro-F1 was 0.702, 0.642 and 0.707, respectively. GROVE minus few-shot was −0.004 [−0.033, +0.025] in micro-F1 and −15.4 [−20.4, −10.5] in false alarms per 100. The paired recall difference was −0.108 [−0.145, −0.072]. The score-and-threshold procedure transferred across d3, Gemma and Qwen. GROVE uses d3 probabilities directly on the standard grid and grounds each reported category with a supporting phrase and an evidence box. Qwen’s native boxes achieved comparable F1 at IoU 0.5 on violation-positive images. [Paired comparisons](../results/C2_geometry_C3_paired_C6_sensitivity.json) · [Threshold sensitivity](C1_logodds.md) · [Native coordinates](C4.md)

## Status

C1full and its log-odds sensitivity are complete. One author completed the B4 review of 60 sampled false alarms and 40 sampled misses. The question-order study used the completed ten-image calibration pilot. [Question order](C5_order.md)

## Remaining author work

1. Approve the examples and interpretation for the manuscript’s error analysis.
2. Incorporate the approved passages, tables, captions and fire-door citation from the [manuscript change list](../drafts/manuscript_changes.md) into the manuscript source.
3. Fill the [response letter](../drafts/response_to_reviewers.md) with final manuscript line numbers and obtain coauthor sign-off before submission.

## Results by reviewer point

All new final-set entries in this table are **post hoc (revision, Mac)**. Intervals are 95%. Published and submitted figures are identified where used.

| Reviewer and point | Analysis | Finding or action | Evidence files | Suggested location |
|---|---|---|---|---|
| 1.1 · Novelty | Same-model threshold ablation; literature | Target-fit main questions gained 0.077 [0.052, 0.104] F1 over 0.5. Connect fewer alarms, transfer across three models and a grounded region for each reported category. | [B3](B3.md), [D1](D1_literature.md) | Introduction, contributions |
| 1.2 · Added questions | Score and threshold variants | Full formula minus main-question F1 -0.013 [-0.031, 0.005]. Logistic regression minus main questions 0.023 [-0.002, 0.046]. | [B3](B3.md) | Table 6, Discussion |
| 1.3 · Hazard definitions | Model cues and author review | Missing vest was the strongest cue in 121 of 176 false-positive category decisions. One author attributed all 60 sampled false alarms to conditions outside the dataset rules. | [B4](B4.md), [Author review](B4_author_review.md) | Methods, Results 4.3 |
| 1.4 · Evidence reliability | Conditional top box and pointing | Among 370 true-positive decisions, fraction without a correct box 0.351 [0.303, 0.401]. | [B5](B5.md) | Table 8, Figure 6 |
| 1.5 · Dataset construction | Literature and source analysis | Discuss annotation rules, missing categories and site identification. Cite the fire-door dataset once for annotation criteria and decline the air-handling-unit study. | [A2](A2.md), [A4](A4.md), [D1](D1_literature.md), [D2](D2.md) | Related work, limitations |
| 1.6 · Cost and generalization | Timing and subgroup estimates | Warmed pipeline mean 19.124 seconds (20 images); nighttime recall 0.389 [0.263, 0.528]. | [B6](B6.md), [B7](B7.md) | Table 9, limitations |
| 2.1 · Keywords | Text only, no experiment | Reduce the seven keywords to four, for example construction safety, visual inspection, vision–language models and decision thresholds. |  | Keywords |
| 2.2 · Contributions | Text only, no experiment | Describe the testable decision procedure and separate its measured effects from its evidence-box mechanism. | [B3](B3.md) | Introduction |
| 2.3 · Development transfer | Source derivation; threshold transfer; histograms | Development main-question thresholds gave final F1 0.567 [0.541, 0.591]. The source rule confounds origin with label in non-generated development photos. | [A4](A4.md), [B3](B3.md), [B4](B4.md) | Results 4.2–4.3 |
| 2.4 · Label mismatch | Score drivers and author review | In the unblinded review, most sampled false alarms concerned missing vests in daylight or edge exposure below 3 m. | [B4](B4.md), [Author review](B4_author_review.md) | Abstract, Methods, Results |
| 2.5 · Detector baselines | GroundingDINO and OWLv2 | IDEA-Research/grounding-dino-tiny F1 0.543 [0.510, 0.575]. google/owlv2-base-patch16-ensemble F1 0.562 [0.530, 0.593]. | [C2](C2.md) | Identification and grounding tables |
| 2.6 · Future work | Text only, no experiment | State scope for site-held-out evaluation, independent electrical labels, and human verification of boxes. | [A2](A2.md), [B5](B5.md), [B7](B7.md) | Conclusion |
| 3.1.1 · Literature-supported gap | Primary literature review | Prior work measures rule selection, text agreement and box overlap. Frame the narrower question around target-source operating points in matched model comparisons. | [D1](D1_literature.md), [D2](D2.md) | Introduction |
| 3.1.2 · Research question | Text only, no experiment | Ask how target-fit versus fixed decisions trade off misses and alert burden within and across models. | [B3](B3.md), [C1](C1.md) | Introduction |
| 3.1.3 · Primary contribution | Text only, no experiment | Lead with GROVE’s alert burden, scoring transfer and category-linked evidence boxes. Describe privacy as a property of local execution. | [B3](B3.md), [C1](C1.md) | Title, abstract, conclusion |
| 3.1.4 · Formula support | Ablation and evidence quality | Full minus main-question F1 -0.013 [-0.031, 0.005]. Fact scores choose phrases for subsequent localization. | [B3](B3.md), [B5](B5.md) | Contributions, Table 6 |
| 3.2.1 · Matched probability control | Same visual questions, same label budget | gemma4:31b F1 0.669 [0.640, 0.699]. qwen3.5:27b F1 0.698 [0.665, 0.730]. | [C1](C1.md) | Main results |
| 3.2.2 · Comparable effort | Few-shot Gemma and pretrained equipment detector | Few-shot F1 0.707 [0.677, 0.734]. Equipment detector F1 0.585 [0.544, 0.623]. A new low-rank adaptation study changes training and hyperparameter budgets; limit claims to the controls actually evaluated. | [C3](C3.md), [C6](C6.md) | Baselines, limitations |
| 3.2.3 · Source and label shift | Source count, generated-image exclusion, score transfer | Kaggle 0/96 hazard-positive, Google Images 78/78, Gemini 27/29. Development GROVE F1 was 0.786 with generated images and 0.742 without them (archived point estimates). | [A4](A4.md), [B3](B3.md), [B4](B4.md) | Dataset and limitations |
| 3.2.4 · Leakage and pools | Difference hashes, embeddings, pool probe and exclusions | Zero cross-set hash flags. There were 80 calibration–final cosine flags. After exclusion GROVE minus single-pass F1 0.067 [0.036, 0.097]. On 674 main-pool images the difference was 0.135 [0.092, 0.180]. | [A2](A2.md), [A3](A3.md) | Sampling and sensitivity analyses |
| 3.2.5 · Prevalence | Weighted fitting on calibration; final curves | At 11.8% prevalence, refitted GROVE precision 0.463 [0.400, 0.547], recall 0.571 [0.528, 0.614], and category alerts per 100 14.772 [12.580, 16.996]. | [B2](B2.md) | Table 5, operating curves |
| 3.2.6 · Threshold uncertainty | Two-sample grouped bootstrap | GROVE minus fixed Gemma interval changes from 0.060 [0.030, 0.091] to 0.060 [0.022, 0.089]. | [B1](B1.md) | Statistics, Table 4 |
| 3.2.7 · Degenerate confidence | Matched recall and probability controls | At GROVE’s recall, Gemma token-score precision was 0.678 and GROVE precision was 0.671. Include both the primary and wider threshold grids. [Precision and false alarms across recall](B2_probability_curves_both.md). gemma4:31b F1 0.669 [0.640, 0.699]. qwen3.5:27b F1 0.698 [0.665, 0.730]. | [B2](B2.md), [C1](C1.md) | Section 4.6 |
| 3.2.8 · Annotation and model selection | Text only except generated-image sensitivity | Disclose 21 double-annotated images, 54 matched pairs including unscored categories, 12 ambiguous boxes and five boxes with no directly visible hazard, development model selection and qualitative unblinded expert review. Retain the three-category development selection caveat. | [A4](A4.md) | Methods, limitations, Appendix C |
| 3.3.1 · Box faithfulness | Top-box audit; native coordinate prompts | Pointing fraction 0.697 [0.649, 0.745]. A matched box supplies a possible region, not proof of causal faithfulness. At IoU 0.5 on positive images, native Qwen minus GROVE was +0.020 [−0.013, +0.054] and native Gemma minus GROVE was −0.265 [−0.303, −0.226]. | [B5](B5.md), [C4](C4.md) | Table 8, wording of explainability |
| 3.3.2 · Electrical scope | Text only, no experiment | Only 24 positive development pairs have electrical labels. There is no independent electrical test here. |  | Abstract, Figure 1, conclusion |
| 3.3.3 · Practical limitations | Condition-specific results and cost | Fall F1 0.440 [0.351, 0.527], nighttime recall 0.389 [0.263, 0.528]. | [B6](B6.md), [B7](B7.md) | Abstract, Table 5, limitations |
| 3 minor · Duplicate 71.6 | Independent counts | 179 category alarms / 250 violation-free calibration images and 358 / 500 final. Both equal 71.600 per 100. | [A1](A1.md) | Table 4 note |
| 3 minor · Decision models | Text only, no experiment | Define a model that scores constrained alternatives; cite the frozen model cards in the submitted references and disclose unavailable training details rather than guessing. |  | Models, Table 1 |
| 3 minor · Question order/context | Reversed and seeded shuffled requests | All 160 question probabilities agreed across original, reversed and shuffled orders on ten calibration images. | [C5 pilot](C5_order.md) | Sensitivity appendix |
| 3 minor · Chen and Zou; closed model | Published rule-by-rule comparison | Their Gemini five-shot rule-1 precision / recall were 0.256 / 0.817, versus 0.729 / 0.794 for GROVE on a different split. A closed-model run would require external image transfer outside this local protocol. | [D2](D2.md) | Related work, limitations |
| 3 minor · References | Literature review | Replace tangential background references with direct inspection, token scoring, confidence and prevalence work. | [D1](D1_literature.md) | Related work |
| 3 minor · Terminology | Text only, no experiment | Call outputs candidate evidence regions. Describe the external review as qualitative. | [B5](B5.md) | Abstract, expert review, conclusion |
| 4.1 · Motivation | Same-model ablation | The threshold comparison supports target-source adaptation. The 16-question formula has no demonstrated F1 advantage over the simpler model. | [B1](B1.md), [B3](B3.md) | Introduction |
| 4.2 · Recent methods | Verified literature | Use recent construction-specific and calibration studies. Decline the suggested hyperspectral studies and visual reinforcement learning paper as direct baselines because their tasks and supervision differ. | [D1](D1_literature.md) | Related work |
| 4.3 · Components | Ablation at shared and separate thresholds | Shared minus per-category threshold for main questions: -0.025 [-0.049, -0.001] F1. | [B3](B3.md) | Table 6 |
| 4.4 · Recent comparators | Recent literature and direct baselines | gemma4:31b F1 0.669 [0.640, 0.699]. qwen3.5:27b F1 0.698 [0.665, 0.730]. IDEA-Research/grounding-dino-tiny F1 0.543 [0.510, 0.575]. google/owlv2-base-patch16-ensemble F1 0.562 [0.530, 0.593]. | [C1](C1.md), [C2](C2.md), [D1](D1_literature.md), [D2](D2.md) | Comparisons |
| 4.5 · Failure causes | Error driver, phrase and condition analyses | Of 40 sampled misses, the author judged 27 to be model errors, 9 unclear and 4 dataset label errors. Poor overlap without another annotated object leaves object identity unresolved. | [B4 author review](B4_author_review.md), [B5](B5.md), [B7](B7.md) | Results, failure figure |

## Tables for the manuscript

All new final-set tables below are **post hoc (revision, Mac)**. Full-precision values and further intervals are in the corresponding results files.


### Threshold-fitting uncertainty


post hoc (revision, Mac). Calibration and final near-copy groups were redrawn independently 4,000 times. Each draw repeats the archived two-round threshold search on calibration and evaluates both systems and the same fixed single-pass baseline on one paired final resample. The point estimate uses the original 500 and 1,000 images.

| System | Fixed F1 | Refit F1 | Fixed difference vs single-pass | Refit difference vs single-pass |
|---|---|---|---|---|
| GROVE | 0.702 [0.670, 0.733] | 0.702 [0.663, 0.732] | 0.060 [0.030, 0.091] | 0.060 [0.022, 0.089] |
| main_question | 0.715 [0.685, 0.746] | 0.715 [0.674, 0.746] | 0.073 [0.045, 0.102] | 0.073 [0.037, 0.103] |

GROVE minus the main questions with threshold refitting was -0.013 [-0.040, 0.015].

### Score and threshold ablation


post hoc (revision, Mac). All new settings were chosen on calibration. The mean uses all in-category questions, reversing the protective Fall question to put it in the risk direction. The maximum uses violation facts only. Logistic regression uses the 16 raw probabilities, an intercept and L2 regularization selected by held-out log loss in five grouped calibration folds. Thresholds were fit on all 500 calibration images after refitting the regression.

| System | Fall / equipment thresholds | Micro-F1 | Fall F1 | Equipment F1 | False alarms per 100 | Difference in micro-F1 vs main |
|---|---|---|---|---|---|---|
| Main questions, refit | 0.860 / 0.660 | 0.715 [0.685, 0.746] | 0.422 [0.333, 0.502] | 0.783 [0.752, 0.813] | 25.000 [20.925, 29.317] | 0.000 [0.000, 0.000] |
| Main questions, 0.5 | 0.500 / 0.500 | 0.638 [0.610, 0.665] | 0.368 [0.312, 0.422] | 0.762 [0.732, 0.791] | 67.200 [60.757, 73.726] | -0.077 [-0.104, -0.052] |
| Main questions, development thresholds | 0.160 / 0.580 | 0.567 [0.541, 0.591] | 0.279 [0.236, 0.323] | 0.769 [0.740, 0.799] | 80.000 [73.596, 86.275] | -0.149 [-0.175, -0.123] |
| Mean of category questions | 0.860 / 0.560 | 0.707 [0.675, 0.737] | 0.327 [0.232, 0.422] | 0.768 [0.737, 0.797] | 29.600 [25.519, 33.865] | -0.008 [-0.029, 0.011] |
| Maximum violation fact | 0.940 / 0.860 | 0.667 [0.635, 0.698] | 0.393 [0.299, 0.484] | 0.716 [0.684, 0.747] | 39.400 [34.747, 44.269] | -0.048 [-0.075, -0.022] |
| Submitted formula | 0.860 / 0.800 | 0.702 [0.670, 0.733] | 0.440 [0.351, 0.527] | 0.760 [0.727, 0.791] | 22.800 [18.856, 26.955] | -0.013 [-0.031, 0.005] |
| Main questions, shared threshold | 0.780 / 0.780 | 0.690 [0.658, 0.722] | 0.457 [0.384, 0.527] | 0.775 [0.742, 0.807] | 22.200 [18.323, 26.122] | -0.025 [-0.049, -0.001] |
| Submitted formula, shared threshold | 0.820 / 0.820 | 0.697 [0.665, 0.728] | 0.479 [0.398, 0.558] | 0.760 [0.727, 0.792] | 23.400 [19.312, 27.668] | -0.018 [-0.038, 0.001] |
| Logistic regression | 0.340 / 0.340 | 0.738 [0.705, 0.768] | 0.380 [0.284, 0.474] | 0.803 [0.773, 0.830] | 24.400 [20.682, 28.393] | 0.023 [-0.002, 0.046] |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422. Full paired differences for every metric are in the JSON.

| Question | Fall coefficient | Equipment coefficient |
|---|---|---|
| Fall_Hazard | 4.825 | -0.158 |
| f_fall_edge | -0.033 | 0.537 |
| f_fall_opening | -0.193 | -1.026 |
| ok_fall_protected | -4.550 | 0.763 |
| Electrocution_Hazard | 1.192 | 1.312 |
| f_elec_wire | -1.018 | 1.181 |
| f_elec_lines | 2.725 | -0.418 |
| ok_elec_testing | -0.804 | -3.634 |
| PPE_Violation | -1.313 | 2.101 |
| f_worker | -0.450 | 4.258 |
| f_ppe_nohat | -0.218 | 2.883 |
| f_ppe_novest | -0.203 | 1.220 |
| f_ppe_noeye_glove | -1.154 | -0.803 |
| Housekeeping_Storage | 0.105 | 0.649 |
| f_house_trip | -2.645 | -0.274 |
| f_house_debris | 1.497 | -1.271 |

| Category | Intercept | Inverse regularization |
|---|---|---|
| Fall_Hazard | -2.439 | 10.000 |
| PPE_Violation | -7.332 | 10.000 |

### Table 4 false alarms


post hoc (revision, Mac). An alarm counts one flagged category on an image free of both scored violations. An image can contribute two alarms.

| Set | Alarms | Violation-free images | Images with any alarm | Per 100 [95% interval] |
|---|---|---|---|---|
| calibration | 179 | 250 | 142 | 71.600 [62.698, 80.460] |
| final | 358 | 500 | 274 | 71.600 [65.163, 78.253] |

The two rates coincide. The numerator and denominator both double on the final set. Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### Cross-set image similarity


post hoc (revision, Mac). We recomputed 256-bit difference hashes on the actual encoded inputs and used cosine similarity of unit-normalized OpenAI ViT-B-32 embeddings. A pair was flagged at hash distance at most 66 or cosine strictly above 0.95. The upstream metadata contains split names and numeric image IDs without a site, video, or sequence identifier. Same-site photographs from different viewpoints may remain.

| Sets | Compared | Hash flags | Cosine flags | Largest cosine |
|---|---|---|---|---|
| development vs calibration | 101500 | 0 | 0 | 0.884 |
| development vs final | 203000 | 0 | 0 | 0.887 |
| calibration vs final | 500000 | 0 | 80 | 0.985 |

Removing every final image with either cross-set flag excluded 55 images and retained 945. This conservative rule uses no final labels.

| System | Micro-F1 [95% interval] | False alarms per 100 [95% interval] |
|---|---|---|
| GROVE | 0.696 [0.663, 0.727] | 23.395 [19.432, 27.515] |
| main_question | 0.702 [0.670, 0.734] | 25.466 [21.397, 29.832] |
| single_pass | 0.629 [0.600, 0.657] | 73.085 [66.469, 79.719] |

GROVE minus single-pass after exclusion: 0.067 [0.036, 0.097]. All flagged pairs are listed in A2.json. The 40 most similar cross-set pairs are in the private contact sheet.

### Same-pool sensitivity


post hoc (revision, Mac). Membership comes from the archived split identifiers and agrees with the sampling log. Thresholds were held at their submitted values. The calibration row reuses threshold-fitting data. The positive fraction changes when the top-up is excluded, which also affects F1.

| Set | Main pool | Positive / negative | System | Micro-F1 [95% interval] | False alarms per 100 [95% interval] |
|---|---|---|---|---|---|
| calibration | tuning_sample | 61 / 250 | GROVE | 0.539 [0.443, 0.624] | 20.000 [14.785, 25.610] |
| calibration | tuning_sample | 61 / 250 | main_question | 0.541 [0.449, 0.624] | 23.200 [17.577, 29.034] |
| calibration | tuning_sample | 61 / 250 | single_pass | 0.365 [0.298, 0.432] | 71.600 [63.137, 80.460] |
| final | validation | 174 / 500 | GROVE | 0.577 [0.522, 0.630] | 22.800 [18.864, 26.782] |
| final | validation | 174 / 500 | main_question | 0.570 [0.515, 0.625] | 25.000 [21.010, 29.194] |
| final | validation | 174 / 500 | single_pass | 0.441 [0.397, 0.485] | 71.600 [65.286, 78.069] |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

## Image-only pool prediction

Five grouped calibration folds gave area under the receiver operating characteristic curve 0.662 [0.612, 0.711] and balanced accuracy 0.626 [0.580, 0.669]. Intervals resample held-out predictions by group and condition on the fitted folds. This is moderate, above-chance discrimination, with considerable overlap between pools. Every top-up image was positive, so this probe may detect violation-related image content rather than a collection artifact.

### Development image source


Source was derived using the author-supplied rule. Gemini uses AI_TAGGED. Among other images, any annotation box gives Google Images, and zero boxes gives Kaggle. The hazard flag includes all seven annotation categories.

| Source | Any hazard | No hazard |
|---|---|---|
| Kaggle | 0 | 96 |
| Google Images | 78 | 0 |
| Gemini | 27 | 2 |

Source and hazard presence are fully confounded outside the generated images. Source-specific performance cannot identify an independent source effect. The calibration and final photographs both come from ConstructionSite10k, so this particular source–label confound does not apply to the headline results. Development-based model selection may still affect transfer.

| System | All 203, micro-F1 | Excluding Gemini, 174, micro-F1 |
|---|---|---|
| GROVE | 0.786 | 0.742 |
| Main-question model | 0.752 | 0.712 |
| single-pass | 0.685 | 0.688 |

These are the archived development estimates from experiments 15 and 26. The development single-pass comparator was qwen3.5:27b. Threshold fitting used grouped cross-validation on each respective development set. The saved experiment 26 table contains point estimates only. Per the source-mapping instruction, no new analysis was run for this comparison.

### Prevalence and operating points


post hoc (revision, Mac). These plots extend the archived precision–recall figures with false alarms per 100 images free of both violations and signed-confidence curves. Markers show the frozen balanced-calibration operating points. In the pooled panels, the curves sweep one common threshold and the markers can lie off the curves because the chosen thresholds differ by category.

![Precision and false alarms by recall](B2_operating_points.png)

## Thresholds fit for 11.8 percent violation prevalence

| System | Fall / equipment thresholds | Weighted precision | Weighted recall | Category alerts per 100 images |
|---|---|---|---|---|
| GROVE | 0.980 / 0.860 | 0.463 [0.400, 0.547] | 0.571 [0.528, 0.614] | 14.772 [12.580, 16.996] |
| main_question | 0.980 / 0.880 | 0.654 [0.558, 0.776] | 0.467 [0.424, 0.510] | 8.557 [7.173, 10.081] |
| gemma4:31b signed | 0.960 / 0.920 | 0.271 [0.239, 0.308] | 0.616 [0.575, 0.658] | 27.299 [24.134, 30.560] |
| qwen3.5:27b signed | 0.960 / 0.860 | 0.298 [0.263, 0.339] | 0.638 [0.596, 0.679] | 25.643 [22.639, 28.717] |
| gemma4:31b token probability | 0.980 / 0.980 | 0.205 [0.185, 0.229] | 0.807 [0.774, 0.842] | 47.176 [42.579, 52.059] |
| qwen3.5:27b token probability | 0.980 / 0.740 | 0.554 [0.477, 0.651] | 0.543 [0.501, 0.587] | 11.760 [9.971, 13.590] |
| Gemma fixed answers | Fixed | 0.144 [0.133, 0.156] | 0.933 [0.910, 0.955] | 77.547 [71.896, 83.428] |

The same 11.8% image prevalence weights were used to fit thresholds on calibration and evaluate the frozen choices on final. The expected number of category alerts can exceed the number of alerted images.

## Precision at matched recall

| System | Scope | At GROVE recall | At 0.500 | At 0.700 | At 0.900 |
|---|---|---|---|---|---|
| GROVE | Micro | 0.671 [0.627, 0.721] | 0.826 [0.772, 0.893] | 0.696 [0.634, 0.759] | 0.500 [0.459, 0.561] |
| GROVE | Fall_Hazard | 0.447 [0.366, 0.554] | 0.440 [0.342, 0.553] | 0.366 [0.258, 0.464] | 0.252 [0.202, 0.306] |
| GROVE | PPE_Violation | 0.729 [0.689, 0.773] | 0.933 [0.871, 0.973] | 0.820 [0.753, 0.867] | 0.645 [0.579, 0.702] |
| main_question | Micro | 0.658 [0.616, 0.703] | 0.833 [0.761, 0.896] | 0.683 [0.625, 0.731] | 0.505 [0.466, 0.546] |
| main_question | Fall_Hazard | 0.405 [0.333, 0.565] | 0.403 [0.307, 0.532] | 0.324 [0.248, 0.425] | 0.229 [0.160, 0.293] |
| main_question | PPE_Violation | 0.781 [0.733, 0.832] | 0.954 [0.914, 0.986] | 0.848 [0.801, 0.900] | 0.664 [0.620, 0.729] |
| gemma4:31b signed | Micro | 0.505 [0.475, 0.655] | 0.636 [0.597, 0.675] | 0.505 [0.477, 0.673] | 0.505 [0.465, 0.536] |
| gemma4:31b signed | Fall_Hazard | 0.414 [0.251, 0.509] | 0.283 [0.232, 0.505] | 0.283 [0.230, 0.337] | 0.187 [0.081, 0.225] |
| gemma4:31b signed | PPE_Violation | 0.598 [0.561, 0.654] | 0.691 [0.648, 0.733] | 0.691 [0.643, 0.733] | 0.598 [0.561, 0.636] |
| qwen3.5:27b signed | Micro | 0.517 [0.484, 0.549] | 0.578 [0.490, 0.621] | 0.517 [0.485, 0.549] | 0.480 [0.437, 0.507] |
| qwen3.5:27b signed | Fall_Hazard | 0.268 [0.211, 0.331] | 0.268 [0.208, 0.331] | 0.241 [0.194, 0.293] | 0.177 [0.087, 0.267] |
| qwen3.5:27b signed | PPE_Violation | 0.630 [0.594, 0.727] | 0.697 [0.656, 0.883] | 0.697 [0.654, 0.738] | 0.630 [0.575, 0.669] |
| gemma4:31b token probability | Micro | 0.678 [0.617, 0.725] | 0.838 [0.789, 0.906] | 0.685 [0.639, 0.758] | 0.466 [0.411, 0.521] |
| gemma4:31b token probability | Fall_Hazard | 0.472 [0.305, 0.683] | 0.383 [0.272, 0.617] | 0.266 [0.212, 0.381] | 0.181 [0.150, 0.249] |
| gemma4:31b token probability | PPE_Violation | 0.771 [0.701, 0.823] | 0.912 [0.861, 0.950] | 0.834 [0.776, 0.885] | 0.626 [0.558, 0.689] |
| qwen3.5:27b token probability | Micro | 0.509 [0.478, 0.547] | 0.577 [0.532, 0.619] | 0.513 [0.482, 0.560] | 0.407 [0.359, 0.452] |
| qwen3.5:27b token probability | Fall_Hazard | 0.336 [0.251, 0.421] | 0.297 [0.235, 0.414] | 0.260 [0.201, 0.337] | 0.203 [0.123, 0.252] |
| qwen3.5:27b token probability | PPE_Violation | 0.786 [0.745, 0.837] | 0.963 [0.916, 0.987] | 0.853 [0.808, 0.905] | 0.644 [0.566, 0.716] |

Read-outs take the highest precision attained at or above each target recall, recomputing GROVE recall and each curve within every draw. These describe final-set curves and do not define deployment thresholds. Fixed binary answers yield one operating point, so no sweep or arbitrary matched-recall estimate exists for them. Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### Score transfer and errors


post hoc (revision, Mac). The figure shows the distribution of saved scores within each annotated label. False alarms below include an incorrect category on an image that has another scored violation. They use a different denominator from alarms per 100 violation-free images. The two source datasets apply different rules. These counts identify candidates for inspection and cannot establish the cause of a label disagreement.

![Score distributions](B4_distributions.png)

| Category | Highest violation fact | False alarms |
|---|---|---|
| Fall_Hazard | f_fall_edge | 18 |
| Fall_Hazard | f_fall_opening | 36 |
| PPE_Violation | f_ppe_noeye_glove | 1 |
| PPE_Violation | f_ppe_nohat | 0 |
| PPE_Violation | f_ppe_novest | 121 |

| Illumination | Images | Fall false alarms | Equipment false alarms |
|---|---|---|---|
| normal lighting | 794 | 48 | 99 |
| underexposed | 106 | 1 | 14 |
| overexposed | 42 | 2 | 9 |
| night | 58 | 3 | 0 |

| Set | Category | Median negative score | Median positive score |
|---|---|---|---|
| Development | Fall_Hazard | 0.012 | 0.562 |
| Development | PPE_Violation | 0.068 | 0.836 |
| Calibration | Fall_Hazard | 0.396 | 0.879 |
| Calibration | PPE_Violation | 0.516 | 0.930 |
| Final | Fall_Hazard | 0.334 | 0.850 |
| Final | PPE_Violation | 0.520 | 0.934 |

The development negatives often receive lower scores than negatives from the target source. This observed distribution shift helps explain why the low development thresholds produce false alarms after transfer. The images do not identify how much of that shift is due to label policy, source, or scene content.

| Lighting | Category | Category-negative images | False reports | Fraction flagged [95% interval] |
|---|---|---|---|---|
| Night | Fall_Hazard | 57 | 3 | 0.053 [0.000, 0.121] |
| Night | PPE_Violation | 5 | 0 | 0.000 [0.000, 0.000] |
| Other illumination | Fall_Hazard | 848 | 51 | 0.060 [0.045, 0.077] |
| Other illumination | PPE_Violation | 582 | 122 | 0.210 [0.177, 0.243] |

Only night is explicit in the illumination metadata. The other group combines normal, underexposed, and overexposed images.

#### B4 author review

We sampled 60 false alarms and 40 misses from the final set without replacement within each error type (seed 20260422). One author reviewed the images, unblinded to whether each case was a GROVE false alarm or a miss. The author classified all 60 sampled false alarms (100%, 95% Wilson interval 94.0–100.0%) as visible conditions that GROVE's questions treat as violations but ConstructionSite10k's rules exclude (mostly missing vests in daylight and edge exposure below 3 m). [Author review](B4_author_review.md) · [Counts and intervals](../results/B4_author_review.json)

| Author’s judgment for the sampled misses | Cases | Share of 40 misses | 95% Wilson interval |
|---|---:|---:|---:|
| Model error | 27 | 67.5% | 52.0–79.9% |
| Unclear from the image | 9 | 22.5% | 12.3–37.5% |
| Dataset label error | 4 | 10.0% | 4.0–23.1% |

### Localization on correctly reported categories


post hoc (revision, Mac). Among 370 true positive image–category decisions, 0.351 [0.303, 0.401] had no correct top box at intersection over union 0.5. The box centre fell inside a same-category ground-truth box in 0.697 [0.649, 0.745] of decisions, counting missing boxes as failures. All successful 0.5 matches reproduce the archived matching file.

| Top-box outcome | Count |
|---|---|
| correct | 240 |
| loose | 13 |
| low overlap, object unverified | 66 |
| no box | 0 |
| overlaps another annotated box | 51 |

A loose box has overlap from 0.3 to below 0.5. Other-region candidates use the three normalized training-parquet object columns (worker with white hard hat, excavator, rebar) plus other rule boxes. A non-identical box with positive overlap qualifies. This is a wrong-object proxy: overlapping annotations may describe the same person, and the three annotated object types do not cover every visible object. Per-record details include whether a candidate is disjoint from all true target boxes. Low overlap without such a match is explicitly unresolved.

| Phrase | Predicted | Reference | Matched | Conditional box F1 [95% interval] |
|---|---|---|---|---|
| worker on elevated edge | 35 | 33 | 7 | 0.206 [0.086, 0.327] |
| worker without safety vest | 365 | 398 | 176 | 0.461 [0.417, 0.505] |
| worker without hard hat | 84 | 190 | 56 | 0.409 [0.341, 0.477] |
| open trench or floor opening | 61 | 33 | 1 | 0.021 [0.000, 0.072] |
| worker using power tool | 1 | 0 | 0 | 0.000 [0.000, 0.000] |

Phrase F1 counts predicted boxes and all same-category reference boxes on the image–category pairs where that phrase was issued, including false reports. The power-tool phrase was issued only once, on a category-negative example. Its localization ability on positive examples is unestimated. Missed categories have no issued phrase. The conditional phrase results therefore use a narrower denominator than overall detection F1. Private contact sheet: 30 failures, green for reference, magenta for prediction.

### Workstation cost and performance


post hoc (revision, Mac) analysis of archived RTX A6000 runs. Timings are final-set batch response times. The observed memory maximum is a descriptive measurement.

| System | Seconds per valid image [95% interval] | Peak memory (MiB) | Micro-F1 [95% interval] | False alarms per 100 [95% interval] |
|---|---|---|---|---|
| GROVE | 17.609 [17.345, 17.878] | 32161 | 0.702 [0.670, 0.733] | 22.800 [18.856, 26.955] |
| main_question | 4.467 [4.394, 4.540] | 32150 | 0.715 [0.685, 0.746] | 25.000 [20.925, 29.317] |
| single_pass | 4.758 [4.718, 4.800] | 25352 | 0.642 [0.613, 0.670] | 71.600 [65.163, 78.253] |

The full warmed GROVE pipeline averaged 19.124 seconds across 20 calibration images. This includes grounding. The batch GROVE row above measures the decision step. Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### GROVE performance by inspection condition


post hoc (revision, Mac). Size is the largest labeled scored box as a fraction of image area. Size groups contain only violation-positive images, so their F1 excludes false alarms on violation-free images. Other groups include all sampled images in that condition. Groups with fewer than 30 positive images are descriptive.

| Condition | Scope | Images | Positive images | Positive pairs | Recall [95% interval] | F1 [95% interval] | Interpretation |
|---|---|---|---|---|---|---|---|
| illumination = night | Both categories | 58 | 54 | 54 | 0.389 [0.263, 0.528] | 0.538 [0.394, 0.667] |  |
| illumination = night | Fall | 58 | 1 | 1 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | Descriptive |
| illumination = night | Equipment | 58 | 53 | 53 | 0.396 [0.264, 0.537] | 0.568 [0.418, 0.699] |  |
| illumination = normal lighting | Both categories | 794 | 375 | 382 | 0.777 [0.733, 0.820] | 0.719 [0.685, 0.753] |  |
| illumination = normal lighting | Fall | 794 | 75 | 75 | 0.467 [0.356, 0.581] | 0.443 [0.344, 0.539] |  |
| illumination = normal lighting | Equipment | 794 | 307 | 307 | 0.853 [0.814, 0.893] | 0.784 [0.748, 0.818] |  |
| illumination = overexposed | Both categories | 42 | 19 | 19 | 0.684 [0.471, 0.882] | 0.605 [0.424, 0.760] | Descriptive |
| illumination = overexposed | Fall | 42 | 5 | 5 | 0.400 [0.000, 1.000] | 0.444 [0.000, 0.800] | Descriptive |
| illumination = overexposed | Equipment | 42 | 14 | 14 | 0.786 [0.545, 1.000] | 0.647 [0.439, 0.811] | Descriptive |
| illumination = underexposed | Both categories | 106 | 52 | 53 | 0.736 [0.618, 0.845] | 0.729 [0.623, 0.820] |  |
| illumination = underexposed | Fall | 106 | 14 | 14 | 0.357 [0.100, 0.625] | 0.500 [0.182, 0.737] | Descriptive |
| illumination = underexposed | Equipment | 106 | 39 | 39 | 0.872 [0.757, 0.970] | 0.782 [0.667, 0.869] |  |
| camera_distance = long distance | Both categories | 46 | 18 | 18 | 0.722 [0.500, 0.923] | 0.765 [0.562, 0.917] | Descriptive |
| camera_distance = long distance | Fall | 46 | 4 | 4 | 0.500 [0.000, 1.000] | 0.571 [0.000, 1.000] | Descriptive |
| camera_distance = long distance | Equipment | 46 | 14 | 14 | 0.786 [0.538, 1.000] | 0.815 [0.615, 0.952] | Descriptive |
| camera_distance = mid distance | Both categories | 727 | 363 | 369 | 0.705 [0.655, 0.751] | 0.693 [0.654, 0.731] |  |
| camera_distance = mid distance | Fall | 727 | 83 | 83 | 0.446 [0.337, 0.554] | 0.477 [0.375, 0.571] |  |
| camera_distance = mid distance | Equipment | 727 | 286 | 286 | 0.780 [0.731, 0.826] | 0.750 [0.709, 0.788] |  |
| camera_distance = short distance | Both categories | 227 | 119 | 121 | 0.802 [0.729, 0.868] | 0.719 [0.659, 0.773] |  |
| camera_distance = short distance | Fall | 227 | 8 | 8 | 0.375 [0.000, 0.750] | 0.207 [0.000, 0.400] | Descriptive |
| camera_distance = short distance | Equipment | 227 | 113 | 113 | 0.832 [0.760, 0.898] | 0.780 [0.718, 0.833] |  |
| Size <1% | Both categories | 201 | 201 | 201 | 0.776 [0.716, 0.831] | 0.857 [0.816, 0.893] |  |
| Size <1% | Fall | 201 | 13 | 13 | 0.462 [0.167, 0.750] | 0.480 [0.190, 0.696] | Descriptive |
| Size <1% | Equipment | 201 | 188 | 188 | 0.798 [0.737, 0.855] | 0.885 [0.846, 0.920] |  |
| Size 1% to <10% | Both categories | 200 | 200 | 203 | 0.719 [0.655, 0.782] | 0.772 [0.722, 0.820] |  |
| Size 1% to <10% | Fall | 200 | 32 | 32 | 0.344 [0.179, 0.515] | 0.386 [0.211, 0.540] |  |
| Size 1% to <10% | Equipment | 200 | 171 | 171 | 0.789 [0.724, 0.850] | 0.841 [0.794, 0.882] |  |
| Size 10% or larger | Both categories | 99 | 99 | 104 | 0.654 [0.559, 0.745] | 0.687 [0.615, 0.750] |  |
| Size 10% or larger | Fall | 99 | 50 | 50 | 0.500 [0.365, 0.640] | 0.617 [0.486, 0.729] |  |
| Size 10% or larger | Equipment | 99 | 54 | 54 | 0.796 [0.683, 0.900] | 0.735 [0.633, 0.818] |  |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### C1 model comparison


post hoc (revision, Mac). A score is the yes mass divided by the sum of the yes and no masses available among the first token’s top 20 alternatives. Missing both leaves that category without a prediction. Images with a parsing failure stay in the denominator. The same-tag structured-answer baseline comes from the archived workstation. The fixed 0.5 row holds the Mac model outputs constant, isolating the effect of threshold fitting for the narrow questions. This within-Mac control was specified before either full calibration or final run because both downloaded general-model digests differ from the archive.

| Model | Completion | Micro-F1 | Fall F1 | Equipment F1 | False alarms per 100 |
|---|---|---|---|---|---|
| gemma4:31b | 1.000 | 0.669 [0.640, 0.699] | 0.390 [0.322, 0.457] | 0.769 [0.736, 0.800] | 39.600 [34.388, 45.051] |
| qwen3.5:27b | 1.000 | 0.698 [0.665, 0.730] | 0.325 [0.240, 0.408] | 0.787 [0.756, 0.819] | 19.000 [15.321, 22.970] |

| Model | Paired comparison | Micro-F1 difference | False-alarm difference |
|---|---|---|---|
| gemma4:31b | GROVE minus new | 0.033 [0.003, 0.064] | -16.800 [-22.438, -11.247] |
| gemma4:31b | main_question minus new | 0.046 [0.019, 0.072] | -14.600 [-19.727, -9.456] |
| gemma4:31b | new minus same-model single-pass | 0.027 [0.004, 0.051] | -32.000 [-37.714, -26.446] |
| gemma4:31b | target-fit minus 0.5 on identical Mac token scores | 0.029 [0.013, 0.043] | -19.400 [-22.917, -15.822] |
| qwen3.5:27b | GROVE minus new | 0.004 [-0.023, 0.031] | 3.800 [-0.604, 8.249] |
| qwen3.5:27b | main_question minus new | 0.017 [-0.008, 0.042] | 6.000 [1.968, 10.332] |
| qwen3.5:27b | new minus same-model single-pass | 0.090 [0.062, 0.121] | -52.800 [-59.046, -46.856] |
| qwen3.5:27b | target-fit minus 0.5 on identical Mac token scores | 0.120 [0.092, 0.148] | -48.800 [-54.140, -43.737] |

| Model | Development thresholds applied to | Micro-F1 | False alarms per 100 |
|---|---|---|---|
| gemma4:31b | calibration | 0.609 [0.567, 0.649] | 52.400 [44.231, 60.410] |
| gemma4:31b | final | 0.644 [0.614, 0.672] | 50.800 [45.180, 56.693] |
| qwen3.5:27b | calibration | 0.508 [0.474, 0.540] | 107.600 [97.328, 117.143] |
| qwen3.5:27b | final | 0.505 [0.481, 0.529] | 110.000 [102.429, 117.179] |

| Model | Threshold fit on | Fall | Protective equipment | Electrical |
|---|---|---|---|---|
| gemma4:31b | Calibration | 0.980 | 0.980 | — |
| gemma4:31b | Development | 0.180 | 0.980 | 0.020 |
| qwen3.5:27b | Calibration | 0.920 | 0.640 | — |
| qwen3.5:27b | Development | 0.200 | 0.280 | 0.500 |

Availability of yes and no in the returned top 20 tokens. A single available answer produces a score of 0 or 1.

| Model | Set | Category | Both yes and no | Only yes | Only no | Neither |
|---|---|---|---|---|---|---|
| gemma4:31b | calibration | Fall_Hazard | 444 | 0 | 56 | 0 |
| gemma4:31b | calibration | PPE_Violation | 483 | 1 | 16 | 0 |
| gemma4:31b | development | Fall_Hazard | 120 | 0 | 83 | 0 |
| gemma4:31b | development | Electrocution_Hazard | 82 | 0 | 121 | 0 |
| gemma4:31b | development | PPE_Violation | 147 | 1 | 55 | 0 |
| gemma4:31b | final | Fall_Hazard | 882 | 0 | 118 | 0 |
| gemma4:31b | final | PPE_Violation | 954 | 7 | 39 | 0 |
| qwen3.5:27b | calibration | Fall_Hazard | 500 | 0 | 0 | 0 |
| qwen3.5:27b | calibration | PPE_Violation | 500 | 0 | 0 | 0 |
| qwen3.5:27b | development | Fall_Hazard | 203 | 0 | 0 | 0 |
| qwen3.5:27b | development | Electrocution_Hazard | 203 | 0 | 0 | 0 |
| qwen3.5:27b | development | PPE_Violation | 203 | 0 | 0 | 0 |
| qwen3.5:27b | final | Fall_Hazard | 1000 | 0 | 0 | 0 |
| qwen3.5:27b | final | PPE_Violation | 1000 | 0 | 0 | 0 |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### General-model probability-grid sensitivity

On the standard grid and the wider log-odds grid, respectively, Gemma micro-F1 was 0.669 and 0.720 and Qwen micro-F1 was 0.698 and 0.694. On the wider grid, GROVE minus Gemma was −0.018 [−0.048, +0.013] and GROVE minus Qwen was +0.008 [−0.019, +0.035]. Fitting thresholds on the same Mac main-question outputs provides the within-model control. The archived fixed answers also differ in runtime and model digest. **post hoc (revision, Mac).** [Grid construction and paired estimates](C1_logodds.md)

### Sixteen-question Gemma on both grids

In the sixteen-question control, gemma4:31b supplied the yes/no probabilities for the same GROVE formulas as d3. Both threshold grids were fit on the 500 labeled calibration images and evaluated on the same 1,000 final images. **post hoc (revision, Mac).**

| Calibration grid | Fall / equipment thresholds | Micro-F1 | Fall F1 | Equipment F1 | Recall | Category alarms per 100 hazard-free images | GROVE minus sixteen-question Gemma, micro-F1 |
|---|---|---|---|---|---|---|---|
| Standard | 0.98 / 0.98 | 0.672 [0.642, 0.701] | 0.413 [0.344, 0.481] | 0.758 [0.725, 0.789] | 0.807 [0.773, 0.842] | 40.800 [35.741, 46.155] | +0.030 [+0.000, +0.061] |
| Log-odds sensitivity | 0.999978221 / 0.99081454 | 0.713 [0.681, 0.744] | 0.434 [0.335, 0.525] | 0.767 [0.734, 0.797] | 0.758 [0.721, 0.795] | 27.400 [23.250, 31.623] | −0.011 [−0.040, +0.019] |

Changing only the candidate thresholds gave a paired micro-F1 difference of +0.041 [+0.024, +0.058] (wider minus standard). With both procedures using the wider grid, sixteen-question Gemma minus main-question Gemma was −0.007 [−0.016, +0.002]. The paired interval includes zero. (post hoc (revision, Mac), results/C1full_gemma4_31b.json and results/C1full_logodds.json.) [Calibration choices](../results/C1full_logodds_calibration.json) · [All estimates and paired differences](../results/C1full_logodds.json)

### C2 model comparison


post hoc (revision, Mac). The Hugging Face GroundingDINO tiny checkpoint is the SwinT-OGC family. The workstation used the official GroundingDINO implementation and weights. A top box is evaluated only when the calibrated category score reaches its threshold.

| Model | Completion | Micro-F1 | Fall F1 | Equipment F1 | False alarms per 100 |
|---|---|---|---|---|---|
| IDEA-Research/grounding-dino-tiny | 1.000 | 0.543 [0.510, 0.575] | 0.000 [0.000, 0.000] | 0.580 [0.549, 0.612] | 93.600 [91.279, 95.737] |
| google/owlv2-base-patch16-ensemble | 1.000 | 0.562 [0.530, 0.593] | 0.189 [0.101, 0.279] | 0.597 [0.566, 0.628] | 90.600 [87.148, 93.976] |

| Model | Paired comparison | Micro-F1 difference | False-alarm difference |
|---|---|---|---|
| IDEA-Research/grounding-dino-tiny | GROVE minus new | 0.160 [0.128, 0.193] | -70.800 [-75.050, -66.382] |
| IDEA-Research/grounding-dino-tiny | main_question minus new | 0.173 [0.142, 0.205] | -68.600 [-72.925, -64.031] |
| google/owlv2-base-patch16-ensemble | GROVE minus new | 0.140 [0.107, 0.174] | -67.800 [-72.597, -62.994] |
| google/owlv2-base-patch16-ensemble | main_question minus new | 0.153 [0.122, 0.187] | -65.600 [-70.217, -60.759] |

| Model | Box F1 at 0.5 | Box F1 at 0.3 |
|---|---|---|
| IDEA-Research/grounding-dino-tiny | 0.292 [0.267, 0.318] | 0.296 [0.271, 0.322] |
| google/owlv2-base-patch16-ensemble | 0.011 [0.005, 0.018] | 0.024 [0.015, 0.034] |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

On all 1,000 final images, box F1 at IoU 0.5 was 0.333 for GROVE, 0.292 for GroundingDINO and 0.011 for OWLv2. GROVE’s paired differences were +0.041 [+0.019, +0.065] and +0.323 [+0.291, +0.355], respectively. The checkpoint uses bottom/right square padding before resizing. The archived decoder scales normalized box corners by max(width, height) on both axes and clips them to the original frame. All 5,000 saved phrase boxes lay within the original bounds, including on 987 non-square photographs. All 9,653 interior short-axis coordinates survived an exact float32 round trip through the square side, versus 8,910 through the short side. The model-input and annotation dimensions matched all 1,000 parquet image headers. At IoU 0.5, OWLv2 matched 10 of 894 reference boxes with 958 predictions. On 352 of 412 reported image–category pairs with a reference, its prediction was too small to reach IoU 0.5 even with perfect placement. At IoU 0.3, OWLv2 box F1 was 0.024 [0.015, 0.034] and GROVE minus OWLv2 was +0.328 [+0.296, +0.360]. [OWLv2 coordinate audit](C2_owlv2_boxfix.md) **post hoc (revision, Mac).** [Geometry check and paired intervals](../results/C2_geometry_C3_paired_C6_sensitivity.json)

### Mac and workstation agreement


post hoc (revision, Mac). The seeded 100-image samples were compared on identical image bytes. Agreement is evaluated on paired valid answers. Gemma includes three original category decisions, and d3 uses the two target-category decision thresholds.

| Model | Set | Images | Paired valid | Category agreement | All categories agree | Mean absolute probability difference |
|---|---|---|---|---|---|---|
| gemma4:31b | final | 100 | 100 | 0.917 [0.883, 0.947] | 0.770 [0.680, 0.850] | Binary answers |
| d3:27b | calibration | 100 | 100 | 0.985 [0.960, 1.000] | 0.980 [0.950, 1.000] | 0.010 [0.010, 0.011] |

Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

### Few-shot single-pass Gemma


post hoc (revision, Mac). Three calibration demonstrations used only the two categories supplied by the dataset. Example identifiers: 0012241, 0011376, 0009387. The final query retained the original three-category schema. Micro-F1 0.707 [0.677, 0.734], Fall F1 0.423 [0.350, 0.493], equipment F1 0.798 [0.769, 0.826], and false alarms per 100 38.200 [33.468, 43.064]. The F1 change from the original single-pass Gemma was 0.064 [0.043, 0.086].

GROVE minus three-shot Gemma was −0.004 [−0.033, +0.025] in micro-F1 and −15.4 [−20.4, −10.5] in category alarms per 100 hazard-free images. There were 114 versus 191 alarms on the same 500 hazard-free images. Intervals use 4,000 paired draws of the 988 near-copy groups covering all 1,000 final images, seed 20260422. **post hoc (revision, Mac).** [Paired scores](../results/C2_geometry_C3_paired_C6_sensitivity.json)

### Explicit 0–1000 coordinate prompts


post hoc (revision, Mac). Restricted to the same 500 violation-positive final images for each system, so box F1 omits false boxes on violation-free images.

| System | Native box F1 at 0.5 | GROVE box F1 at 0.5 | Native minus GROVE at 0.5 | Difference at 0.3 |
|---|---|---|---|---|
| gemma4:31b | 0.097 [0.076, 0.119] | 0.362 [0.328, 0.395] | -0.265 [-0.303, -0.226] | -0.248 [-0.287, -0.208] |
| qwen3.5:27b | 0.382 [0.350, 0.415] | 0.362 [0.328, 0.395] | 0.020 [-0.013, 0.054] | 0.055 [0.023, 0.088] |

### Trained protective-equipment detector


post hoc (revision, Mac). BuildVision v0.3 assigns each box the highest scoring class as in the publisher’s decoder. We take the largest score among boxes assigned missing hard hat or missing vest, or zero when neither class is present. The maximum is unchanged by class-wise suppression of lower-scoring boxes. We use raw scores before the publisher’s display cutoff so that calibration can choose the threshold. Its threshold of 0.020 was selected on equipment labels on 500 calibration images. On the final 1,000, equipment F1 was 0.585 [0.544, 0.623], precision 0.561 [0.515, 0.608], and recall 0.610 [0.564, 0.655]. Detector minus GROVE equipment F1 was -0.175 [-0.216, -0.137]. Eye and glove violations lie outside this detector baseline's two selected classes.

### C1full model comparison


post hoc (revision, Mac). Sixteen separate yes/no calls per image were combined with the submitted GROVE formulas. Thresholds were selected on the 500 calibration images.

| Model | Completion | Micro-F1 | Fall F1 | Equipment F1 | False alarms per 100 |
|---|---|---|---|---|---|
| gemma4:31b | 1.000 | 0.672 [0.642, 0.701] | 0.413 [0.344, 0.481] | 0.758 [0.725, 0.789] | 40.800 [35.741, 46.155] |

| Model | Paired comparison | Micro-F1 difference | False-alarm difference |
|---|---|---|---|
| gemma4:31b | GROVE minus new | 0.030 [0.000, 0.061] | -18.000 [-23.622, -12.476] |
| gemma4:31b | main_question minus new | 0.043 [0.017, 0.070] | -15.800 [-20.917, -10.675] |
| gemma4:31b | new minus same-model single-pass | 0.030 [0.007, 0.053] | -30.800 [-36.382, -25.360] |



Intervals use 4,000 bootstrap draws over near-copy groups, seed 20260422.

The equipment detector scored 0.585 [0.544, 0.623] equipment F1 at the primary threshold of 0.02. The wider log-odds grid selected 0.00120279 on calibration. Applied once to the final set, it gave F1 0.591 [0.554, 0.626], precision 0.488 [0.448, 0.527] and recall 0.748 [0.706, 0.788]. Detector minus GROVE equipment F1 was −0.169 [−0.208, −0.134] on the wider grid. The wider grid combined the standard grid with 200 evenly spaced logits between the 1st and 99th calibration-score percentiles. The lowest F1-maximizing candidate was selected on 500 calibration images before evaluating the fixed choice on the final 1,000. Sensitivity minus primary equipment F1 was +0.006 [−0.020, +0.033]. **post hoc (revision, Mac).** [Calibration record](../results/C6_logodds_calibration.json) · [Final scores](../results/C2_geometry_C3_paired_C6_sensitivity.json)

### Comparison with Chen and Zou


The published Table 7 reports separate precision and recall for rules 1, 2 and 3. The figures below convert the published percentages to proportions. The paper includes additional systems. It does not give paired intervals or an aggregate for the union of rules 2 and 3. [Published paper](https://doi.org/10.1017/dce.2026.10044)

| Published system | Equipment (rule 1), precision / recall | Rule 2, precision / recall | Rule 3, precision / recall |
|---|---|---|---|
| GPT4V | 0.204 / 0.764 | 0.027 / 0.857 | 0.053 / 0.877 |
| GPT4V five-shot | 0.182 / 0.894 | 0.054 / 0.857 | 0.043 / 0.892 |
| Gemini-2.5 five-shot | 0.256 / 0.817 | 0.088 / 0.760 | 0.070 / 0.397 |
| Qwen 7B | 0.129 / 0.715 | 0.023 / 0.480 | 0.034 / 0.397 |

**post hoc (revision, Mac)**. GROVE on the balanced 1,000-image sample drawn from the upstream training partition:

| GROVE category | Precision [95% interval] | Recall [95% interval] |
|---|---|---|
| Fall_Hazard | 0.438 [0.340, 0.536] | 0.442 [0.344, 0.546] |
| PPE_Violation | 0.729 [0.687, 0.770] | 0.794 [0.753, 0.834] |

Rule 1 is the closest label match. Chen and Zou evaluate their own benchmark split with four separate rules and include few-shot prompt conditions. GROVE calibrates on 500 target images, uses a balanced final sample and merges rules 2 and 3 into Fall. Different prevalence changes precision. These are descriptive comparisons across studies, and the published aggregate numbers cannot support a paired performance difference.

## Deviations and scope

- **C2 post hoc coordinate check (revision, Mac).** The archived OWLv2 decoder already applied square-side scaling. Applying the proposed stretch again reduced IoU 0.5 matches from 10 to 1. We retained the original boxes, scores and thresholds and recorded the diagnostic separately. [C2 audit](C2_owlv2_boxfix.md)

- The development source mapping follows the author-supplied derivation. The A4 comparison reproduces archived point estimates under the instruction to run no further A4 analyses.
- The Mac runtime was freshly installed. The original Windows run used Ollama 0.40.14. The Homebrew 0.40.18 package lacked the schema grammar library. Its initial probability pilot files are retained under homebrew_pilot. Model inference was moved to the verified official 0.40.18 Mac distribution, with fresh probability pilots. Homebrew installed Ollama 0.40.18 and its dependencies, including linked Python 3.15 tools. The revision Python is an isolated 3.11.9 environment. An incomplete first environment was moved to _to_delete/venv-incomplete.
- Whole-site membership and object identity cannot be fully recovered from numeric IDs and incomplete rule and object annotations. The exclusion and failure labels are operational and are documented in A2 and B5. The detector baselines use the named Hugging Face releases.
- The few-shot demonstrations include only the two scored reference categories because ConstructionSite10k lacks electrical judgments. On the Mac, d3 scores each question independently in the supplied order. [Ollama 0.40.18 implementation](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)
- The 11.8% target is an assumed deployment prevalence for reweighting. Costs of an actual site inspection were not measured.

## Run log at the original report snapshot

Apple M3 Max MacBook Pro, 64 GiB unified memory, approximately 740 GiB initially free. Verified 405 repository files and all 203 development image names. All 1,703 model-input byte hashes match the archived calls. The locked test parquet was excluded.

| Job | Model | Set | Digest prefix | Terminal / expected | Valid / expected | Terminal status counts | Retryable failures | Logged call hours |
|---|---|---|---|---|---|---|---|---|
| C1 | gemma4:31b | final | 92808281a855 | 1000/1000 | 1.000 | {'valid': 1000} | 5 | 1.577 |
| C1 | gemma4:31b | pilot | 92808281a855 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.013 |
| C1 | gemma4:31b | calibration | 92808281a855 | 500/500 | 1.000 | {'valid': 500} | 5 | 0.799 |
| C1 | gemma4:31b | development | 92808281a855 | 203/203 | 1.000 | {'valid': 203} | 2 | 0.283 |
| C1 | qwen3.5:27b | development | 2d2e4b8fc7c0 | 203/203 | 1.000 | {'valid': 203} | 0 | 0.445 |
| C1 | qwen3.5:27b | pilot | 2d2e4b8fc7c0 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.028 |
| C1 | qwen3.5:27b | final | 2d2e4b8fc7c0 | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 3.427 |
| C1 | qwen3.5:27b | calibration | 2d2e4b8fc7c0 | 500/500 | 1.000 | {'valid': 500} | 0 | 1.676 |
| C2 | IDEA-Research/grounding-dino-tiny | calibration | a2bb814dd30d | 500/500 | 1.000 | {'valid': 500} | 0 | 1.809 |
| C2 | IDEA-Research/grounding-dino-tiny | final | a2bb814dd30d | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 3.615 |
| C2 | IDEA-Research/grounding-dino-tiny | pilot | a2bb814dd30d | 10/10 | 1.000 | {'valid': 10} | 1 | 0.039 |
| C2 | google/owlv2-base-patch16-ensemble | final | cfd3195ba4ea | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 0.089 |
| C2 | google/owlv2-base-patch16-ensemble | calibration | cfd3195ba4ea | 500/500 | 1.000 | {'valid': 500} | 0 | 0.046 |
| C2 | google/owlv2-base-patch16-ensemble | pilot | cfd3195ba4ea | 10/10 | 1.000 | {'valid': 10} | 0 | 0.001 |
| C0 | gemma4:31b | pilot | 92808281a855 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.022 |
| C0 | gemma4:31b | final | 92808281a855 | 100/100 | 1.000 | {'valid': 100} | 0 | 0.208 |
| C0 | d3:27b | pilot | 66f8405a50c4 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.255 |
| C0 | d3:27b | calibration | 66f8405a50c4 | 100/100 | 1.000 | {'valid': 100} | 0 | 2.699 |
| C1full | gemma4:31b | pilot | 92808281a855 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.036 |
| C1full | gemma4:31b | final | 92808281a855 | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 4.128 |
| C1full | gemma4:31b | calibration | 92808281a855 | 500/500 | 1.000 | {'valid': 500} | 2 | 2.054 |
| C3 | gemma4:31b | final | 92808281a855 | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 3.318 |
| C3 | gemma4:31b | pilot | 92808281a855 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.030 |
| C4 | gemma4:31b | final | 92808281a855 | 500/500 | 1.000 | {'valid': 500} | 0 | 1.163 |
| C4 | gemma4:31b | pilot | 92808281a855 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.020 |
| C4 | qwen3.5:27b | pilot | 2d2e4b8fc7c0 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.038 |
| C4 | qwen3.5:27b | final | 2d2e4b8fc7c0 | 500/500 | 1.000 | {'valid': 500} | 0 | 2.104 |
| C5rev | d3:27b | pilot | 66f8405a50c4 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.249 |
| C5shuffle | d3:27b | pilot | 66f8405a50c4 | 10/10 | 1.000 | {'valid': 10} | 0 | 0.247 |
| C6 | constructelligence/construction-site-safety-hazards | calibration | 79673cff5a8b | 500/500 | 1.000 | {'valid': 500} | 0 | 0.013 |
| C6 | constructelligence/construction-site-safety-hazards | final | 79673cff5a8b | 1000/1000 | 1.000 | {'valid': 1000} | 0 | 0.027 |
| C6 | constructelligence/construction-site-safety-hazards | pilot | 79673cff5a8b | 10/10 | 1.000 | {'valid': 10} | 0 | 0.000 |

The current official and detector runs contain 30.458 recorded image-call hours. This sum includes retryable calls. It excludes downloads, model preparation, idle time, and the superseded Homebrew pilots. Elapsed wall time since the source verification record was written was 37.642 hours when this report was generated.

| Ollama model | Mac digest | Workstation digest prefix | Mac size, decimal GB |
|---|---|---|---|
| d3:27b | 66f8405a50c4cebb3ab86f6ad0bdf4554e03987b19045f9c0160cd9cb27c1b7c | bdde0a6212d6 | 28.629 |
| qwen3.5:27b | 2d2e4b8fc7c0479b70f8cba9fc8bdb49a3c9a43a8a6da3873b724c9fca4672ef | 7653528ba5cb | 19.763 |
| gemma4:31b | 92808281a855666acf35743d49004bb30c810152cd004baf78f31b4578920e49 | 6316f0629137 | 19.424 |

Initial workstation digests: Gemma 6316f0629137, Qwen 7653528ba5cb, d3 bdde0a6212d6. The private contact sheets, encoded images and author form stay outside the results package.
