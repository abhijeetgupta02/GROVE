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
| B5 | Why evidence boxes miss, and box quality per phrase | Section 4.8 | `results/B5.json`, `reports/B5.md` |
| B6, B7 | Speed against accuracy; results by lighting, distance and hazard size | Sections 4.3, 4.9 | `results/B6.json`, `results/B7.json` |
| C0 | Agreement between the two computers | Section 3.8, Appendix D | `results/C0.json`, `reports/C0.md` |
| C1 | Yes-probability scores from general models (gemma4:31b, qwen3.5:27b), thresholds fit on the calibration set; log-odds threshold grid as a sensitivity check | Section 4.7, Table 8 | `results/C1_*.json`, `results/C1_logodds*.json`, `runs/C1_*` |
| C1full | All sixteen GROVE questions and formulas on gemma4:31b | Section 4.7, Table 8 | `results/C1full*.json`, `runs/C1full_*` |
| C2 | GroundingDINO and OWLv2 used alone as hazard detectors | Sections 4.7, 4.8 | `results/C2*.json`, `runs/C2_*` |
| C3 | gemma4:31b shown three labeled example photos | Section 4.7, Table 8 | `results/C3.json`, `runs/C3_*` |
| C4 | Boxes requested in each model's own 0–1000 coordinate format | Section 4.8 | `results/C4.json`, `runs/C4_*` |
| C5 | Does the order of the sixteen questions change the answers? | Appendix D | `results/C5_order_and_mac_pilot.json`, `runs/C5*` |
| C6 | A trained detector for missing hard hats and vests | Section 4.7 | `results/C6*.json`, `runs/C6_*` |
| D1, D2 | Literature check and comparison with the published ConstructionSite10k results | Sections 2, 5.4 | `results/D1.json`, `results/D2.json` |

`reports/REVISION_RESULTS.md` gathers every result with its 95% interval, and `reports/REPRODUCING.md` explains how to rerun the analyses.

## Rules that were followed

- No threshold, weight, prompt or setting was ever fit on final-set labels. Every new system took its thresholds from the 500 calibration images and was applied to the final set once.
- Intervals use the same paired bootstrap as the paper: 4,000 draws, seed 20260422, resampled by near-copy group.
- ConstructionSite10k images are not included (the MOCS terms do not allow redistribution); only image identifiers and model outputs are. The author's review form and its images are kept private for the same reason; only the counts are released.
