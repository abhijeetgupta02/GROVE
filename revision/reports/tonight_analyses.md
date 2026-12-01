# Supplement to the revision results

## General-model threshold sensitivity, operating curves and Mac checks

**post hoc (revision, Mac).** The shared 0.02 probability grid remains the primary comparison. On identical Gemma scores, the additional calibration-selected thresholds move Gemma from below GROVE to numerically above it. The paired interval on the wider grid includes zero. A decision-model identification advantage depends on the threshold comparison.

| General model | GROVE minus model, primary grid | Model micro-F1, wider grid | GROVE minus model, wider grid | Model false alarms per 100, wider grid |
|---|---|---|---|---|
| gemma4:31b | 0.033 [0.003, 0.064] | 0.720 [0.688, 0.750] | −0.018 [−0.048, 0.013] | 25.000 [20.925, 29.084] |
| qwen3.5:27b | 0.004 [−0.023, 0.031] | 0.694 [0.662, 0.726] | 0.008 [−0.019, 0.035] | 16.000 [12.569, 19.473] |

For Qwen, the wider grid widens the absolute difference from GROVE. Its primary and sensitivity contrasts are paired on the same final photographs.

Both the balanced and the 11.8% prevalence-weighted fits use calibration labels only. The detailed report includes Fall and equipment F1, recall, false alarms and paired differences against GROVE, the main questions and the same model’s structured answer. [Threshold sensitivity](C1_logodds.md)

The new figures mark the operating point for each system and preserve the earlier figures. [Precision versus recall](B2_probability_precision_both.png) · [False alarms versus recall](B2_probability_false_alarms_both.png)

In the original, reversed and shuffled d3 calibration pilots, the maximum absolute probability difference was zero for all 160 paired scores. No decision changed across the 20 Fall and equipment comparisons for any pair of orders. The endpoint scores the questions independently. This ten-image calibration check completes the requested order analysis. [Question-order report](C5_order.md)

The d3 original-order calibration pilot had a mean absolute probability difference of 0.011250879 from the workstation, with 20 of 20 category decisions agreeing. The model digests differ on all three tags. The hardware report documents the runner-memory recovery, the 32,768-token server setting and every C1 retry. Full consistency comparison: [PENDING: C0]. [Mac and workstation](mac_vs_workstation.md)

The wrong-worker example mentioned as Figure 7(c) by Reviewer 3 is Figure 6(c) in the submitted manuscript. The author drafts use the submitted numbering.
