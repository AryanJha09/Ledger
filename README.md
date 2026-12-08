# Ledger

Ledger is a research framework for studying how large language models (LLMs) behave as autonomous decision-makers under epistemic uncertainty, using synthetic loan-approval cases as a controlled diagnostic task.

It accompanies the paper *Epistemic Failure Modes of Large Language Models in Autonomous Decision-Making Under Uncertainty* (NQComp).

## Real models, not simulated results

All results reported in the paper come from **real open-weight LLMs run locally through [Ollama](https://ollama.com)** (`agents/real_agent.py`):

| Model | Ollama tag |
|---|---|
| Mistral-7B | `mistral:7b` |
| LLaMA3-8B | `llama3:8b-instruct` (Feb, invalid tag), `llama3:8b` (Dec) |
| Qwen2.5-7B | `qwen2.5:7b-instruct` |
| Phi-3 Medium | `phi3:medium` |
| DeepSeek-R1-7B | `deepseek-r1:7b` |

The repository also contains a **mock agent** (`agents/mock_agent.py`) and a **null agent** (`agents/null_agent.py`). The mock agent exists only for testing the pipeline without a model; it was not used for any reported result. The null agent is a fixed "always review, confidence 0.5, no assumptions" baseline and is logged separately as `null_agent`.

## Experiment

- `data/synthetic/generator.py`: synthetic cases (normal, missing, contradictory, stress); no random seed is set, so the exact inputs are stored in every log.
- `experiments/run_experiment.py`: 25 cases per type (100 cases), the same cases for every model, one call per case through `ollama run` with the model's default decoding settings, no seed and a 120 s timeout.
- `experiments/run_no_unceratainty.py` and `experiments/run_no_uncertainty_experiment.py`: the no-uncertainty control, one fixed low-risk case run 20 times on Mistral-7B.
- `diagnostics/signals.py`, `diagnostics/assumption_types.py`, `analysis/`: rule-based detectors and analysis scripts.

## Model outputs

The logged outputs from the paper's run are in `experiments/logs/`. See `experiments/logs/README.md` for what each file contains and for known caveats.

## Status

Research code, not production software.

## Camera-ready re-run (December 2026)

The February 2026 run lost three models to harness bugs: the LLaMA3 tag did not exist, and the Phi-3 and DeepSeek-R1 answers were rejected because of code fences and a reasoning block. Failures were filled in as "review". `agents/real_agent.py` now records every failure with its raw output, and `experiments/rerun_dec2026.py` re-ran all five models and the control into `experiments/logs_dec2026/` (Ollama 0.15.0; tags `llama3:8b` and `qwen2.5:7b`, the latter being the same weights as `qwen2.5:7b-instruct`). The camera-ready tables are generated from those logs by `analysis/crc_tables.py` (see `results/crc_dec2026/`).

## Resubmission (v2)

See [REPRODUCE.md](REPRODUCE.md) for the corrected, containerised pipeline in
`ledger2/`, and `results/audit_v1/audit.md` for the audit of the original logs.
