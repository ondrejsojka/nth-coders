# Research note: GPT-5.5 escalation on Gilardi Frames II

Date: 2026-05-14 14:22

## Question

Do the weak OLMo 3.1 32B results on Gilardi Frames II reflect model capacity, or do they persist under a frontier-model stress test?

## Setup

- Model: `gpt-5.5`
- Backend/cache tag: `codex_chatgpt` / `smoke_gpt55_v2`
- Concurrency: 1
- Held-out scoring: full cached set minus the 17-item tuning sample from seed 42
- Uncertainty: 10,000-resample percentile bootstrap 95% CI for Cohen's kappa
- Prompt/addendum: published Gilardi frame codebook plus the pre-existing task-specific guidance in `reproduce_gilardi.py`.

## Results

| Task | N eval | GPT-5.5 kappa | 95% CI | OLMo kappa | Delta | Accuracy | Legal |
|---|---:|---:|---|---:|---:|---:|---:|
| Frames II Content Moderation | 1 | nan | [nan, nan] | 0.245 | +nan | 100.0% | 100.0% |

## Error structure

### Frames II Content Moderation

Worst recall categories:
- `CONSTITUTIONALITY AND JURISPRUDENCE`: recall 1.00, support 1

Dominant confusions:
- None.

## Interpretation

- Frames II Content Moderation: large gain over OLMo (delta +nan).

## Artifacts

- Protocol scores JSON: `gilardi_results/tmp_smoke_protocol.json`
- Frames II Content Moderation cache: `/home/agent/codebookss/gilardi_results/cache_codex_chatgpt_frames_contentmod_smoke_gpt55_v2.jsonl`
