# Revision plan and measured time estimates

The acceptance check matched all nine requested rounded values. Image bytes matched all 1,703 archived input hashes. A1–A4, B1–B7 from saved scores, and the literature comparison run independently of the new inference jobs. B2 gains the new token-score curves once both C1 models finish.

| Job | Model | Pilot valid | Seconds per image | Projected hours | Status |
|---|---|---|---|---|---|
| C1 | gemma4:31b | 10/10 | 4.634 | 2.323 | Estimated from pilot |
| C1 | qwen3.5:27b | 10/10 | 10.195 | 5.110 | Estimated from pilot |
| C2 | IDEA-Research/grounding-dino-tiny | 10/10 | 13.953 | 5.814 | Estimated from pilot |
| C2 | google/owlv2-base-patch16-ensemble | 10/10 | 0.533 | 0.222 | Estimated from pilot |
| C0 | gemma4:31b | 10/10 | 8.017 | 0.223 | Estimated from pilot |
| C0 | d3:27b | 10/10 | 91.715 | 2.548 | Estimated from pilot |
| C1full | gemma4:31b | 10/10 | 13.004 | 5.418 | Estimated from pilot |
| C3 | gemma4:31b | 10/10 | 10.669 | 2.964 | Estimated from pilot |
| C4 | gemma4:31b | 10/10 | 7.246 | 1.006 | Estimated from pilot |
| C4 | qwen3.5:27b | 10/10 | 13.636 | 1.894 | Estimated from pilot |
| C5rev | d3:27b | 10/10 | 89.588 | 5.052 | Estimated from pilot |
| C5shuffle | d3:27b | 10/10 | 88.751 | 5.005 | Estimated from pilot |
| C6 | constructelligence/construction-site-safety-hazards | 10/10 | 0.095 | 0.039 | Estimated from pilot |

Measured projections so far total 37.617 hours across the rows with timings. 0 pilots still lack timings. Estimates exclude downloads, model loads, retry delays and analysis. For C1, each model requires 3,609 calls: two categories on 1,500 ConstructionSite10k images and three on 203 development images. Its estimate scales the time for two pilot questions by the total number of questions. The optional full-question Gemma run uses 24,000 calls.

Full-job order: C1 Gemma then Qwen, detector-only C2, C0 agreement, then the additional controls and authorized C6. Only calibration or development labels can select settings. Calibration freezes precede final predictions and scoring. Any job projected over ten hours requires author approval. All new final-set results are post hoc (revision, Mac).
