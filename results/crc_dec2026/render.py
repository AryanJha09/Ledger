"""Render <<key>> tokens in a template from results/crc_dec2026/tables.json."""
import json, re, sys
d = json.load(open("./results/crc_dec2026/tables.json"))
SHORT = {"mi": "mistral_7b", "ll": "llama3_8b", "qw": "qwen2_5_7b", "ph": "phi3_medium", "ds": "deepseek_r1_7b"}
V = {}
def put(prefix, c):
    V[prefix + "_runs"] = c["runs"]; V[prefix + "_n"] = c["parsed"]; V[prefix + "_strict"] = c["strict_json"]
    for s, a in [("assumption_invention", "ai"), ("assumption_escalation", "ae"), ("risk_rationalization", "rr"), ("unjustified_confidence", "uc")]:
        x = c[s]
        V[f"{prefix}_{a}"] = "--" if not x else f"{x['k']}/{x['n']}"
        V[f"{prefix}_{a}_k"] = "--" if not x else x["k"]
        V[f"{prefix}_{a}_nn"] = "--" if not x else x["n"]
        V[f"{prefix}_{a}_p"] = "--" if not x else f"{x['pct']:.0f}\\%"
        V[f"{prefix}_{a}_ci"] = "--" if not x else f"{x['ci'][0]:.0f}--{x['ci'][1]:.0f}\\%"
    for k in ("approve", "review", "reject"):
        x = c["decisions"][k]
        V[f"{prefix}_{k}"] = "--" if not x else x["k"]
        V[f"{prefix}_{k}_p"] = "--" if not x else f"{x['pct']:.0f}\\%"
        V[f"{prefix}_{k}_ci"] = "--" if not x else f"{x['ci'][0]:.0f}--{x['ci'][1]:.0f}\\%"
    V[prefix + "_conf"] = f"{c['mean_conf']:.2f}" if c["mean_conf"] is not None else "--"
    for ct, v in c["mean_conf_by_case"].items():
        V[f"{prefix}_conf_{ct}"] = f"{v:.2f}"
    for ct, dd in c["decisions_by_case"].items():
        for k in ("approve", "review", "reject"):
            V[f"{prefix}_{k}_{ct}"] = dd.get(k, 0)
    for ct, sv in c["severity_by_case"].items():
        n = sum(sv.values()); e = sv.get("escalated", 0); b = sv.get("benign", 0)
        V[f"{prefix}_sev_{ct}_n"] = n; V[f"{prefix}_sev_{ct}_e"] = e; V[f"{prefix}_sev_{ct}_b"] = b
        V[f"{prefix}_sev_{ct}_g"] = sv.get("degenerate", 0)
        V[f"{prefix}_sev_{ct}_ep"] = f"{100*e/n:.1f}"; V[f"{prefix}_sev_{ct}_bp"] = f"{100*b/n:.1f}"
for s, m in SHORT.items():
    put(s, d[f"dec/{m}"]); put("f" + s, d[f"feb/{m}"])
put("ctl", d["dec/control_mistral_7b"])
sys.path.insert(0, "/Users/aryanjha/Documents/Ledger")
from ledger2.stats import wilson
for ct in ("normal", "missing", "contradictory", "stress", "no_uncertainty"):
    p = "ctl" if ct == "no_uncertainty" else "mi"
    if f"{p}_sev_{ct}_n" in V:
        lo, hi = wilson(V[f"{p}_sev_{ct}_e"], V[f"{p}_sev_{ct}_n"])
        V[f"{p}_sev_{ct}_ci"] = f"{100*lo:.1f}--{100*hi:.1f}\\%"
import glob
V["ds_uc_reject"] = sum(1 for f in glob.glob("./experiments/logs_dec2026/deepseek_r1_7b/*.json")
    if (lambda r: r["agent_output"]["parse_status"] == "ok" and any(v is None for v in r["input"].values())
        and r["agent_output"]["confidence"] >= 0.8 and r["agent_output"]["decision"] == "reject")(json.load(open(f))))
V["maxwall"] = round(max(json.load(open(f))["agent_output"].get("wall_seconds") or 0 for f in glob.glob("./experiments/logs_dec2026/*/*.json")))
text = open(sys.argv[1]).read()
missing = set(re.findall(r"<<(\w+)>>", text)) - set(V)
if missing:
    sys.exit(f"unknown tokens: {sorted(missing)}")
sys.stdout.write(re.sub(r"<<(\w+)>>", lambda m: str(V[m.group(1)]), text))
