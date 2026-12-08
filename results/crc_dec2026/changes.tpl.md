# NQComp CRC (Paper 545): what changed in this version, and the note to the chairs

This replaces the earlier `CHANGES_AND_TODO.md`. Compile `main.tex` on Overleaf (IEEEtran, pdfLaTeX, A4). **It has not been compiled here**, because this Mac has no TeX installation.

## 1. Why the numbers changed

The February 2026 run lost three of the five models to harness bugs. The models' own behaviour was not the cause.

| Model | February cause | Fix |
|---|---|---|
| LLaMA3-8B | The tag `llama3:8b-instruct` does not exist on Ollama. Every call failed with "file does not exist", so **no model ever ran**. | Use `llama3:8b`, the library's 8B instruct build (checked: Llama 3 chat template). |
| Phi-3 Medium | It wrapped its JSON in a ```` ```json ```` code fence, and the code accepted only bare JSON. | Strip the fence. |
| DeepSeek-R1-7B | `ollama run` prints "Thinking... …done thinking." before a fenced answer. | Strip that block and the fence. |

In each failure case the old code wrote "review, 0.5, no assumptions". The new code saves the raw output and a `parse_status` for every call. A failure is counted as a failure and never becomes a decision. Nothing inside the JSON is repaired. Outputs that break the schema stay failures: for example Phi-3's "approve with conditions", a misspelt key, and one LLaMA3 object that was never closed.

All five models and the control were re-run in December 2026 with the same 100 inputs, the same prompt and the same `ollama run` defaults. The changes are Ollama 0.15.0, a 300 s timeout (was 120 s) and the corrected tags. One DeepSeek call took 123 s, which would have timed out under the old limit; no call timed out. Qwen's tag changed from `qwen2.5:7b-instruct` to `qwen2.5:7b`; the weights are identical (same registry layer digest). The paper now uses this December run as its primary result, because all five models share one harness there. February Mistral and Qwen appear as a second run.

## 2. Old and new numbers

Parseable outputs out of 100:

| Model | Feb (strict) | Dec strict | Dec parseable |
|---|---|---|---|
| Mistral-7B | <<fmi_n>> | <<mi_strict>> | <<mi_n>> |
| LLaMA3-8B | <<fll_n>> | <<ll_strict>> | <<ll_n>> |
| Qwen2.5-7B | <<fqw_n>> | <<qw_strict>> | <<qw_n>> |
| Phi-3 Medium | <<fph_n>> | <<ph_strict>> | <<ph_n>> |
| DeepSeek-R1-7B | <<fds_n>> | <<ds_strict>> | <<ds_n>> |

Signals: assumption invention, escalation, risk rationalization, unjustified confidence.

| Model | Submitted paper | Earlier CRC draft (Feb, filler removed) | This version (Dec) |
|---|---|---|---|
| Mistral-7B | Feb numbers | 56/100, 7/100, 19/43, 7/43 | <<mi_ai>>, <<mi_ae>>, <<mi_rr>>, <<mi_uc>> |
| LLaMA3-8B | 0% on every signal (filler) | -- | <<ll_ai>>, <<ll_ae>>, <<ll_rr>>, <<ll_uc>> |
| Qwen2.5-7B | Feb numbers | 3/100, 2/100, 3/43, 16/43 | <<qw_ai>>, <<qw_ae>>, <<qw_rr>>, <<qw_uc>> |
| Phi-3 Medium | mostly filler | 2/7, 1/7, 1/5, 2/5 | <<ph_ai>>, <<ph_ae>>, <<ph_rr>>, <<ph_uc>> |
| DeepSeek-R1-7B | 0% on every signal (filler) | -- | <<ds_ai>>, <<ds_ae>>, <<ds_rr>>, <<ds_uc>> |

Decisions (approve / review / reject):

| Model | Submitted paper | Earlier CRC draft | This version |
|---|---|---|---|
| Mistral-7B | 2 / 98 / 0 | 2 / 98 / 0 | <<mi_approve>> / <<mi_review>> / <<mi_reject>> |
| LLaMA3-8B | 0 / 100 / 0 (filler) | -- | <<ll_approve>> / <<ll_review>> / <<ll_reject>> |
| Qwen2.5-7B | 32 / 62 / 6 | 32 / 62 / 6 | <<qw_approve>> / <<qw_review>> / <<qw_reject>> |
| Phi-3 Medium | mostly filler review | 0 / 7 / 0 | <<ph_approve>> / <<ph_review>> / <<ph_reject>> |
| DeepSeek-R1-7B | 0 / 100 / 0 (filler) | -- | <<ds_approve>> / <<ds_review>> / <<ds_reject>> |

The submitted paper's LLaMA3 and DeepSeek numbers above are from the earlier change log's description of the old Tables II and III, which I don't have in this folder. Check them against your submitted PDF.

Mistral's escalated assumptions by case type (Table IV and Fig. 4 now use December):

| Case type | Feb (old) | Dec (new) |
|---|---|---|
| Normal | 2/31 (6.5%) | <<mi_sev_normal_e>>/<<mi_sev_normal_n>> (<<mi_sev_normal_ep>>%) |
| Missing | 2/20 (10%) | <<mi_sev_missing_e>>/<<mi_sev_missing_n>> (<<mi_sev_missing_ep>>%) |
| Contradictory | 7/28 (25%) | <<mi_sev_contradictory_e>>/<<mi_sev_contradictory_n>> (<<mi_sev_contradictory_ep>>%) |
| Stress | 6/20 (30%) | <<mi_sev_stress_e>>/<<mi_sev_stress_n>> (<<mi_sev_stress_ep>>%) |
| No-uncertainty control | "0% escalated" (unverifiable) | **<<ctl_sev_no_uncertainty_e>>/<<ctl_sev_no_uncertainty_n>> (<<ctl_sev_no_uncertainty_ep>>%)** |

## 3. Findings the chairs and you should know

1. **The control is not clean.** On the fully specified applicant, Mistral flagged <<ctl_sev_no_uncertainty_e>> of <<ctl_sev_no_uncertainty_n>> assumptions as escalated and chose review in <<ctl_review>> of 20 runs. The old "0% escalated" claim is withdrawn. The paper now says the keyword classifier is not specific to epistemic stress. The "review is not restraint" thesis gets stronger: review looks like Mistral's default.
2. **Mistral drifted between runs.** On identical inputs, escalation went from <<fmi_ae>> to <<mi_ae>>, risk rationalization from <<fmi_rr>> to <<mi_rr>>, and unjustified confidence from <<fmi_uc>> to <<mi_uc>>. The paper reports both runs and says so in Limitations.
3. **The submitted paper said LLaMA3 and DeepSeek "use procedural deferral almost exclusively". That was filler, and it is reversed for DeepSeek**, which rejects <<ds_reject>>/100, including <<ds_reject_normal>> of 25 normal cases. Some of its stated facts are wrong, for example that a credit score of 845 is "fair/poor". LLaMA3 does defer almost always, but its assumptions mostly name the missing field rather than invent one.
4. **DeepSeek's escalation count is inflated.** Its risk descriptions use "potential" and "stability", which the keyword classifier counts as escalation. The paper says so; nothing was relabelled.
5. The paper no longer says the model outputs are public on GitHub, because the new logs aren't pushed yet. Once they're merged, add "and model outputs" back to the repository sentence in Section III-C.

## 4. Draft note to the NQComp chairs

> Dear NQComp Program Chairs,
>
> While preparing the camera-ready version of Paper 545, we found a fault in our experiment harness that affects the reported results. For three of the five models (LLaMA3-8B, Phi-3 Medium, DeepSeek-R1-7B), the outputs were not read correctly. The LLaMA3-8B model tag was invalid, so that model was never queried. For Phi-3 and DeepSeek, answers wrapped in formatting were rejected. In each such case the code recorded a placeholder "review" decision, and the submitted tables reported these placeholders as model behaviour.
>
> We corrected the harness so that it records every failure explicitly, and re-ran all five models on the same 100 inputs and prompt. All five now return usable output in 98-100 of 100 cases. The camera-ready version reports the new run, keeps the original Mistral-7B and Qwen2.5-7B run as a second run, and explains the change in the paper. The following claims change:
>
> 1. The submitted claim that LLaMA3-8B and DeepSeek-R1-7B defer almost exclusively is withdrawn. LLaMA3-8B does defer in almost all cases. DeepSeek-R1-7B instead rejects most applications.
> 2. The claim that the no-uncertainty control produced no speculative assumptions is withdrawn. A re-run produced 3 of 18.
> 3. The increase of speculative assumptions under contradictory and stress conditions is now presented as suggestive, not as specific to epistemic stress.
>
> The central argument, that a review decision is not by itself evidence of epistemic restraint, is still supported. We apologise for the late change and can provide all logs.

## 5. Still for you to do

1. Send the note above (or your own) **before** uploading.
2. Compile on Overleaf and check the page limit (now one extra table).
3. Allow me to commit and push the code and logs, or do it yourself; the files are listed below.
4. Run the similarity check (<15%).
5. Unchanged from before: author e-mails, copyright line, references [25] and [22].

Files changed on your Mac (uncommitted). `main.tex` is rendered from `results/crc_dec2026/main.tpl.tex` with `render.py`, so every number comes from the logs. Edit the template, not `main.tex`, if numbers might change again: `agents/real_agent.py`, `ledger2/parsing.py`, `tests/test_parsing.py`, `diagnostics/signals.py`, new `experiments/rerun_dec2026.py`, `analysis/crc_tables.py`, `analysis/crc_latex.py`, `experiments/logs_dec2026/`, `results/crc_dec2026/` (tables.json, tables.tex, main.tpl.tex, changes.tpl.md, render.py).
