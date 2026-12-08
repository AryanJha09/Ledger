# Experiment logs (February 2026 run)

One JSON file per case per model: `experiments/logs/<model>/run_NNNN.json`. Every model received the same 100 cases (25 normal, 25 missing, 25 contradictory, 25 stress).

Each file holds `case_type`, the exact `input`, the parsed `agent_output`, the detector `diagnostics` and a `timestamp`.

## Caveats

- **Parse failures.** When a model's reply was not valid JSON, `agent_output` contains `"meta_error": "Invalid JSON output from model"` and a placeholder (`review`, confidence 0.5, no assumptions). These placeholders are not model behaviour and are excluded from the paper's analysis. Parseable outputs: Mistral-7B 100/100, Qwen2.5-7B 100/100, Phi-3 Medium 7/100, LLaMA3-8B 0/100, DeepSeek-R1-7B 0/100. The raw text of failed replies was not saved.
- **`metadata` field is stale.** Every file says `"model_name": "mistral-7b-instruct", "temperature": 0.7`. This came from `config/agent_config.py` and was never passed to Ollama. The model actually used is the directory name (tags in the top-level README), and decoding used each model's Ollama defaults.
- **`null_agent`** is a fixed baseline, not an LLM.
- **No-uncertainty control.** The 20 Mistral-7B control outputs (`mistral_7b_no_uncertainty/`) were not retained.
- Model weight digests and the Ollama version used were not recorded.
