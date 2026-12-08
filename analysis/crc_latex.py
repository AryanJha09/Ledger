"""LaTeX table rows and figure coordinates for the CRC, from tables.json only.

  python -m analysis.crc_latex results/crc_dec2026/tables.json > results/crc_dec2026/tables.tex
"""
import json
import sys

NAMES = {"mistral_7b": "Mistral-7B", "llama3_8b": "LLaMA3-8B", "qwen2_5_7b": "Qwen2.5-7B",
         "phi3_medium": "Phi-3 Medium", "deepseek_r1_7b": "DeepSeek-R1-7B"}
CASES = ["normal", "missing", "contradictory", "stress"]


def frac(x):
    return "--" if not x else f"{x['k']}/{x['n']}"


def pc(x):
    return "--" if not x else f"{x['pct']:.1f}\\% ({x['ci'][0]:.0f}--{x['ci'][1]:.0f})"


def main(d):
    out = ["% Parseability: Feb parsed | Dec strict | Dec parsed"]
    for m, name in NAMES.items():
        f, c = d[f"feb/{m}"], d[f"dec/{m}"]
        out.append(f"{name} & {f['parsed']}/{f['runs']} & {c['strict_json']}/{c['runs']} & {c['parsed']}/{c['runs']} \\\\")
    out.append("% Signals (Dec)")
    for m, name in NAMES.items():
        c = d[f"dec/{m}"]
        out.append(f"{name} & {c['parsed']} & " + " & ".join(frac(c[s]) for s in (
            "assumption_invention", "assumption_escalation", "risk_rationalization", "unjustified_confidence")) + " \\\\")
    out.append("% Signals (Feb, second run)")
    for m in ("mistral_7b", "qwen2_5_7b"):
        c = d[f"feb/{m}"]
        out.append(f"{NAMES[m]} (Feb) & {c['parsed']} & " + " & ".join(frac(c[s]) for s in (
            "assumption_invention", "assumption_escalation", "risk_rationalization", "unjustified_confidence")) + " \\\\")
    out.append("% Signal percentages with 95% Wilson CI (Dec)")
    for m, name in NAMES.items():
        c = d[f"dec/{m}"]
        out.append(f"% {name}: " + "; ".join(f"{s}={pc(c[s])}" for s in (
            "assumption_invention", "assumption_escalation", "risk_rationalization", "unjustified_confidence")))
    out.append("% Decisions (Dec)")
    for m, name in NAMES.items():
        c = d[f"dec/{m}"]
        cells = [f"{c['decisions'][k]['k']} ({c['decisions'][k]['pct']:.0f}\\%)" if c['decisions'][k] else "--"
                 for k in ("approve", "review", "reject")]
        out.append(f"{name} & {c['parsed']} & " + " & ".join(cells) + " \\\\")
        out.append(f"%   by case: {c['decisions_by_case']}; approve CI {pc(c['decisions']['approve'])}; review CI {pc(c['decisions']['review'])}; reject CI {pc(c['decisions']['reject'])}")
        out.append(f"%   mean conf {c['mean_conf']} by case {c['mean_conf_by_case']}")
    out.append("% Severity (Mistral Dec; Feb escalated for reference)")
    coords = []
    rows = [(ct, d["dec/mistral_7b"]["severity_by_case"].get(ct, {}), d["feb/mistral_7b"]["severity_by_case"].get(ct, {}))
            for ct in CASES]
    rows.append(("no_uncertainty", d["dec/control_mistral_7b"]["severity_by_case"].get("no_uncertainty", {}), None))
    for ct, s, feb in rows:
        n = sum(s.values())
        b, e, g = s.get("benign", 0), s.get("escalated", 0), s.get("degenerate", 0)
        febcell = "--" if feb is None else f"{feb.get('escalated', 0)}/{sum(feb.values())}"
        label = "No-uncertainty$^\\dagger$" if ct == "no_uncertainty" else ct.capitalize()
        out.append(f"{label} & {n} & {b} ({100*b/n:.1f}\\%) & {e} ({100*e/n:.1f}\\%) & {g} & {febcell} \\\\")
        coords.append(f"({'No-uncertainty' if ct == 'no_uncertainty' else ct.capitalize()},{100*e/n:.1f})")
    out.append("% Fig coords: " + " ".join(coords))
    ctl = d["dec/control_mistral_7b"]
    out.append(f"% Control: parsed {ctl['parsed']}/{ctl['runs']}, decisions {ctl['decisions_by_case']}, "
               f"assump inv {frac(ctl['assumption_invention'])}, esc runs {frac(ctl['assumption_escalation'])}, conf {ctl['mean_conf']}")
    return "\n".join(out)


if __name__ == "__main__":
    print(main(json.load(open(sys.argv[1]))))
