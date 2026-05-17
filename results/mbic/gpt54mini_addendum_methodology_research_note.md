# GPT-5.4-mini Codebook-Addendum Iteration on MBIC

Date: 2026-05-15  
Backend/model: `codex_chatgpt` / `gpt-5.4-mini`  
Task: MBIC sentence-level media-bias detection  
Primary evaluation: 1,451 held-out majority-labeled sentences, excluding the 100 development cases

## Summary

I replicated MBIC as a binary sentence-level coding task: classify each news
sentence as `Biased` or `Non-biased` using the published MBIC framing and the
released majority labels. The raw annotator file reproduces the original low
human agreement: Fleiss κ = 0.205, effectively the paper's reported 0.21.

GPT-5.4-mini reached parity without needing escalation to GPT-5.5. With the
selected two-round threshold addendum, held-out performance was:

| Model | Held-out N | Kappa | 95% CI | Accuracy | Legal parse |
|---|---:|---:|---:|---:|---:|
| GPT-5.4-mini + v2 addendum | 1,451 | 0.591 | [0.545, 0.636] | 82.2% | 100.0% |

This is a strong codebook-ceiling case. The model is not perfect, but the
original human target is very noisy. Agreement with majority labels at κ≈0.59
is far above the crowd agreement benchmark.

## Human Comparator Computations

After the initial writeup, I computed more direct crowd baselines from
`annotations.xlsx`, because "Fleiss κ = 0.21" and "model-vs-majority
Cohen's κ = 0.591" are not the same statistic.

There are three useful comparisons:

| Comparator | Unit | N | Kappa | Accuracy | Interpretation |
|---|---|---:|---:|---:|---|
| Published/recomputed crowd agreement | Sentences | 1,700 | 0.205 | n/a | Overall inter-annotator agreement is low |
| Pooled Turker vs majority label | Individual annotations | 16,245 | 0.482 | 75.9% | Inflated because each annotator contributes to the majority |
| Pooled Turker vs leave-one-out majority | Individual annotations | 15,715 | 0.463 | 75.0% | Fairer outside-coder comparison |
| GPT-5.4-mini vs majority label | Held-out sentences | 1,451 | 0.591 | 82.2% | Above the pooled human comparator |

On the held-out sentence set specifically, pooled individual annotators reached
κ=0.483 against the majority label and κ=0.465 against a leave-one-out
majority. GPT-5.4-mini's held-out κ=0.591 is therefore not merely above the
published Fleiss benchmark; it is also clearly above the pooled individual
Turker baseline under the same majority-label target.

Per-annotator scores are noisy because most workers labeled only about 20
sentences, but they give a useful sanity check. Among annotators with enough
variation to compute κ, the median annotator-vs-majority κ was 0.494; the
median leave-one-out κ was 0.477. The 75th percentiles were about 0.693 and
0.689, respectively. So the precise claim is:

- Against the original Fleiss κ benchmark, GPT-5.4-mini blows through the
  human agreement ceiling.
- Against individual Turkers scored against majority labels, GPT-5.4-mini is
  above the median and above the pooled human baseline.
- It does not exceed the best or upper-quartile individual annotators, though
  those per-annotator estimates are based on small item counts.

The best paper wording is therefore stronger than "parity" but more careful
than "obliterates every Mechanical Turker": GPT-5.4-mini substantially exceeds
the original crowd-agreement benchmark and the pooled individual crowd-coder
baseline on MBIC.

## Protocol

The model path follows the Gilardi Codex/ChatGPT setup: `https://chatgpt.com/backend-api/codex/responses`,
streaming Responses payloads, Codex ChatGPT auth, and concurrency 1.

Data handling:

- Source archive: `mbic/10547907.zip`
- Included labels: `Biased`, `Non-biased`
- Excluded from model scoring: 149 `No agreement` sentences
- Evaluated corpus: 1,551 majority-labeled sentences
- Development split: balanced 100 items, seed 260515, saved as `mbic/mbic_dev100_indices.json`
- Held-out split: remaining 1,451 majority-labeled sentences

I used only GPT-5.4-mini because it exceeded the human benchmark on both the
empty-addendum development pass and final held-out evaluation. The requested
GPT-5.5 fallback was therefore unnecessary.

## Development Trace

| Iteration | Addendum focus | Dev kappa | Dev accuracy | Predicted Biased / Non-biased |
|---|---|---:|---:|---:|
| v0 | Empty addendum | 0.440 | 72.0% | 72 / 28 |
| v1 | Conservative threshold; controversy alone is not bias | 0.500 | 75.0% | 65 / 35 |
| v2 | Stronger attribution and mild-intensifier rules | 0.580 | 79.0% | 55 / 45 |

The main v0 failure was lopsided: 25 of 28 errors were gold `Non-biased`
sentences predicted as `Biased`. The model treated charged subject matter,
ordinary allegations, and mild journalistic terms as sufficient evidence of
bias. v1 and v2 made the threshold more conservative without redefining the
task. I stopped at v2 because remaining development errors were balanced and
diffuse.

## Held-Out Result

| Metric | Value |
|---|---:|
| N | 1,451 |
| Kappa | 0.591 |
| 95% CI | [0.545, 0.636] |
| Accuracy | 82.2% |
| Macro F1 | 0.795 |
| Weighted F1 | 0.820 |
| Legal label rate | 100.0% |

Held-out gold distribution: `Biased=968`, `Non-biased=483`.  
Held-out prediction distribution: `Biased=1003`, `Non-biased=448`.

Dominant confusions:

- `Non-biased -> Biased`: 147
- `Biased -> Non-biased`: 112

The residual errors support the ceiling argument rather than undermining it.
Some gold `Non-biased` sentences contain highly charged quoted or attributed
language, while some gold `Biased` sentences use subtle slant that looks like
ordinary journalistic narration. That is the same ambiguity reflected in the
low crowd Fleiss κ.

## Paper Use

This replication adds a second clean parity case beyond Manifestos and
nostalgia, but in a different direction: human agreement is low, and the model
comfortably exceeds it. The best phrasing is not "LLMs solve media bias"; it is
"on a low-agreement codebook, GPT-5.4-mini agrees with the majority label much
more than crowd annotators agree with each other."

This is defensible as political text because MBIC samples US news about
elections, immigration, abortion, Trump, gun control, climate, vaccines, white
nationalism, and other politicized issues, though the task is media-bias
detection rather than a core political-science codebook.

## Artifacts

- Script: `mbic/reproduce_mbic.py`
- Development split: `mbic/mbic_dev100_indices.json`
- Selected addendum: `mbic/gpt54mini_addendum_v2.txt`
- Held-out scores: `mbic/gpt54mini_addfinal_v2_heldout_scores.json`
- Held-out raw note: `mbic/gpt54mini_addfinal_v2_heldout_raw_note.md`
- Held-out cache: `mbic/cache_codex_chatgpt_mbic_gpt54mini_gpt54mini_addfinal_v2.jsonl`
- Human comparator scores: `mbic/human_comparator_scores.json`
- Development scores:
  - `mbic/gpt54mini_dev_v0_scores.json`
  - `mbic/gpt54mini_dev_v1_scores.json`
  - `mbic/gpt54mini_dev_v2_scores.json`
