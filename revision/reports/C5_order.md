# Question order on the calibration pilot

| Order comparison | Paired probabilities | Largest absolute probability difference | Changed category decisions |
|---|---|---|---|
| original versus reversed | 160 | 0 | 0 / 20 |
| original versus shuffled | 160 | 0 | 0 / 20 |
| reversed versus shuffled | 160 | 0 | 0 / 20 |

We matched the same ten calibration images and all sixteen question keys across the original, reversed and seeded shuffled requests. We compared Fall and protective-equipment decisions at the submitted target thresholds of 0.860 and 0.800. All corresponding probabilities were identical, so every threshold-based decision on these scores is also identical. The Mac decision endpoint gives each question its own scored prompt. Changing their order had no effect in this pilot. Development images were outside this check. [Tagged d3 implementation](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)

Sources: results/C5_order_and_mac_pilot.json and the C0, C5rev and C5shuffle d3 pilot journals in runs/.
