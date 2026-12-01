# Reproducing the Mac revision

The workspace root is ~/GROVE_revision. The revision runs on Python 3.11.9. Source files come from the November 14 archive and retain its GROVE directory hierarchy under source/. The input overlay private/input contains directory links named runs, runs_posthoc, results, results_posthoc, freeze, lists, packet and reports pointing to the corresponding final release folders. Its tools and logs directories are writable revision-only directories. revision_data.py sets GROVE_ROOT to that overlay, imports the archived hazard taxonomy from the complete PC packet and points the data loader to the extracted training shards. The locked parquet has no role.

The source verification log lists the restored development images. Restore exactly those two absent paths from the duplicate map. The run code in this package includes the copied scoring functions. The Mac copy of grove_common.py reads GROVE_ROOT from the environment.

Run revision_acceptance.py first. Its JSON must say passed. revision_images.py prepares training-derived private JPEGs and verifies all archived model-input checksums. revision_embeddings.py uses the submitted OpenAI ViT-B-32 weights. revision_checks.py, revision_thresholds.py, revision_ablation.py, revision_leakage.py, revision_errors.py and revision_operating_points.py produce A and B outputs. Run revision_checks.py before revision_leakage.py, which adds the image-only pool probe to A3. Run from the revision virtual environment with -B, a local writable Matplotlib cache and private model caches.

revision_pilots.py performs the calibration pilots. revision_run_full.py takes a job ID and exact model tag. It checks the measured forecast and calls only the selected job. Freeze files record the threshold before final inference. Every model job uses a local device or localhost endpoint. Runtime digests and experiment configurations accompany the JSON-lines files. A matching terminal record is required to skip an image. A nonterminal call failure can be resumed. The private model lock protects simultaneous jobs. No external model API is used.

revision_report.py assembles the measured results and flags pending controls. revision_package.py includes only code, results, reports, logs and new runs. The two report figures contain aggregate data. Dataset images, model files, the author form and contact sheets stay in private/.


The local official Ollama 0.40.18 server listens on 127.0.0.1:11436 with the model store in private/ollama-models. The official macOS package digest and all model digests are in logs/runtime_inventory.json. Detector checkpoints are read from private/hf/hub. Run the network-independent evaluation with HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1. A reproducible priority run, after the server and weights are available, is:

```sh
cd ~/GROVE_revision
export HF_HOME="$PWD/private/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export PYTORCH_ENABLE_MPS_FALLBACK=1 MPLCONFIGDIR="$PWD/private/mpl"
caffeinate -dimsu venv/bin/python -B code/revision_pilots.py
caffeinate -dimsu venv/bin/python -B code/revision_sequence.py --only C1 C2 C0
```

Each C1 threshold file records the balanced calibration thresholds, the 11.8 percent prevalence thresholds, the development-fit thresholds, and the fixed 0.5 control. A full C1 run preserves token alternatives for all scored questions. The official d3 source used by Mac scores each question independently. [Tagged d3 source](https://github.com/ollama/ollama/blob/v0.40.18/decision/d3.go#L12-L16)
