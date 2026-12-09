# F1 by image condition (reviewer point 6)

post hoc (second revision round, Mac). Conditions are the ConstructionSite10k annotations. Strata with fewer than 20 images are omitted.

| Condition | Value | Images | With violation | GROVE F1 | main questions F1 | gemma4:31b single-pass F1 | GROVE false alarms per 100 |
|---|---|---|---|---|---|---|---|
| illumination | night | 58 | 54 | 0.538 [0.394, 0.667] | 0.512 [0.368, 0.643] | 0.719 [0.628, 0.804] | 0.000 [0.000, 0.000] |
| illumination | normal lighting | 794 | 375 | 0.719 [0.685, 0.753] | 0.732 [0.697, 0.765] | 0.631 [0.599, 0.661] | 23.150 [18.881, 27.578] |
| illumination | overexposed | 42 | 19 | 0.605 [0.424, 0.760] | 0.571 [0.387, 0.737] | 0.554 [0.407, 0.686] | 26.087 [9.091, 45.833] |
| illumination | underexposed | 106 | 52 | 0.729 [0.623, 0.820] | 0.793 [0.701, 0.877] | 0.714 [0.633, 0.788] | 20.370 [9.259, 33.333] |
| camera_distance | long distance | 46 | 18 | 0.765 [0.562, 0.917] | 0.778 [0.588, 0.923] | 0.607 [0.441, 0.750] | 7.143 [0.000, 18.519] |
| camera_distance | mid distance | 727 | 363 | 0.693 [0.654, 0.731] | 0.710 [0.672, 0.747] | 0.637 [0.604, 0.669] | 20.879 [16.572, 25.405] |
| camera_distance | short distance | 227 | 119 | 0.719 [0.659, 0.773] | 0.721 [0.659, 0.776] | 0.665 [0.609, 0.719] | 33.333 [23.931, 43.564] |
| view | elevation view | 912 | 484 | 0.707 [0.674, 0.738] | 0.722 [0.690, 0.752] | 0.666 [0.638, 0.694] | 25.467 [21.145, 30.000] |
| view | plan view | 88 | 16 | 0.533 [0.286, 0.720] | 0.550 [0.357, 0.708] | 0.309 [0.191, 0.422] | 6.944 [1.389, 13.046] |
| quality_of_info | poor info | 394 | 166 | 0.691 [0.632, 0.744] | 0.714 [0.660, 0.765] | 0.679 [0.631, 0.723] | 17.105 [11.904, 22.609] |
| quality_of_info | rich info | 606 | 334 | 0.708 [0.670, 0.745] | 0.716 [0.678, 0.753] | 0.625 [0.591, 0.657] | 27.574 [22.064, 33.456] |
