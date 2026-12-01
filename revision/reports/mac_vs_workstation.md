# Mac and workstation record

The revision used the official Ollama 0.40.18 build on an Apple M3 Max with 64 GiB of memory. The submitted experiments used Ollama 0.40.14 on a Windows workstation with an RTX A6000. All three model tags resolved to different files on the two machines. Sources are logs/runtime_inventory.json and the archived freeze/models.txt.

| Model | Mac digest prefix | Workstation digest prefix |
|---|---|---|
| d3:27b | 66f8405a50c4 | bdde0a6212d6 |
| qwen3.5:27b | 2d2e4b8fc7c0 | 7653528ba5cb |
| gemma4:31b | 92808281a855 | 6316f0629137 |

On the same ten calibration images, the mean absolute d3 probability difference was 0.011250879, across 160 image–question pairs. Its 95% interval from grouped image resampling was 0.011 [0.009, 0.013]. The two machines agreed on 20 of 20 target-category decisions. This small calibration pilot provides an early consistency check. The larger comparison is [PENDING: C0]. Source: results/C5_order_and_mac_pilot.json.

The team traced interrupted Mac runs to growth in MLX runner memory, with macOS terminating the process after roughly 100 images. The active runner now unloads the model every 40 completed images on the pass. The server configuration sets OLLAMA_CONTEXT_LENGTH to 32,768. The highest observed total d3 input across the three calibration pilots was 21,649 tokens summed over the questions. The tagged runtime checks each question separately, so its longest individual prompt was within this limit. The operating changes affect execution and recovery. Previously completed image records were retained. [d3 scoring code](https://github.com/ollama/ollama/blob/v0.40.18/mlxrunner/model/d3/score.go#L92-L116)

| Run file | Planned images | Valid images | Failed image-call attempts | Later completed successfully |
|---|---|---|---|---|
| C1_gemma4_31b_calibration.jsonl | 500 | 500 | 5 | 5 |
| C1_gemma4_31b_development.jsonl | 203 | 203 | 2 | 2 |
| C1_gemma4_31b_final.jsonl | 1000 | 1000 | 5 | 5 |
| C1_gemma4_31b_pilot.jsonl | 10 | 10 | 0 | 0 |
| C1_qwen3.5_27b_calibration.jsonl | 500 | 500 | 0 | 0 |
| C1_qwen3.5_27b_development.jsonl | 203 | 203 | 0 | 0 |
| C1_qwen3.5_27b_final.jsonl | 1000 | 1000 | 0 | 0 |
| C1_qwen3.5_27b_pilot.jsonl | 10 | 10 | 0 | 0 |

Every planned image has a valid terminal answer in every listed C1 journal. Failed attempts stay visible in the journals. The counts refer to failed image-call attempts recorded in the journal. Individual successful sub-questions inside a failed attempt are not separate failures. Source: results/mac_C1_retries.json.
