# C1full model comparison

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
