# Weight sensitivity (reviewer point 2)

post hoc (second revision round, Mac). Thresholds were refit on the 500 calibration images for every setting; final-set numbers only measure each setting.

Settings: 63. Final micro-F1 range 0.666 to 0.721 (submitted 0.702); 60 settings within 0.02. False alarms per 100 hazard-free images 18.4 to 40.2. Significantly worse than submitted (p<0.05, uncorrected): 5; better: 4.

Weights chosen with the thresholds on calibration (grouped cross-validation): {'a': 0, 'd': 0.8, 'b': 0.6, 'gate': True}; final F1 0.709 [0.676, 0.741], false alarms 19.000 [15.399, 22.800], difference from submitted 0.007 [-0.011, 0.025] (p = 0.45238690327418146).

Electrical (development only, cross-validated F1): 0.542 to 0.709; submitted 0.650.
