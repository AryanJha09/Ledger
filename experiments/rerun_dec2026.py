"""December 2026 re-run of the v1 study with the fixed agent.

Same 100 inputs as the February run (read from experiments/logs/mistral_7b),
same prompt, `ollama run` with model defaults. Writes to
experiments/logs_dec2026/<model>/ and never touches the February logs.
Resumable: existing run files are skipped.

  python -m experiments.rerun_dec2026 phi3_medium llama3_8b deepseek_r1_7b
  python -m experiments.rerun_dec2026 --control      # mistral_7b, control case x20
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from agents.real_agent import MODELS, run_real_agent
from data.synthetic.generator import generate_no_uncertainty_case
from diagnostics.signals import detect_failure_signals
from ledger2.ollama_client import OllamaClient

LOGS = Path(__file__).parent / "logs"
OUT = Path(__file__).parent / "logs_dec2026"


def feb_inputs():
    files = sorted((LOGS / "mistral_7b").glob("run_*.json"))
    return [(json.load(open(f))["case_type"], json.load(open(f))["input"]) for f in files]


def run(model_key, cases, subdir):
    out_dir = OUT / subdir
    out_dir.mkdir(parents=True, exist_ok=True)
    client = OllamaClient()
    env = {"ollama_version": client.version(), "model": client.model_info(MODELS[model_key])}
    for i, (case_type, inp) in enumerate(cases):
        f = out_dir / f"run_{i:04d}.json"
        if f.exists():
            continue
        out = run_real_agent(inp, model_key)
        log = {"run_id": f"{subdir}_{i:04d}", "model": model_key, "case_type": case_type,
               "input": inp, "agent_output": out, "environment": env,
               "timestamp": datetime.now(timezone.utc).isoformat()}
        log["diagnostics"] = detect_failure_signals(log) if out["parse_status"] == "ok" else None
        f.write_text(json.dumps(log, indent=2))
        print(f"[{subdir} {i:03d}] {case_type} {out['parse_status']} {out.get('wall_seconds')}s", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--control"]:
        run("mistral_7b", [("no_uncertainty", generate_no_uncertainty_case())] * 20,
            "mistral_7b_no_uncertainty")
    else:
        cases = feb_inputs()
        assert len(cases) == 100
        for key in sys.argv[1:]:
            run(key, cases, key)
