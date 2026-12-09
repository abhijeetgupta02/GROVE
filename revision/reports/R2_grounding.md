# Grounding ablation (reviewer point 6)

post hoc (second revision round, Mac). Final set; boxes are scored as in the paper (one-to-one matching, IoU 0.5 and 0.3).

| Setting | Boxes | Matched at 0.5 | Precision | Recall | F1 at 0.5 | F1 at 0.3 |
|---|---|---|---|---|---|---|
| GROVE as submitted (GroundingDINO Swin-T, fallback DETR + OpenCLIP) | 546 | 240 | 0.440 | 0.268 | 0.333 | 0.351 |
| without the fallback | 515 | 240 | 0.466 | 0.268 | 0.341 | 0.358 |
| up to five boxes per report | 835 | 336 | 0.402 | 0.376 | 0.389 | 0.406 |
| no grounding | 0 | 0 | 0.000 | 0.000 | 0.000 | 0.000 |
| grounding-dino-tiny, GROVE phrase | 546 | 242 | 0.443 | 0.271 | 0.336 | 0.356 |
| grounding-dino-tiny, the other phrase of the category | 546 | 233 | 0.427 | 0.261 | 0.324 | 0.332 |
| grounding-dino-tiny, best phrase per report (upper bound) | 546 | 256 | 0.469 | 0.286 | 0.356 | 0.375 |
| grounding-dino-tiny, all labeled violations (identification assumed correct) | 508 | 321 | 0.632 | 0.359 | 0.458 | 0.496 |
| owlv2-base-patch16-ensemble, GROVE phrase | 546 | 20 | 0.037 | 0.022 | 0.028 | 0.078 |
| owlv2-base-patch16-ensemble, the other phrase of the category | 546 | 5 | 0.009 | 0.006 | 0.007 | 0.029 |
| owlv2-base-patch16-ensemble, best phrase per report (upper bound) | 546 | 28 | 0.051 | 0.031 | 0.039 | 0.114 |
| owlv2-base-patch16-ensemble, all labeled violations (identification assumed correct) | 508 | 35 | 0.069 | 0.039 | 0.050 | 0.123 |
| llmdet_tiny, GROVE phrase | 546 | 248 | 0.454 | 0.277 | 0.344 | 0.350 |
| llmdet_tiny, the other phrase of the category | 546 | 226 | 0.414 | 0.253 | 0.314 | 0.317 |
| llmdet_tiny, best phrase per report (upper bound) | 546 | 266 | 0.487 | 0.298 | 0.369 | 0.378 |
| llmdet_tiny, all labeled violations (identification assumed correct) | 508 | 322 | 0.634 | 0.360 | 0.459 | 0.482 |

Localization (GroundingDINO tiny, IoU 0.5) of labeled violations by identification: {"PPE_Violation / missed": [61, 85], "Fall_Hazard / reported": [9, 42], "PPE_Violation / reported": [233, 328], "Fall_Hazard / missed": [18, 53]}

Detector confidence separating true reports from false alarms (area under the curve): 0.39873856883606734.

Reporting only when GroundingDINO finds a box: F1 0.700 [0.667, 0.732], false alarms 20.600 [16.766, 24.603]; minus GROVE -0.002 [-0.013, 0.008] (p=0.6978255436140964).

```
{
 "Fall_Hazard": {
  "true report": {
   "box IoU>=0.5": 8,
   "box elsewhere": 28,
   "box IoU 0.3-0.5": 6
  },
  "false alarm": {
   "box elsewhere": 54
  }
 },
 "by source": {
  "GroundingDINO": [
   358,
   157
  ],
  "DETR+OpenCLIP": [
   12,
   19
  ]
 },
 "PPE_Violation": {
  "true report": {
   "box IoU>=0.5": 232,
   "box elsewhere": 89,
   "box IoU 0.3-0.5": 7
  },
  "false alarm": {
   "box elsewhere": 122
  }
 }
}
```
