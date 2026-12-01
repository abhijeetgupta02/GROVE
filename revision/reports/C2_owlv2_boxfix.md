# C2 OWLv2 coordinate check

**post hoc (revision, Mac)**

The earlier OWLv2 top-box F1 of **0.011 at IoU 0.5** is correct. C2 already converted the padded-square coordinates to original pixels. Applying the proposed stretch to the saved boxes a second time reduced the number of matches from 10 to 1 at IoU 0.5. The official analysis uses the saved boxes.

## Coordinate convention

The detector function in the archived revision ZIP and the current script has identical executable syntax. The OWLv2 branch reads normalized centre coordinates and box sizes directly from `out.pred_boxes`. It converts them to corners, multiplies all four coordinates by `S = max(width, height)`, and clips to the original image bounds. It passes **no `target_sizes` argument**. Its effective target is `(S, S)`. The pinned Transformers 4.45.2 processor pads the bottom or right before resizing to 960 × 960. Its own object-detection postprocessor takes the longer side internally when supplied the original height and width. [C2 decoder](../code/revision_models.py)

All 1,000 final parquet image headers matched both the model-input JPEG dimensions and the annotation metadata. The set contained 987 nonsquare images. All 5,000 saved OWLv2 phrase boxes lay within the original frame. Of 9,653 interior coordinates on the shorter axis, all 9,653 were exactly reproduced by a float32 division and multiplication using the longer side. Using the shorter side reproduced 8,910. This check corroborates the archived decoder independently of the F1 result.

GroundingDINO resized each image while preserving its aspect ratio. C2 passed one image per call, so batch padding added no pixels. On the ten visual examples, every pixel of the processed input had a valid mask. Its decoder multiplies horizontal coordinates by the original width and vertical coordinates by the original height. All 9,869 interior short-axis coordinates reproduced exactly with the short-side round trip.

## Final grounding results

For each category, the original scorer retained the top phrase box when its score reached the original calibration threshold. OWLv2 used 0.36 for fall and 0.10 for protective equipment. Reference matching was one-to-one within photograph and category. The 1,000 final photographs had 894 reference boxes. All 95% intervals use the same 4,000 bootstrap samples of 988 near-copy groups, seed 20260422. Each paired difference is computed inside each draw.

| System | Predicted boxes | Matches at 0.5 | F1 at 0.5 [95% CI] | Matches at 0.3 | F1 at 0.3 [95% CI] |
|---|---:|---:|---|---:|---|
| OWLv2 | 958 | 10 | 0.011 [0.005, 0.018] | 22 | 0.024 [0.015, 0.034] |
| GROVE | 546 | 240 | 0.333 [0.302, 0.365] | 253 | 0.351 [0.320, 0.384] |
| GroundingDINO | 948 | 269 | 0.292 [0.267, 0.318] | 273 | 0.296 [0.271, 0.322] |

| Paired box F1 difference | IoU 0.5 [95% CI] | IoU 0.3 [95% CI] |
|---|---|---|
| GROVE minus OWLv2 | +0.323 [+0.291, +0.355] | +0.328 [+0.296, +0.360] |

**Why the low overlap is plausible.** On 352 of the 412 reported image–category pairs with a same-category reference, the predicted area was less than half the area of the smallest reference box. Even perfect placement could not give those predictions IoU 0.5. This establishes a box-size mismatch on those pairs. The category identification micro-F1 reproduced at 0.562 [0.530, 0.593] using the saved scores and thresholds.

## Visual check and diagnostic stretch

Ten distinct violation-positive, nonsquare final images were selected by seeded shuffle across orientation and category. Selection required a same-category reference and a reported OWLv2 box and used no overlap scores. The four panels show the reference, the saved OWLv2 box, the proposed extra stretch, and the saved GroundingDINO result. Labels identify the category and each prediction’s maximum IoU with a same-category reference. Full-image panels and a coordinate manifest are available in the [private comparison folder](../private/C2_owlv2_box_check/).

As a diagnostic, we applied `x × S/width` and `y × S/height` to the saved boxes and clipped them to the original bounds. This gave **1** match at IoU 0.5 (F1 0.001) and **8** at IoU 0.3 (F1 0.009), with the same 958 predictions and 894 references. These diagnostic values do not enter the comparison tables.

The audit used existing model outputs. It wrote no predictions to `runs/` and made no model inference calls. The private figures can be regenerated with `venv/bin/python -B code/revision_owlv2_box_check.py --write` from the revision directory. [Machine-readable results](../results/C2_owlv2_boxfix.json)
