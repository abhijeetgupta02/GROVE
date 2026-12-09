# Revision analyses (December 2026)

This folder holds the analyses added for the major revision of the paper (MDPI *Applied Sciences*, manuscript applsci-4734198). They answer the four reviewers' comments. All of them were run **after** the final test set had been scored once, so the paper marks them **post hoc**. They change no earlier threshold, model or result; every file outside this folder is unchanged.

## Where they ran

The original results came from one workstation (RTX A6000, Ollama 0.40.14). The revision analyses ran on a second computer: an Apple MacBook Pro with 64 GB of memory and the official Ollama 0.40.18 build. The model files on this computer differ from the workstation's (digests are recorded in each `runs/*.config.json`). On the same image bytes, d3:27b agreed with the workstation on 98.5% of category decisions in 100 calibration images (mean probability difference 0.010), and gemma4:31b's fixed answers agreed on 91.7% in 100 final images (`results/C0.json`).

## What each analysis is

| ID | Question it answers | Paper | Main files |
|---|---|---|---|
| A1 | Is the repeated 71.6 false-alarm rate in Table 4 correct? | Table 4 caption | `results/A1.json` |
| A2 | Are there near copies or similar images across the image sets? | Sections 3.6.2, 4.2 | `results/A2.json`, `reports/A2.md` |
| A3 | Does the result hold when violation and hazard-free images come from the same part of the dataset? | Section 4.2 | `results/A3.json`, `reports/A3.md` |
| A4 | Do photo source and label go together in the development set? | Section 3.6.1 | `results/A4.json` |
| B1 | How uncertain is the result when the thresholds are refit inside each bootstrap draw? | Sections 3.7, 4.2 | `results/B1.json`, `reports/B1.md` |
| B2 | Operating points, precision–recall and false alarms at the natural violation rate | Section 4.5 | `results/B2.json`, `reports/B2*.md`, `reports/B2_*.png` |
| B3 | Which part matters: fitted thresholds, shared or separate thresholds, ways of combining answers | Section 4.4 | `results/B3.json`, `reports/B3.md` |
| B4 | Why the development thresholds failed, and the author's review of 100 sampled errors | Section 4.3 | `results/B4.json`, `results/B4_author_review.json`, `reports/B4_author_review.md` |
| B5 | Why evidence boxes miss, and box quality per phrase | Section 4.10 | `results/B5.json`, `reports/B5.md` |
| B6, B7 | Speed against accuracy; results by lighting, distance and hazard size | Sections 4.3, 4.11 | `results/B6.json`, `results/B7.json` |
| C0 | Agreement between the two computers | Section 3.8, Appendix D | `results/C0.json`, `reports/C0.md` |
| C1 | Yes-probability scores from general models (gemma4:31b, qwen3.5:27b), thresholds fit on the calibration set; log-odds threshold grid as a sensitivity check | Section 4.8, Table 9 | `results/C1_*.json`, `results/C1_logodds*.json`, `runs/C1_*` |
| C1full | All sixteen GROVE questions and formulas on gemma4:31b | Section 4.8, Table 9 | `results/C1full*.json`, `runs/C1full_*` |
| C2 | GroundingDINO and OWLv2 used alone as hazard detectors | Sections 4.8, 4.10 | `results/C2*.json`, `runs/C2_*` |
| C3 | gemma4:31b shown three labeled example photos | Section 4.8, Table 9 | `results/C3.json`, `runs/C3_*` |
| C4 | Boxes requested in each model's own 0–1000 coordinate format | Section 4.10 | `results/C4.json`, `runs/C4_*` |
| C5 | Does the order of the sixteen questions change the answers? | Appendix D | `results/C5_order_and_mac_pilot.json`, `runs/C5*` |
| C6 | A trained detector for missing hard hats and vests | Section 4.8 | `results/C6*.json`, `runs/C6_*` |
| D1, D2 | Literature check and comparison with the published ConstructionSite10k results | Sections 2, 5.4 | `results/D1.json`, `results/D2.json` |
| R2P | Thresholds on another image collection: GROVE run on the 774 Pictor-v3 photographs, thresholds from ConstructionSite10k, from the development images or from 25–400 Pictor-v3 photographs; thresholds moved between the development images and ConstructionSite10k | Section 4.9, Table 10 | `results/R2_pictor.json`, `results/R2_transfer_dev.json`, `runs/R2P_*`, `runs/C1_gemma4_31b_pictor.*` |
| W | Sensitivity of the weights in Eqs. (1)–(3), and weights learned together with the thresholds | Section 4.4, Table A6 | `results/R2_weights.json`, `reports/R2_weights.*` |
| K | Calibration: reliability diagrams, expected calibration error and Brier score before and after temperature, Platt and isotonic rescaling, and the effect on thresholds | Section 4.7, Table 8, Figure 8 | `results/R2_calibration.json`, `results/R2_reliability_points.json`, `reports/R2_reliability.*` |
| C1 (qwen3-vl) | Yes-probability scores from qwen3-vl:32b | Section 4.8, Table 9 | `results/C1_qwen3-vl_32b*.json`, `runs/C1_qwen3-vl_32b_*` |
| C2 (LLMDet) | LLMDet (tiny) used alone as a hazard detector and as the grounder | Sections 4.8, 4.10 | `results/C2_iSEE-Laboratory_llmdet_tiny.json`, `runs/C2_iSEE-Laboratory_llmdet_tiny_*` |
| S | Two-sided bootstrap p-values for every comparison, adjusted with Holm's method | Section 4.8, Table 9 | `results/R2_significance.json` |
| T | Compute per image: model calls, tokens, estimated floating-point operations, time and memory | Section 4.11, Table 13 | `results/R2_compute_ollama.json`, `results/R2_compute_detectors.json` |
| E | Error types in a stratified sample of 154 errors, F1 without each type, and F1 by image condition | Section 4.3, Tables A7 and A8 | `results/R2_taxonomy.json`, `results/R2_error_sample_design.json`, `results/R2_conditions.json` |
| G | Grounding ablation and how identification and localization errors interact | Section 4.10, Table 11 | `results/R2_grounding.json` |

The analyses in the last nine rows use the scripts `code/r2_*.py`. Pictor-v3 photographs and labels are not included; `code/r2_get_pictor.py` downloads them from the authors' public release and `python code/r2_jobs.py prepare_pictor` rebuilds the labels. The coded error sample and its images stay private (ConstructionSite10k images); only the weighted counts are released.

`reports/REVISION_RESULTS.md` gathers every result with its 95% interval, and `reports/REPRODUCING.md` explains how to rerun the analyses.

## Rules that were followed

- No threshold, weight, prompt or setting was ever fit on final-set labels. Every new system took its thresholds from the 500 calibration images and was applied to the final set once.
- Intervals use the same paired bootstrap as the paper: 4,000 draws, seed 20260422, resampled by near-copy group.
- ConstructionSite10k images are not included (the MOCS terms do not allow redistribution); only image identifiers and model outputs are. The author's review form and its images are kept private for the same reason; only the counts are released.
