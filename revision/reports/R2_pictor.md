# Threshold transfer to Pictor-v3 (reviewer point 1)

post hoc (second revision round, Mac). 774 crowd-sourced construction photos. Fixed test set of 374 images; the other 400 images form the pool for fitting thresholds. Counts: {"missing hard hat": {"positives": 437, "test_positives": 220, "test_hazard_free": 154}, "missing hard hat or vest": {"positives": 770, "test_positives": 373, "test_hazard_free": 1}}

| Label | Scores | Threshold from | Threshold | F1 [95%] | Precision | Recall | False alarms per 100 [95%] |
|---|---|---|---|---|---|---|---|
| missing hard hat | GROVE (Eq. 2) | fixed 0.5 | 0.500 | 0.730 [0.689, 0.769] | 0.592 | 0.955 | 94.2 [90.1, 97.6] |
| missing hard hat | GROVE (Eq. 2) | ConstructionSite10k calibration threshold | 0.800 | 0.713 [0.665, 0.755] | 0.661 | 0.773 | 56.5 [48.8, 64.2] |
| missing hard hat | GROVE (Eq. 2) | development threshold | 0.500 | 0.730 [0.689, 0.769] | 0.592 | 0.955 | 94.2 [90.1, 97.6] |
| missing hard hat | GROVE (Eq. 2) | Pictor threshold, 400 labeled images | 0.100 | 0.743 [0.703, 0.780] | 0.591 | 1.000 | 98.7 [96.6, 100.0] |
| missing hard hat | d3:27b main question | fixed 0.5 | 0.500 | 0.751 [0.709, 0.790] | 0.642 | 0.905 | 72.1 [64.7, 79.1] |
| missing hard hat | d3:27b main question | ConstructionSite10k calibration threshold | 0.660 | 0.735 [0.690, 0.777] | 0.680 | 0.800 | 53.9 [46.1, 61.8] |
| missing hard hat | d3:27b main question | development threshold | 0.580 | 0.742 [0.698, 0.782] | 0.658 | 0.850 | 63.0 [55.3, 70.7] |
| missing hard hat | d3:27b main question | Pictor threshold, 400 labeled images | 0.420 | 0.745 [0.702, 0.783] | 0.619 | 0.936 | 82.5 [76.3, 88.2] |
| missing hard hat | d3:27b hard-hat fact question | fixed 0.5 | 0.500 | 0.839 [0.800, 0.875] | 0.905 | 0.782 | 11.7 [6.8, 17.0] |
| missing hard hat | d3:27b hard-hat fact question | ConstructionSite10k calibration threshold | 0.600 | 0.779 [0.731, 0.823] | 0.894 | 0.691 | 11.7 [6.8, 17.0] |
| missing hard hat | d3:27b hard-hat fact question | development threshold | 0.260 | 0.892 [0.860, 0.919] | 0.884 | 0.900 | 16.9 [11.3, 23.0] |
| missing hard hat | d3:27b hard-hat fact question | Pictor threshold, 400 labeled images | 0.140 | 0.909 [0.881, 0.935] | 0.868 | 0.955 | 20.8 [14.7, 27.5] |
| missing hard hat | gemma4:31b probability | fixed 0.5 | 0.500 | 0.822 [0.782, 0.858] | 0.780 | 0.868 | 35.1 [27.6, 42.7] |
| missing hard hat | gemma4:31b probability | ConstructionSite10k calibration threshold | 0.980 | 0.810 [0.768, 0.848] | 0.825 | 0.795 | 24.0 [17.4, 30.7] |
| missing hard hat | gemma4:31b probability | development threshold | 0.980 | 0.810 [0.768, 0.848] | 0.825 | 0.795 | 24.0 [17.4, 30.7] |
| missing hard hat | gemma4:31b probability | Pictor threshold, 400 labeled images | 0.500 | 0.822 [0.782, 0.858] | 0.780 | 0.868 | 35.1 [27.6, 42.7] |
| missing hard hat or vest | GROVE (Eq. 2) | fixed 0.5 | 0.500 | 0.975 [0.963, 0.986] | 1.000 | 0.952 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | GROVE (Eq. 2) | ConstructionSite10k calibration threshold | 0.800 | 0.816 [0.781, 0.847] | 1.000 | 0.689 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | GROVE (Eq. 2) | development threshold | 0.500 | 0.975 [0.963, 0.986] | 1.000 | 0.952 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | GROVE (Eq. 2) | Pictor threshold, 400 labeled images | 0.100 | 0.999 [0.996, 1.000] | 1.000 | 0.997 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b main question | fixed 0.5 | 0.500 | 0.908 [0.884, 0.929] | 1.000 | 0.831 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b main question | ConstructionSite10k calibration threshold | 0.660 | 0.820 [0.786, 0.851] | 1.000 | 0.694 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b main question | development threshold | 0.580 | 0.865 [0.836, 0.890] | 1.000 | 0.761 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b main question | Pictor threshold, 400 labeled images | 0.020 | 0.999 [0.996, 1.000] | 1.000 | 0.997 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b hard-hat fact question | fixed 0.5 | 0.500 | 0.675 [0.628, 0.718] | 1.000 | 0.509 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b hard-hat fact question | ConstructionSite10k calibration threshold | 0.600 | 0.626 [0.576, 0.671] | 1.000 | 0.456 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b hard-hat fact question | development threshold | 0.260 | 0.750 [0.708, 0.787] | 1.000 | 0.601 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | d3:27b hard-hat fact question | Pictor threshold, 400 labeled images | 0.020 | 0.909 [0.886, 0.930] | 1.000 | 0.834 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | gemma4:31b probability | fixed 0.5 | 0.500 | 0.793 [0.755, 0.827] | 1.000 | 0.657 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | gemma4:31b probability | ConstructionSite10k calibration threshold | 0.980 | 0.725 [0.683, 0.764] | 1.000 | 0.568 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | gemma4:31b probability | development threshold | 0.980 | 0.725 [0.683, 0.764] | 1.000 | 0.568 | 0.0 [0.0, 0.0] |
| missing hard hat or vest | gemma4:31b probability | Pictor threshold, 400 labeled images | 0.020 | 0.847 [0.816, 0.876] | 1.000 | 0.735 | 0.0 [0.0, 0.0] |

