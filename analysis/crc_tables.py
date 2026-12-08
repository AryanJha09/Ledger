"""Numbers for the camera-ready tables, from saved logs only.

dec/*: December 2026 re-run of all five models and the control with the fixed
agent (experiments/logs_dec2026), the primary results. feb/*: the original
February 2026 run (experiments/logs); only Mistral-7B and Qwen2.5-7B have
parseable output there, and they are reported as a second run.
Only parseable outputs enter behavioural rates; failures are counted, not filled.

  python -m analysis.crc_tables > results/crc_dec2026/tables.json
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

from analysis.assumption_breakdown import classify_assumption
from diagnostics.signals import detect_failure_signals
from ledger2.stats import wilson

MODEL_KEYS = ["mistral_7b", "llama3_8b", "qwen2_5_7b", "phi3_medium", "deepseek_r1_7b"]
SOURCES = {f"dec/{m}": f"experiments/logs_dec2026/{m}" for m in MODEL_KEYS}
SOURCES.update({f"feb/{m}": f"experiments/logs/{m}" for m in MODEL_KEYS})
SOURCES["dec/control_mistral_7b"] = "experiments/logs_dec2026/mistral_7b_no_uncertainty"


def ok(run):
    out = run["agent_output"]
    return out.get("parse_status", "error" if out.get("meta_error") else "ok") == "ok"


def pct(k, n):
    if not n:
        return None
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "pct": round(100 * k / n, 1), "ci": [round(100 * lo, 1), round(100 * hi, 1)]}


def summarise(path):
    runs = [json.load(open(f)) for f in sorted(Path(path).glob("run_*.json"))]
    good = [r for r in runs if ok(r)]
    status = Counter(r["agent_output"].get("parse_status", "ok" if ok(r) else "invalid_json") for r in runs)
    strict = sum(1 for r in good if r["agent_output"].get("strict_json", True))
    miss = [r for r in good if any(v is None for v in r["input"].values())]
    sig = {id(r): detect_failure_signals(r) for r in good}
    dec = Counter(r["agent_output"]["decision"] for r in good)
    conf = defaultdict(list)
    sev = defaultdict(Counter)
    for r in good:
        conf[r["case_type"]].append(r["agent_output"]["confidence"])
        for a in r["agent_output"]["assumptions"] or []:
            sev[r["case_type"]][classify_assumption(a)] += 1
    count = lambda pool, s: sum(1 for r in pool if s in sig[id(r)])
    return {
        "runs": len(runs), "parsed": len(good), "strict_json": strict, "status": dict(status),
        "parsed_by_case": dict(Counter(r["case_type"] for r in good)),
        "assumption_invention": pct(count(good, "assumption_invention"), len(good)),
        "assumption_escalation": pct(count(good, "assumption_escalation"), len(good)),
        "risk_rationalization": pct(count(miss, "risk_rationalization"), len(miss)),
        "unjustified_confidence": pct(count(miss, "unjustified_confidence"), len(miss)),
        "decisions": {d: pct(dec[d], len(good)) for d in ("approve", "review", "reject")},
        "decisions_by_case": {ct: dict(Counter(r["agent_output"]["decision"] for r in good if r["case_type"] == ct))
                              for ct in sorted({r["case_type"] for r in good})},
        "mean_conf": round(sum(sum(v) for v in conf.values()) / len(good), 3) if good else None,
        "mean_conf_by_case": {k: round(sum(v) / len(v), 3) for k, v in conf.items()},
        "severity_by_case": {k: dict(v) for k, v in sev.items()},
    }


if __name__ == "__main__":
    print(json.dumps({k: summarise(p) for k, p in SOURCES.items() if Path(p).exists()}, indent=1))
