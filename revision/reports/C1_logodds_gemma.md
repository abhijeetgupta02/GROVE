# Sensitivity to the threshold grid

post hoc (revision, Mac). The 0.02 probability grid remains primary because all systems used it. The additional grid changes the available thresholds on the same scores. We selected all thresholds on calibration. The final labels enter only the evaluation.

For gemma4:31b, the wider grid narrows the absolute gap. GROVE minus the model changes from 0.033 [0.003, 0.064] to -0.018 [-0.048, 0.013]. The higher point estimate switches to gemma4:31b. The paired interval includes zero.

Intervals are paired where a difference is reported. We drew near-copy groups 4,000 times with seed 20260422. The comparison to the same model’s structured answer uses its workstation record. Each system is evaluated on the same images. GROVE and the main-question reference use their submitted target thresholds for both paired comparisons.

| Model | Fit on calibration | Threshold probabilities, Fall / equipment | Micro-F1 | Fall F1 | Equipment F1 | Recall | False alarms per 100 hazard-free images |
|---|---|---|---|---|---|---|---|
| gemma4:31b | balanced | 0.99999272 / 0.98 | 0.720 [0.688, 0.750] | 0.429 [0.323, 0.525] | 0.769 [0.736, 0.800] | 0.748 [0.710, 0.786] | 25.000 [20.925, 29.084] |
| gemma4:31b | weighted | 0.99999979 / 0.99998746 | 0.640 [0.600, 0.680] | 0.117 [0.039, 0.208] | 0.717 [0.677, 0.756] | 0.508 [0.465, 0.553] | 5.600 [3.644, 7.677] |

## Paired differences on the balanced final set

| Model | Fit | First system minus second | Micro-F1 | Fall F1 | Equipment F1 | Recall | False alarms per 100 |
|---|---|---|---|---|---|---|---|
| gemma4:31b | balanced | GROVE minus this | -0.018 [-0.048, 0.013] | 0.011 [-0.093, 0.117] | -0.009 [-0.041, 0.022] | -0.020 [-0.057, 0.018] | -2.200 [-6.757, 2.590] |
| gemma4:31b | balanced | Main question minus this | -0.004 [-0.031, 0.022] | -0.007 [-0.102, 0.085] | 0.014 [-0.014, 0.041] | 0.016 [-0.018, 0.049] | 0.000 [-4.400, 4.733] |
| gemma4:31b | balanced | This minus same-model single-pass | 0.077 [0.049, 0.107] | 0.020 [-0.082, 0.118] | 0.044 [0.017, 0.072] | -0.185 [-0.221, -0.150] | -46.600 [-52.906, -40.385] |
| gemma4:31b | balanced | This minus primary balanced grid | 0.050 [0.031, 0.069] | 0.038 [-0.052, 0.123] | 0.000 [0.000, 0.000] | -0.059 [-0.080, -0.040] | -14.600 [-17.871, -11.538] |
| gemma4:31b | weighted | GROVE minus this | 0.062 [0.023, 0.101] | 0.323 [0.210, 0.430] | 0.043 [0.003, 0.083] | 0.220 [0.176, 0.264] | 17.200 [13.235, 21.311] |
| gemma4:31b | weighted | Main question minus this | 0.075 [0.038, 0.113] | 0.305 [0.196, 0.410] | 0.066 [0.028, 0.104] | 0.256 [0.214, 0.298] | 19.400 [15.353, 23.494] |
| gemma4:31b | weighted | This minus same-model single-pass | -0.002 [-0.046, 0.042] | -0.292 [-0.386, -0.184] | -0.009 [-0.051, 0.035] | -0.425 [-0.469, -0.381] | -66.000 [-72.496, -59.619] |
| gemma4:31b | weighted | This minus primary balanced grid | -0.029 [-0.068, 0.009] | -0.274 [-0.368, -0.168] | -0.052 [-0.089, -0.017] | -0.299 [-0.340, -0.260] | -34.000 [-39.044, -29.052] |

## Standardized to 11.8% image prevalence

| Model | Fit | Precision | Recall | Category alerts per 100 images |
|---|---|---|---|---|
| gemma4:31b | balanced | 0.280 [0.250, 0.318] | 0.748 [0.710, 0.786] | 32.033 [28.475, 35.609] |
| gemma4:31b | weighted | 0.538 [0.458, 0.638] | 0.508 [0.465, 0.553] | 11.311 [9.585, 13.197] |

The shared grid combines the logits of the primary thresholds and 200 equally spaced logits between the pooled calibration percentiles 1 and 99. Exact zero and one have infinite log-odds. For the percentile calculation alone we used double-precision machine epsilon and one minus epsilon at those endpoints. Prediction keeps exact endpoints distinct. The best common threshold starts two passes over the categories, retaining the lowest candidate on ties. The weighted fit gives violation-positive and violation-free images total weights of 0.118 and 0.882. Thresholds are printed with extra precision where rounding would hide their positions near one.

[PENDING: C1 qwen3.5:27b]