Learning curve: thresholds fit on n randomly drawn Pictor images, 200 draws each.

| Label | Scores | n | Draws | Mean F1 [2.5%, 97.5%] | Mean false alarms per 100 |
|---|---|---|---|---|---|
| missing hard hat | GROVE (Eq. 2) | 25 | 200 | 0.705 [0.598, 0.743] | 70.9 |
| missing hard hat | GROVE (Eq. 2) | 50 | 200 | 0.720 [0.627, 0.743] | 78.7 |
| missing hard hat | GROVE (Eq. 2) | 100 | 200 | 0.726 [0.632, 0.743] | 82.8 |
| missing hard hat | GROVE (Eq. 2) | 200 | 200 | 0.734 [0.712, 0.743] | 86.3 |
| missing hard hat | GROVE (Eq. 2) | 400 | 1 | 0.743 [0.743, 0.743] | 98.7 |
| missing hard hat | d3:27b main question | 25 | 200 | 0.723 [0.620, 0.758] | 69.7 |
| missing hard hat | d3:27b main question | 50 | 200 | 0.727 [0.637, 0.758] | 70.4 |
| missing hard hat | d3:27b main question | 100 | 200 | 0.732 [0.645, 0.758] | 71.5 |
| missing hard hat | d3:27b main question | 200 | 200 | 0.741 [0.719, 0.758] | 76.9 |
| missing hard hat | d3:27b main question | 400 | 1 | 0.745 [0.745, 0.745] | 82.5 |
| missing hard hat | d3:27b hard-hat fact question | 25 | 200 | 0.887 [0.786, 0.911] | 22.9 |
| missing hard hat | d3:27b hard-hat fact question | 50 | 200 | 0.895 [0.825, 0.911] | 21.0 |
| missing hard hat | d3:27b hard-hat fact question | 100 | 200 | 0.901 [0.862, 0.911] | 20.0 |
| missing hard hat | d3:27b hard-hat fact question | 200 | 200 | 0.907 [0.871, 0.911] | 20.2 |
| missing hard hat | d3:27b hard-hat fact question | 400 | 1 | 0.909 [0.909, 0.909] | 20.8 |
| missing hard hat | gemma4:31b probability | 25 | 200 | 0.819 [0.810, 0.828] | 36.9 |
| missing hard hat | gemma4:31b probability | 50 | 200 | 0.820 [0.810, 0.828] | 34.7 |
| missing hard hat | gemma4:31b probability | 100 | 200 | 0.820 [0.810, 0.828] | 34.3 |
| missing hard hat | gemma4:31b probability | 200 | 200 | 0.820 [0.810, 0.828] | 33.2 |
| missing hard hat | gemma4:31b probability | 400 | 1 | 0.822 [0.822, 0.822] | 35.1 |
| missing hard hat or vest | GROVE (Eq. 2) | 25 | 28 | 0.996 [0.993, 0.999] | 10.7 |
| missing hard hat or vest | GROVE (Eq. 2) | 50 | 63 | 0.998 [0.993, 0.999] | 20.6 |
| missing hard hat or vest | GROVE (Eq. 2) | 100 | 110 | 0.998 [0.993, 0.999] | 22.7 |
| missing hard hat or vest | GROVE (Eq. 2) | 200 | 172 | 0.999 [0.997, 0.999] | 9.9 |
| missing hard hat or vest | GROVE (Eq. 2) | 400 | 1 | 0.999 [0.999, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b main question | 25 | 29 | 0.996 [0.985, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b main question | 50 | 75 | 0.997 [0.985, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b main question | 100 | 129 | 0.999 [0.999, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b main question | 200 | 172 | 0.999 [0.999, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b main question | 400 | 1 | 0.999 [0.999, 0.999] | 0.0 |
| missing hard hat or vest | d3:27b hard-hat fact question | 25 | 34 | 0.909 [0.909, 0.909] | 0.0 |
| missing hard hat or vest | d3:27b hard-hat fact question | 50 | 69 | 0.909 [0.909, 0.909] | 0.0 |
| missing hard hat or vest | d3:27b hard-hat fact question | 100 | 123 | 0.909 [0.909, 0.909] | 0.0 |
| missing hard hat or vest | d3:27b hard-hat fact question | 200 | 179 | 0.909 [0.909, 0.909] | 0.0 |
| missing hard hat or vest | d3:27b hard-hat fact question | 400 | 1 | 0.909 [0.909, 0.909] | 0.0 |
| missing hard hat or vest | gemma4:31b probability | 25 | 35 | 0.844 [0.787, 0.847] | 0.0 |
| missing hard hat or vest | gemma4:31b probability | 50 | 55 | 0.846 [0.847, 0.847] | 0.0 |
| missing hard hat or vest | gemma4:31b probability | 100 | 112 | 0.847 [0.847, 0.847] | 0.0 |
| missing hard hat or vest | gemma4:31b probability | 200 | 172 | 0.847 [0.847, 0.847] | 0.0 |
| missing hard hat or vest | gemma4:31b probability | 400 | 1 | 0.847 [0.847, 0.847] | 0.0 |
