# Calibration of yes-probabilities (reviewer point 3)

post hoc (second revision round, Mac). Recalibration maps were fit per category on the 500 calibration images and applied once to the final set. ECE uses 15 equal-width bins.

| System | Category | Raw ECE / Brier | Temperature | Platt | Isotonic |
|---|---|---|---|---|---|
| GROVE (Eqs. 1-2) | Fall_Hazard | 0.339 / 0.215 | 0.367 / 0.208 | 0.021 / 0.068 | 0.018 / 0.068 |
| GROVE (Eqs. 1-2) | PPE_Violation | 0.226 / 0.208 | 0.199 / 0.186 | 0.035 / 0.132 | 0.035 / 0.133 |
| d3:27b main questions | Fall_Hazard | 0.281 / 0.195 | 0.319 / 0.183 | 0.016 / 0.068 | 0.016 / 0.069 |
| d3:27b main questions | PPE_Violation | 0.153 / 0.158 | 0.151 / 0.156 | 0.041 / 0.122 | 0.048 / 0.124 |
| gemma4:31b main questions | Fall_Hazard | 0.233 / 0.227 | 0.268 / 0.159 | 0.028 / 0.070 | 0.017 / 0.068 |
| gemma4:31b main questions | PPE_Violation | 0.232 / 0.231 | 0.148 / 0.165 | 0.079 / 0.141 | 0.031 / 0.135 |
| qwen3.5:27b main questions | Fall_Hazard | 0.406 / 0.306 | 0.404 / 0.241 | 0.027 / 0.075 | 0.021 / 0.076 |
| qwen3.5:27b main questions | PPE_Violation | 0.106 / 0.142 | 0.106 / 0.142 | 0.074 / 0.127 | 0.051 / 0.126 |
| qwen3-vl:32b main questions | Fall_Hazard | 0.157 / 0.129 | 0.173 / 0.123 | 0.021 / 0.072 | 0.024 / 0.073 |
| qwen3-vl:32b main questions | PPE_Violation | 0.176 / 0.188 | 0.144 / 0.180 | 0.125 / 0.169 | 0.027 / 0.151 |

| System | Scores used for thresholds | Final micro-F1 | False alarms per 100 | Decisions changed |
|---|---|---|---|---|
| GROVE (Eqs. 1-2) | raw | 0.702 [0.670, 0.733] | 22.800 [18.856, 26.955] | — |
| GROVE (Eqs. 1-2) | temperature | 0.705 [0.674, 0.735] | 26.600 [22.495, 31.048] | 41 |
| GROVE (Eqs. 1-2) | Platt | 0.697 [0.665, 0.730] | 21.800 [17.938, 26.008] | 37 |
| GROVE (Eqs. 1-2) | isotonic | 0.698 [0.665, 0.730] | 20.800 [16.966, 24.807] | 28 |
| d3:27b main questions | raw | 0.715 [0.685, 0.746] | 25.000 [20.925, 29.317] | — |
| d3:27b main questions | temperature | 0.715 [0.685, 0.746] | 26.000 [21.792, 30.435] | 11 |
| d3:27b main questions | Platt | 0.722 [0.691, 0.753] | 21.800 [17.928, 25.852] | 24 |
| d3:27b main questions | isotonic | 0.718 [0.687, 0.748] | 23.200 [19.238, 27.273] | 15 |
| gemma4:31b main questions | raw | 0.669 [0.640, 0.699] | 39.600 [34.388, 45.051] | — |
| gemma4:31b main questions | temperature | 0.728 [0.696, 0.759] | 17.600 [14.175, 21.182] | 225 |
| gemma4:31b main questions | Platt | 0.720 [0.688, 0.752] | 24.000 [20.118, 27.811] | 181 |
| gemma4:31b main questions | isotonic | 0.723 [0.692, 0.754] | 24.000 [20.118, 27.811] | 177 |
| qwen3.5:27b main questions | raw | 0.698 [0.665, 0.730] | 19.000 [15.321, 22.970] | — |
| qwen3.5:27b main questions | temperature | 0.700 [0.663, 0.736] | 9.600 [7.098, 12.185] | 134 |
| qwen3.5:27b main questions | Platt | 0.693 [0.660, 0.725] | 17.200 [13.585, 20.849] | 21 |
| qwen3.5:27b main questions | isotonic | 0.698 [0.665, 0.729] | 18.200 [14.513, 21.947] | 17 |
| qwen3-vl:32b main questions | raw | 0.676 [0.645, 0.707] | 32.200 [27.732, 36.798] | — |
| qwen3-vl:32b main questions | temperature | 0.683 [0.652, 0.714] | 30.000 [25.536, 34.388] | 18 |
| qwen3-vl:32b main questions | Platt | 0.667 [0.636, 0.697] | 36.800 [32.193, 41.408] | 34 |
| qwen3-vl:32b main questions | isotonic | 0.666 [0.635, 0.696] | 37.400 [32.857, 42.095] | 49 |
