# Research note: GPT-5.5 escalation on Gilardi Frames II

Date: 2026-05-14 17:04

## Question

Do the weak OLMo 3.1 32B results on Gilardi Frames II reflect model capacity, or do they persist under a frontier-model stress test?

## Setup

- Model: `gpt-5.5`
- Backend/cache tag: `codex_chatgpt` / `gpt55_codex_full_v1`
- Concurrency: 1
- Held-out scoring: full cached set minus the 17-item tuning sample from seed 42
- Uncertainty: 10,000-resample percentile bootstrap 95% CI for Cohen's kappa
- Prompt/addendum: published Gilardi frame codebook plus the pre-existing task-specific guidance in `reproduce_gilardi.py`.

## Results

| Task | N eval | GPT-5.5 kappa | 95% CI | OLMo kappa | OLMo 95% CI | Delta | Accuracy | Legal |
|---|---:|---:|---|---:|---|---:|---:|---:|
| Frames II Content Moderation | 294 | 0.324 | [0.258, 0.392] | 0.245 | [0.183, 0.308] | +0.079 | 52.4% | 100.0% |
| Frames II US Congress | 1388 | 0.429 | [0.401, 0.456] | 0.355 | [0.327, 0.383] | +0.073 | 48.7% | 100.0% |

The GPT-5.5 escalation produces a real but moderate improvement. On Congress, the GPT-5.5 interval is above the OLMo interval, so the gain is not just sampling noise. On Content Moderation, the intervals overlap, but the point estimate still moves in the expected direction. In neither task does GPT-5.5 turn Frames II into a high-agreement setup.

## Error structure

### Frames II Content Moderation

Worst recall categories:
- `OTHER`: recall 0.00, support 4
- `EXTERNAL REGULATION AND REPUTATION`: recall 0.00, support 1
- `LAW AND ORDER, CRIME AND JUSTICE`: recall 0.09, support 11
- `MORALITY`: recall 0.25, support 4
- `FAIRNESS AND EQUALITY`: recall 0.43, support 35

Dominant confusions:
- `POLICY PRESCRIPTION AND EVALUATION` -> `CONSTITUTIONALITY AND JURISPRUDENCE`: 48
- `POLICY PRESCRIPTION AND EVALUATION` -> `SECURITY AND DEFENSE`: 10
- `LAW AND ORDER, CRIME AND JUSTICE` -> `CONSTITUTIONALITY AND JURISPRUDENCE`: 9
- `FAIRNESS AND EQUALITY` -> `CONSTITUTIONALITY AND JURISPRUDENCE`: 8
- `POLICY PRESCRIPTION AND EVALUATION` -> `OTHER`: 5

The earlier OLMo failure mode was dominated by overuse of `POLITICAL`. GPT-5.5 does not repeat that exact pattern: it predicts `POLITICAL` only 14 times on the full Content Moderation cache. The new dominant error is over-attributing tweets to `CONSTITUTIONALITY AND JURISPRUDENCE`, especially when the gold label is `POLICY PRESCRIPTION AND EVALUATION`. This suggests the frontier model is reading the substantive legal/free-speech signal more aggressively, but still not tracking Gilardi's coder convention for when a proposed platform/government action should remain a policy-prescription frame.

### Frames II US Congress

Worst recall categories:
- `QUALITY OF LIFE`: recall 0.09, support 33
- `OTHER`: recall 0.23, support 172
- `MORALITY`: recall 0.29, support 92
- `EXTERNAL REGULATION AND REPUTATION`: recall 0.37, support 68
- `CULTURAL IDENTITY`: recall 0.40, support 10

Dominant confusions:
- `POLICY PRESCRIPTION AND EVALUATION` -> `ECONOMY`: 36
- `POLICY PRESCRIPTION AND EVALUATION` -> `HEALTH AND SAFETY`: 30
- `POLICY PRESCRIPTION AND EVALUATION` -> `FAIRNESS AND EQUALITY`: 25
- `EXTERNAL REGULATION AND REPUTATION` -> `SECURITY AND DEFENSE`: 24
- `HEALTH AND SAFETY` -> `POLICY PRESCRIPTION AND EVALUATION`: 23

Congress improves more cleanly than Content Moderation, but the confusion structure is still broad rather than localized. `POLICY PRESCRIPTION AND EVALUATION` remains the hardest high-support class: GPT-5.5 distributes it across `ECONOMY`, `HEALTH AND SAFETY`, and `FAIRNESS AND EQUALITY`. The model is often identifying the policy domain or rationale rather than the frame function that the Gilardi gold label uses.

## Interpretation

- Frames II Content Moderation: moderate gain over OLMo (delta +0.079).
- Frames II US Congress: moderate gain over OLMo (delta +0.073).

This is Outcome B from the task file, not Outcome C or D. The weak OLMo result was partly model-capability-limited, because GPT-5.5 improves both tasks and especially Congress. But the gain is not large enough to treat Frames II as solved by frontier-model escalation. The remaining errors look like codebook/label-geometry problems: high-granularity categories, overlapping policy domains, and tweets where coders apparently privilege frame function over salient issue content.

For the paper, the useful claim is therefore not "frontier models recover human-level frame coding." The cleaner contribution is that the validation protocol distinguishes a moderate capability gain from a defensible coder. GPT-5.5 changes the error surface and raises kappa, but it still leaves Frames II in the difficult/ambiguous bucket.

## Artifacts

- Protocol scores JSON: `gilardi_results/gpt55_codex_full_v1_protocol_scores.json`
- Frames II Content Moderation cache: `/home/agent/codebookss/gilardi_results/cache_codex_chatgpt_frames_contentmod_gpt55_codex_full_v1.jsonl`
- Frames II US Congress cache: `/home/agent/codebookss/gilardi_results/cache_codex_chatgpt_frames_congress_gpt55_codex_full_v1.jsonl`
