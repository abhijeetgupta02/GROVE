# Thresholds moved between image sources (reviewer point 1, part)

post hoc (second revision round, Mac).

| Scores | Setting | Micro-F1 | False alarms per 100 |
|---|---|---|---|
| GROVE | ConstructionSite10k final, own calibration thresholds | 0.702 [0.670, 0.733] | 22.800 [18.856, 26.955] |
| GROVE | ConstructionSite10k final, development thresholds | 0.483 [0.460, 0.504] | 128.000 [122.265, 133.809] |
| GROVE | development, ConstructionSite10k calibration thresholds | 0.507 [0.406, 0.594] | 2.439 [0.000, 5.661] |
| GROVE | development, own thresholds (grouped cross-validation) | 0.811 | 19.2 |
| main question | ConstructionSite10k final, own calibration thresholds | 0.715 [0.685, 0.746] | 25.000 [20.925, 29.317] |
| main question | ConstructionSite10k final, development thresholds | 0.567 [0.541, 0.591] | 80.000 [73.596, 86.275] |
| main question | development, ConstructionSite10k calibration thresholds | 0.581 [0.489, 0.663] | 4.065 [0.840, 8.109] |
| main question | development, own thresholds (grouped cross-validation) | 0.781 | 18.1 |
