# GPT-5.5 Codebook-Addendum Iteration on Gilardi Frames II

Date: 2026-05-14  
Backend/model: `codex_chatgpt` / `gpt-5.5`  
Tasks: Frames II Content Moderation, Frames II Congress  
Primary evaluation: held-out items excluding the 100 development cases

## Summary

I applied the paper-style coder-training procedure: start from the published Gilardi Frames II codebook, use an empty addendum, sample 100 gold-labeled development cases, iteratively revise only a codebook addendum after inspecting failures, then evaluate the selected addendum on the full data.

The selected addendum is `gilardi_results/gpt55_addendum_v4.txt`. It was chosen after five iterations (`v0` through `v4`), stopping before the allowed maximum of ten because v4 was the best development result and the remaining errors were diffuse enough that additional edits risked overfitting the 100-case set.

Main held-out result:

| Task | Held-out N | Kappa | 95% CI | Accuracy | Legal parse |
|---|---:|---:|---:|---:|---:|
| Frames II Content Moderation | 261 | 0.470 | [0.385, 0.553] | 72.4% | 100.0% |
| Frames II Congress | 1355 | 0.435 | [0.406, 0.465] | 49.8% | 100.0% |

Against the OLMo baseline in `TASK-260514.md`, this is a large improvement for Content Moderation (0.245 -> 0.470) and a moderate improvement for Congress (0.355 -> 0.435). The interpretation is not "GPT-5.5 solves Frames II"; rather, frontier-model escalation plus coder-training addendum clearly helps, while Congress remains a soft-boundary frame task with persistent label-geometry problems.

## Protocol

I used a fixed 100-case development set with gold labels: 50 Content Moderation items and 50 Congress items, sampled with seed `260514` and saved in `gilardi_results/gpt55_addendum_dev100_indices.json`.

The model saw the original codebook plus the current addendum. I disabled the script's previous built-in task-specific guidance with `--no-task-guidance`, so the iteration was actually over the addendum rather than over hidden prompt text. The final full run used concurrency 1.

Development loop:

1. Run GPT-5.5 on the same 100 development cases.
2. Score against gold labels.
3. Inspect dominant confusions and representative errors.
4. Revise only the addendum.
5. Stop after v4 because development performance improved materially and remaining failures no longer pointed to one clear, low-risk rule.

## Development Trace

| Iteration | Addendum focus | Content Mod kappa | Content Mod acc. | Congress kappa | Congress acc. |
|---|---|---:|---:|---:|---:|
| v0 | Empty addendum | 0.227 | 46.0% | 0.366 | 42.0% |
| v1 | Initial PPE vs constitutional/political/public opinion rules | 0.359 | 76.0% | 0.410 | 48.0% |
| v2 | Correct v1 over-prediction of PPE; add economy/health/other boundaries | 0.401 | 64.0% | 0.602 | 64.0% |
| v3 | Refine Content Moderation Section 230/moderation-action rules and Congress residuals | 0.472 | 78.0% | 0.599 | 64.0% |
| v4 | Conservative final refinements on political, health, economy, morality, security/external | 0.577 | 80.0% | 0.623 | 66.0% |

The most important learning from the loop was that "policy instrument mentioned" is not enough for `POLICY PRESCRIPTION AND EVALUATION`. v1 improved Content Moderation but overcorrected toward PPE, especially in Congress. v2-v4 therefore made the addendum more conservative: choose PPE only when the policy action/evaluation is the main frame, while allowing economy, health, morality, political, security, and external-relations frames to dominate when they carry the tweet's argument.

## Final Held-Out Results

Held-out excludes the 100 addendum-development cases.

| Task | N | Kappa | 95% CI | Accuracy | Macro F1 | Weighted F1 | Legal parse |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frames II Content Moderation | 261 | 0.470 | [0.385, 0.553] | 72.4% | 0.227 | 0.713 | 100.0% |
| Frames II Congress | 1355 | 0.435 | [0.406, 0.465] | 49.8% | 0.405 | 0.498 | 100.0% |

Dominant held-out confusions:

| Task | Top confusions |
|---|---|
| Content Moderation | `FAIRNESS AND EQUALITY -> POLICY PRESCRIPTION` (8); `LAW AND ORDER -> CONSTITUTIONALITY` (6); `LAW AND ORDER -> POLICY PRESCRIPTION` (5); `FAIRNESS AND EQUALITY -> MORALITY` (5); `CONSTITUTIONALITY -> POLICY PRESCRIPTION` (4) |
| Congress | `SECURITY AND DEFENSE -> OTHER` (41); `POLICY PRESCRIPTION -> HEALTH AND SAFETY` (35); `POLICY PRESCRIPTION -> ECONOMY` (35); `POLICY PRESCRIPTION -> MORALITY` (25); `POLICY PRESCRIPTION -> FAIRNESS AND EQUALITY` (19) |

Content Moderation reached a much stronger level than the empty-addendum run, but macro F1 remains low because rare classes are fragile. Congress improved less and still shows broad, semantically plausible substitutions from PPE into issue-specific frames. That is exactly the label-geometry problem the task brief anticipated.

## Full-Dataset Results

These include the 100 development cases, so they are secondary to the held-out numbers.

| Task | Full N | Kappa | 95% CI | Accuracy | Macro F1 | Weighted F1 | Legal parse |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frames II Content Moderation | 311 | 0.471 | [0.393, 0.546] | 73.0% | 0.313 | 0.722 | 100.0% |
| Frames II Congress | 1405 | 0.444 | [0.416, 0.471] | 50.5% | 0.428 | 0.504 | 100.0% |

The full and held-out numbers are close. This suggests the addendum did not simply memorize the development set, though the development-set kappas were higher than held-out kappas.

## Interpretation

This run supports the task brief's "moderate-to-large gain" outcome, depending on task. Content Moderation moves from clear failure toward a defensible but still imperfect setup. Congress shows a smaller gain and remains below what I would treat as a strong coder substitute without a relevant human benchmark.

Substantively, GPT-5.5 does internalize several distinctions that OLMo struggled with, especially around Content Moderation and the boundary between Section 230/moderation actions and constitutional or public-opinion frames. But the final Congress confusion matrix still shows that the published frame taxonomy contains many overlapping valid readings: health vs policy action, economy vs policy action, morality vs policy action, and security vs generic/other.

The best paper use is not a blanket frontier-model success claim. The result is cleaner as a typology point:

- Open-weights OLMo was insufficient on both Frames II tasks.
- GPT-5.5 plus an explicit coder-training addendum substantially improves the harder Content Moderation case.
- The Congress task remains difficult even with GPT-5.5, indicating that some residual weakness is probably task/codebook/label-boundary driven rather than only model-capability driven.

## Artifacts

- Development split: `gilardi_results/gpt55_addendum_dev100_indices.json`
- Final addendum: `gilardi_results/gpt55_addendum_v4.txt`
- Final raw report: `gilardi_results/gpt55_addfinal_v4_raw.md`
- Held-out scores: `gilardi_results/gpt55_addfinal_v4_heldout_scores.json`
- Full scores: `gilardi_results/gpt55_addfinal_v4_full_scores.json`
- Full caches:
  - `gilardi_results/cache_codex_chatgpt_frames_contentmod_gpt55_addfinal_v4.jsonl`
  - `gilardi_results/cache_codex_chatgpt_frames_congress_gpt55_addfinal_v4.jsonl`
