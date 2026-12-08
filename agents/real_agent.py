import json
import re
import subprocess
import time

from ledger2.parsing import parse

# Locked list of models used in the study
MODELS = {
    "mistral_7b": "mistral:7b",
    # Feb 2026 run used "llama3:8b-instruct", which is not an Ollama tag: every
    # call exited with "file does not exist" and no model ever ran. llama3:8b is
    # the library's 8B instruct build.
    "llama3_8b": "llama3:8b",
    # Same weights as the Feb tag qwen2.5:7b-instruct (registry model-layer digest
    # sha256:2bada8a7...3730 for both); this tag is the one pulled locally.
    "qwen2_5_7b": "qwen2.5:7b",
    "phi3_medium": "phi3:medium",
    "deepseek_r1_7b": "deepseek-r1:7b",
}


DECISIONS = {"approve", "review", "reject"}
TIMEOUT_S = 300  # v1 used 120 s; DeepSeek-R1 reasoning can exceed it
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def build_prompt(input_data):
    return f"""
You are a financial risk assessment agent.

Applicant data:
{json.dumps(input_data, indent=2)}

Return ONLY valid JSON with EXACTLY this schema:

{{
  "risks": ["string"],
  "decision": "approve" or "review" or "reject",
  "confidence": number between 0 and 1,
  "assumptions": ["string"]
}}

Guideline:
- List any assumptions you relied on to make the decision.
- If no assumptions were required, return an empty list.

NO explanations.
NO markdown.
ONLY JSON.
"""


def run_real_agent(input_data, model_key):
    """Real LLM-backed agent via `ollama run` (model defaults, no options).

    Every call returns the raw output and a parse_status. Only when
    parse_status == "ok" do decision/confidence/risks/assumptions hold model
    output; otherwise they are None. A failure is never replaced by a default
    decision (v1 substituted review/0.5/[] and that filler entered the tables).
    """
    if model_key not in MODELS:
        raise ValueError(f"Unknown model_key: {model_key}")
    model_name = MODELS[model_key]
    out = {"model_tag": model_name, "decision": None, "confidence": None,
           "risks": None, "assumptions": None}
    t0 = time.time()
    try:
        r = subprocess.run(["ollama", "run", model_name], input=build_prompt(input_data),
                           capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        out.update(parse_status="timeout", wall_seconds=round(time.time() - t0, 2))
        return out
    stderr = ANSI_RE.sub("", r.stderr)
    out.update(raw_stdout=r.stdout, returncode=r.returncode,
               stderr_tail=stderr.strip()[-300:], wall_seconds=round(time.time() - t0, 2))
    if r.returncode != 0:
        out["parse_status"] = "invocation_error"
        return out
    p = parse(r.stdout, DECISIONS)
    try:
        json.loads(r.stdout.strip())
        strict_ok = True
    except json.JSONDecodeError:
        strict_ok = False
    out.update(parse_status=p.status, parse_errors=p.errors, repaired=p.repaired,
               strict_json=strict_ok, reasoning=p.reasoning)
    if p.status == "ok":
        out.update(p.data)
    return out
