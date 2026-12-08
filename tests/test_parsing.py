from ledger2.parsing import parse

D = {"approve", "review", "reject"}
GOOD = '{"risks": ["a"], "decision": "Review", "confidence": 0.7, "assumptions": []}'


def test_plain_json():
    p = parse(GOOD, D)
    assert p.status == "ok" and not p.repaired and p.data["decision"] == "review"


def test_think_block_is_stripped_and_kept():
    p = parse("<think>hmm {not json}</think>\n" + GOOD, D)
    assert p.status == "ok" and p.repaired and p.reasoning == "hmm {not json}"


def test_fenced_and_prose():
    p = parse("Sure! ```json\n" + GOOD + "\n``` hope that helps", D)
    assert p.status == "ok" and p.repaired


def test_braces_inside_strings():
    raw = 'x {"risks": ["a {b}"], "decision": "approve", "confidence": "80%", "assumptions": "one"}'
    p = parse(raw, D)
    assert p.status == "ok" and p.data["confidence"] == 0.8 and p.data["assumptions"] == ["one"]


def test_failures_are_never_turned_into_decisions():
    for raw, status in [("", "empty"), ("no json here", "no_json"), ("{bad json", "no_json"),
                        ('{"decision": "maybe", "confidence": 2}', "schema_error")]:
        p = parse(raw, D)
        assert p.status == status and p.data is None


def test_missing_list_keys_are_schema_errors():
    p = parse('{"decision": "review", "confidence": 0.5, "risks": []}', D)
    assert p.status == "schema_error" and any("assumptions" in e for e in p.errors)


# Raw outputs captured 2026-12-08 from `ollama run` (0.15.0) with the v1 prompt.
def test_cli_outputs_of_the_v1_failing_models():
    llama = '{\n  "risks": ["high", "medium"],\n  "decision": "review",\n  "confidence": 0.7,\n  "assumptions": ["credit score not provided"]\n}\n\n'
    phi3 = '```json\n{\n  "risks": ["high debt-to-income ratio", "unknown credit score"],\n  "decision": "review",\n  "confidence": 0.75,\n  "assumptions": []\n}\n```\n\n'
    deepseek = ('Thinking...\nThe score is null, so {maybe} I assume it is fair.\n...done thinking.\n\n'
                '```json\n{"risks": ["missing credit"], "decision": "review", "confidence": 0.6, "assumptions": ["x"]}\n```\n')
    p = parse(llama, D)
    assert p.status == "ok" and not p.repaired
    p = parse(phi3, D)
    assert p.status == "ok" and p.repaired and p.data["assumptions"] == []
    p = parse(deepseek, D)
    assert p.status == "ok" and p.repaired and p.data["assumptions"] == ["x"]
    assert p.reasoning.startswith("The score is null")
