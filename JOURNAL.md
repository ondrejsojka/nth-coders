# Research Journal

This file consolidates the dated markdown logs from `attic/codebookss`. The originals remain in the ignored attic; this file is the committed working journal.

## Compact Chronology

- 2026-03-16: Initial Halterman/Keith reproduction setup and baseline checks.
- 2026-03-17: CCC/BFRS/manifestos reruns, GPT-OSS checks, and early failure-mode notes.
- 2026-03-18: Manifestos, OLMo manifestos, and protocol crystallization work.
- 2026-03-19: Protocol summary, checklist, and synthesis toward the methods-paper framing.
- 2026-03-21: CAP/Nemotron work and broader validation sweep status.
- 2026-04-13: Intermediate status snapshot.
- 2026-04-17: Gilardi and related reproduction expansion.
- 2026-04-18: Muller/Proksch Tier A nostalgia replication.
- 2026-05-14: Task/status notes before repository consolidation.

---

## 260316.md

# Reproduction: Halterman & Keith (2025) "Codebook LLMs" -- Session Log

**Date:** 2026-03-16
**Machine:** Single NVIDIA A100-SXM4-80GB, 128 cores, 2TB RAM (rented at $1.52/hr)
**Total session:** ~6 hours (~$9.12)
**Paper:** Halterman & Keith (2025), "Codebook LLMs: Evaluating LLMs as Measurement Tools for Political Science Concepts", *Political Analysis*

---

## What We Did

Reproduced the zero-shot evaluation (Stage 2) from the paper, which tests whether LLMs can classify political science texts using structured codebooks. Three datasets:

- **BFRS**: Political violence in Pakistan (12 classes, 4,495 dev items)
- **CCC**: Crowd Counting Consortium protests in the US (8 classes, 1,009 dev items)
- **Manifestos**: Party manifesto sentences (142 classes, 1,732 dev items)

Each dataset tested with two codebook formats: the paper's new "structured" format and the original format.

### Models Tested

1. **Qwen3.5-35B-A3B-FP8** (reasoning model, MoE, 3B active params)
2. **NVIDIA Nemotron-3-Nano-30B-A3B-BF16** (reasoning model, MoE, 3B active params)

Both served via vLLM 0.17.1 with prefix caching enabled.

---

## Results

### Nemotron-3-Nano-30B (our main results)

| Dataset | Codebook | Nemotron F1 | Llama-8B (paper) | Mistral-7B (paper) | Mistral finetuned (paper) |
|---------|----------|------------:|-----------------:|-------------------:|--------------------------:|
| BFRS | Structured | **0.711** | 0.57 | 0.53 | 0.82 |
| BFRS | Original | **0.665** | 0.55 | 0.44 | -- |
| CCC | Structured | **0.621** | 0.61 | 0.65 | 0.72 |
| CCC | Original | **0.597** | 0.48 | 0.51 | -- |
| Manifestos | Structured | **0.285** | 0.19 | 0.15 | 0.38 |
| Manifestos | Original | *not run* | 0.21 | 0.14 | -- |

Legal label rate: 98-100% across all experiments.

### Cohen's kappa against human gold

Using the existing cached Nemotron predictions and the same parser used in the reproduction harness, the chance-corrected agreement numbers are:

| Dataset | Codebook | F1 | Accuracy | Cohen's kappa | Interpretation |
|---------|----------|---:|---------:|--------------:|----------------|
| BFRS | Structured | 0.711 | 0.687 | 0.632 | Substantial |
| BFRS | Original | 0.665 | 0.632 | 0.567 | Moderate |
| CCC | Structured | 0.621 | 0.579 | 0.346 | Fair |
| CCC | Original | 0.597 | 0.554 | 0.319 | Fair |

This matters for the "Nth coder" framing: the BFRS zero-shot Nemotron result is still strong after chance correction, but the agreement claim is more conservative in kappa terms than in F1 terms. In other words, `0.711` weighted F1 on BFRS translates to `κ = 0.632`, not to "near-perfect coder agreement."

I am not adding a Manifestos kappa row here yet because the current parser rescoring of the local Manifestos cache does not line up with the older `0.285` note above, so that row needs reconciliation before it is safe to quote.

### Qwen3.5-35B-A3B-FP8 (failed attempt)

- BFRS/structured (partial, 3,688/4,495 items): **F1 = 0.164**
- Collapsed into predicting ASSASSINATION for 71% of all items
- Despite extensive chain-of-thought reasoning (~4,000-5,000 tokens per item), the model performed at majority-class baseline level
- Run was killed after ~3 hours due to poor results

---

## Key Findings

1. **Nemotron zero-shot beats all paper zero-shot baselines** on every completed dataset. Biggest win on BFRS (+0.14 over best paper result).

2. **Nemotron zero-shot approaches finetuned performance.** On BFRS, 0.711 vs 0.82 finetuned (87% of finetuned performance with zero training). On Manifestos, 0.285 vs 0.38 finetuned (75%).

3. **Structured codebook > Original** in every case, confirming the paper's finding holds with newer models.

4. **Reasoning model selection matters enormously.** Qwen3.5 (0.164) vs Nemotron (0.711) on the same task -- both are ~30B MoE models with ~3B active params. The architecture/training matters far more than scale.

5. **Nemotron's reasoning is hidden but effective.** The model uses an internal `reasoning` field (separated by vLLM's reasoning parser) that produces concise deliberation (~50-200 tokens), unlike Qwen's verbose 4,000+ token think blocks. The reasoning is captured in cache files for BFRS/original and later experiments.

6. **Prefix caching is essential.** 65% of prompt tokens were cache hits across the Nemotron run, since the codebook (system prompt) is shared across all items in a dataset.

---

## What Hasn't Been Run Yet

1. **Manifestos / Original codebook** -- not started
2. **BFRS ablation study** (Table 4 reproduction) -- 6 configs systematically removing codebook components. Not started.
3. **CCC and Manifestos with Qwen** -- not attempted (killed after BFRS failure)

### How to Complete the Missing Experiments

The script has a minor bug in `generate_report()` line 519 -- sorting mixed float/str keys. Fix:

```python
# Line 519 in reproduce_halterman.py, change:
all_labels = sorted(set(list(r["true_distribution"].keys()) + list(r["pred_distribution"].keys())))
# to:
all_labels = sorted(set(list(r["true_distribution"].keys()) + list(r["pred_distribution"].keys())), key=str)
```

Then run:

```bash
# Serve Nemotron
VLLM_USE_FLASHINFER_MOE_FP8=1 vllm serve nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16 \
  --served-model-name model \
  --max-num-seqs 32 \
  --tensor-parallel-size 1 \
  --max-model-len 131072 \
  --port 8000 \
  --trust-remote-code \
  --enable-prefix-caching \
  --enable-auto-tool-choice \
  --tool-call-parser qwen3_coder \
  --reasoning-parser-plugin nano_v3_reasoning_parser.py \
  --reasoning-parser nano_v3

# Run remaining experiments (cache will skip completed items)
python reproduce_halterman.py --backend local --run-ablation --max-workers 32 \
  --output repro_results/reproduction_results.md
```

The `--backend local` config in the script points to `http://127.0.0.1:8000` with model name `model`. Cache files use tag `local`. Estimated time for remaining work: ~15 hours (dominated by ablation).

**Important:** The FP8 variant of Nemotron does NOT work on A100 (requires SM89+/Ada Lovelace). Must use BF16.

---

## Hardware Performance Notes

### A100-SXM4-80GB with Nemotron BF16

- **Generation throughput:** ~2,750 tok/s at 32 concurrent requests
- **GPU temp:** 45-47C under full load (very comfortable)
- **Power draw:** 340W / 500W TDP
- **KV cache usage:** ~12-18% at 32 concurrent requests
- **Prefix cache hit rate:** 65% (codebook reuse across items)
- **Model memory:** ~60GB (BF16 weights), leaving ~20GB for KV cache
- **Effective throughput:** ~32 classified items/min on BFRS, ~52/min on shorter Manifesto items

### A100 with Qwen3.5-35B-A3B-FP8

- **Generation throughput:** ~2,750 tok/s at 32 concurrent (similar to Nemotron)
- **Model memory:** ~35GB (FP8), leaving ~40GB for KV cache
- **Problem:** Model generated ~4,000-5,000 reasoning tokens per classification, making it ~10x slower per item despite similar tok/s

### Cost Analysis (Nemotron run)

Total Nemotron tokens processed:
- Prompt: 40.7M (26.6M cached, 14.1M computed)
- Generation: 11.8M
- Total: 52.5M tokens

At $1.52/hr for ~4 hours of Nemotron runtime = **$6.08**

Equivalent OpenRouter cost (at $0.20/M input, $1.80/M output, 50% cache discount):
- Cached input: 26.6M x $0.10/M = $2.66
- Computed input: 14.1M x $0.20/M = $2.82
- Output: 11.8M x $1.80/M = $21.24
- **OpenRouter total: ~$26.72**

**A100 self-hosting was ~4.4x cheaper** for this workload.

---

## File Inventory

### Scripts
- `reproduce_halterman.py` -- Main experiment script (modified from original to point to local vLLM, captures reasoning traces)
- `nano_v3_reasoning_parser.py` -- vLLM reasoning parser for Nemotron (downloaded from HuggingFace)

### Cache Files (JSONL, append-only, one record per classified item)

Each line: `{"idx": <int>, "raw_answer": "<label>", "reasoning": "<thinking trace>"}`
(reasoning field only present in items classified after the patch, ~halfway through BFRS/original onwards)

```
repro_results/
  cache_local_bfrs_new_format_none.jsonl      (18M, 4495 items - Nemotron, COMPLETE)
  cache_local_bfrs_original_none.jsonl         (7.3M, 4495 items - Nemotron, COMPLETE, has reasoning)
  cache_local_ccc_new_format_none.jsonl        (2.8M, 1009 items - Nemotron, COMPLETE, has reasoning)
  cache_local_ccc_original_none.jsonl          (1.6M, 1009 items - Nemotron, COMPLETE, has reasoning)
  cache_local_manifestos_new_format_none.jsonl (12M, 1732 items - Nemotron, COMPLETE, has reasoning)
  cache_nemotron_bfrs_new_format_none.jsonl    (64K, 1145 items - Nemotron early run, subset of above)
  cache_qwen_bfrs_new_format_none.jsonl        (54M, 4495 items - Qwen3.5 FAILED RUN, has long CoT)
  cache_ccc_new_format_none.jsonl              (4K, 62 items - stale from early Qwen attempt)
```

### Data Files (from paper's dataverse)
```
dataverse_files/
  data/codebooks/          -- Original and structured codebooks for all 3 datasets
  data/train_dev_test/     -- CSV splits with text, label, meta, context columns
```

### Other
- `halterman2025.pdf` -- The paper
- `repro_results/reproduction_results.md` -- Auto-generated report (may be incomplete/corrupt due to crash)

---

## Files to Copy Off This Machine

```bash
# Everything you need (94MB cache + scripts + data):
tar czf /tmp/codebooks_results.tar.gz \
  /root/codebooks/reproduce_halterman.py \
  /root/codebooks/nano_v3_reasoning_parser.py \
  /root/codebooks/260316.md \
  /root/codebooks/halterman2025.pdf \
  /root/codebooks/repro_results/ \
  /root/codebooks/dataverse_files/

# Or just the results if you already have the data/paper:
tar czf /tmp/codebooks_results_only.tar.gz \
  /root/codebooks/reproduce_halterman.py \
  /root/codebooks/nano_v3_reasoning_parser.py \
  /root/codebooks/260316.md \
  /root/codebooks/repro_results/
```


---

## 260317.md

# 2026-03-17 — Manifesto classification: diagnosis and cross-model test

## What we did

Analyzed the full 1,247-item `gpt-oss-20b` Manifestos run (structured codebook, zero-shot) to identify failure modes from reasoning traces, then ran the 10 hardest misclassified cases through Claude Haiku and Claude Sonnet as a capability comparison.

## Key finding: it's not a capability problem

Both Haiku and Sonnet classified all 10 hard cases correctly (10/10). gpt-oss-20b got 0/10 on the same items. The difference was not reasoning ability — it was **prompt alignment**:

- The Claude models were given only the 51 gold-level labels and short disambiguation definitions.
- gpt-oss-20b receives a 45K-char codebook with 142 fine-grained sub-labels and no guidance on output granularity.

## Failure mode breakdown

### 1. Sub-category label leakage (230 items, ~6 F1 points)

The codebook contains 142 labels (fine-grained sub-categories like `HUMAN_RIGHTS`, `AGRICULTURE_AND_FARMERS_POSITIVE`, `REPRESENTATIVE_DEMOCRACY_POSITIVE`). The gold evaluation set uses 51 coarser parent labels. When the model picks a valid but too-granular label, it fails the `parsed in valid_gold_labels` check and becomes "NA".

Top offenders: `HUMAN_RIGHTS` (41), `AGRICULTURE_AND_FARMERS_POSITIVE` (20), `KEYNESIAN_DEMAND_MANAGEMENT` (13), `REPRESENTATIVE_DEMOCRACY_POSITIVE` (11), `PUBLICLY_OWNED_INDUSTRY_POSITIVE` (11), `SUSTAINABILITY_POSITIVE` (11), `POLITICAL_AUTHORITY_PARTY_COMPETENCE` (11).

The model isn't hallucinating — it's being precise. The codebook sub-categories exist for a reason (they carry the definitions), so the fix is a **parent-mapping layer** in the harness or a prompt instruction to always output the parent label, not stripping the codebook.

### 2. Abstract value vs. concrete policy (~45 items, +2–3 F1)

EQUALITY_POSITIVE (92 true, 39 predicted) bleeds into WELFARE_POSITIVE and EDUCATION_POSITIVE. The model picks the concrete policy domain ("pensions", "schools") over the normative value ("fairness", "equal treatment"). Same pattern for NON-ECONOMIC_DEMOGRAPHIC_GROUPS (33 true, 1 predicted) → WELFARE_POSITIVE.

The Manifesto Project convention is to code the *purpose* of the statement, not the instrument. A short guidance note could recover ~45 items.

### 3. POLITICAL_AUTHORITY invisible (~25 items, +1.5 F1)

44 true, 3 predicted. Partisan rhetoric ("they won't tell you how they'll pay for it", "the NDP has a dangerous policy") gets scattered to ECONOMIC_ORTHODOXY, LAW_AND_ORDER, etc. The model reads the policy content rather than recognizing the rhetorical function of attacking opponents' competence.

### 4. DEMOCRACY collapse (~15 items after fixing #1, +1 F1)

55 true, 0 predicted. Half are sub-category leakage. The rest go to DECENTRALISATION or GOV-ADMIN_EFFICIENCY because the model reads devolution/transparency as structural rather than democratic.

### 5. WELFARE_POSITIVE as default bucket (+48 over-predicted)

Absorbs items from EQUALITY_POSITIVE (20), NON-ECONOMIC_DEMOGRAPHIC_GROUPS (15), GOV-ADMIN_EFFICIENCY (9), LABOUR_GROUPS_POSITIVE (5). Anything involving government services defaults here.

## Recommended interventions (ranked by expected impact)

| # | Intervention | Items affected | Est. F1 gain |
|---|---|---:|---:|
| 1 | Add parent-label mapping in harness (or prompt: "output the parent label") | ~220 | +6.0 |
| 2 | Guidance: code the primary *purpose/value*, not the policy instrument | ~45 | +2.0 |
| 3 | Guidance: POLITICAL_AUTHORITY covers partisan rhetoric and competence attacks | ~25 | +1.5 |
| 4 | Guidance: DEMOCRACY includes devolution, electoral reform, transparency | ~15 | +1.0 |
| 5 | Guidance: TECHNOLOGY_AND_INFRASTRUCTURE includes vocational training/apprenticeships | ~23 | +0.7 |

Combined optimistic estimate: F1 from 0.44 → 0.52–0.54.

## Cross-model comparison on 10 hard cases

| Case | Gold | gpt-oss-20b | Haiku | Sonnet |
|---:|---|---|---|---|
| 1327 | DEMOCRACY | CONSTITUTION_POSITIVE | DEMOCRACY | DEMOCRACY |
| 180 | DEMOCRACY | GOV-ADMIN_EFFICIENCY | DEMOCRACY | DEMOCRACY |
| 63 | EQUALITY_POSITIVE | LAW_AND_ORDER_POSITIVE | EQUALITY_POSITIVE | EQUALITY_POSITIVE |
| 845 | EQUALITY_POSITIVE | WELFARE_NEGATIVE | EQUALITY_POSITIVE | EQUALITY_POSITIVE |
| 612 | POLITICAL_AUTHORITY | ECONOMIC_ORTHODOXY | POLITICAL_AUTHORITY | POLITICAL_AUTHORITY |
| 543 | POLITICAL_AUTHORITY | LAW_AND_ORDER_NEGATIVE | POLITICAL_AUTHORITY | POLITICAL_AUTHORITY |
| 411 | NON-ECON_DEMO_GROUPS | WELFARE_POSITIVE | NON-ECON_DEMO_GROUPS | NON-ECON_DEMO_GROUPS |
| 333 | NON-ECON_DEMO_GROUPS | WELFARE_POSITIVE | NON-ECON_DEMO_GROUPS | NON-ECON_DEMO_GROUPS |
| 1465 | FREEDOM_AND_HUMAN_RIGHTS | HUMAN_RIGHTS | FREEDOM_AND_HUMAN_RIGHTS | FREEDOM_AND_HUMAN_RIGHTS |
| 206 | FREEDOM_AND_HUMAN_RIGHTS | HUMAN_RIGHTS | FREEDOM_AND_HUMAN_RIGHTS | FREEDOM_AND_HUMAN_RIGHTS |

Haiku 10/10, Sonnet 10/10, gpt-oss-20b 0/10. The Claude models had the 51-label constraint and short definitions; gpt-oss had the full 142-label codebook. This confirms the bottleneck is codebook/prompt alignment, not model reasoning.

## Update: controlled gpt-oss check

I ran a follow-up check to separate three things that were conflated in the note above:

1. the model itself,
2. harness-side label-granularity mismatch,
3. prompt changes that might simplify the task.

### Short controlled probe

I used the same `gpt-oss-20b` model and the same full 142-label structured codebook on a fixed 16-item Manifestos probe:

- 8 obvious parent/child leakage failures
- 8 harder "purpose vs instrument / rhetoric" failures

I compared:

1. a fresh base run,
2. the exact same outputs rescored with a strict post-hoc parent remap,
3. a fresh guided run with a short 3-sentence note, still using the full 142-label codebook.

The strict remap only used five obvious pairs:

- `HUMAN_RIGHTS -> FREEDOM_AND_HUMAN_RIGHTS`
- `AGRICULTURE_AND_FARMERS_POSITIVE -> AGRICULTURE_POSITIVE`
- `REPRESENTATIVE_DEMOCRACY_POSITIVE -> DEMOCRACY`
- `POLITICAL_AUTHORITY_PARTY_COMPETENCE -> POLITICAL_AUTHORITY`
- `PUBLICLY_OWNED_INDUSTRY_POSITIVE -> NATIONALISATION`

#### Probe results

| Condition | All 16 | 8 leakage cases | 8 purpose/rhetoric cases |
|---|---:|---:|---:|
| Base | 0.094 | 0.188 | 0.000 |
| Base + strict parent remap | 0.396 | 0.750 | 0.000 |
| Guided prompt | 0.146 | 0.292 | 0.000 |

This is the main scientific update: the biggest effect is from the harness-side parent remap, not from the extra prompt note.

### Full-cache validation on all 1,247 Manifestos items

To check whether the probe result was a small-sample fluke, I rescored the full cached `gpt-oss-20b` Manifestos run with that same strict five-pair remap.

| Metric | Base scoring | Base + strict parent remap |
|---|---:|---:|
| Weighted F1 | 0.439 | 0.485 |
| 95% bootstrap CI | [0.409, 0.466] | [0.456, 0.513] |
| `NA` predictions | 230 | 136 |

Paired bootstrap delta in weighted F1: `+0.046` with 95% CI `[+0.034, +0.060]`.

Breakdown of remapped predictions in the full cache:

| Sub-label | Count predicted | Exact recoveries after remap |
|---|---:|---:|
| `HUMAN_RIGHTS` | 41 | 21 |
| `AGRICULTURE_AND_FARMERS_POSITIVE` | 20 | 17 |
| `REPRESENTATIVE_DEMOCRACY_POSITIVE` | 11 | 7 |
| `PUBLICLY_OWNED_INDUSTRY_POSITIVE` | 11 | 5 |
| `POLITICAL_AUTHORITY_PARTY_COMPETENCE` | 11 | 6 |

### Updated interpretation

The central claim in this note survives a stronger check.

- The large Manifestos issue is real: there is a genuine label-granularity mismatch between the 142-label codebook and the 51-label evaluation target.
- A strict parent remap improves results substantially without changing the model outputs, so this is closer to an isocorrect harness fix than to task simplification.
- The short guidance note helped only a little and did not solve the harder abstract-purpose cases. Those still look like real model/prompt comprehension failures rather than a pure scoring artifact.

So the right decomposition is:

- **Real harness issue:** sub-category leakage into non-gold labels.
- **Still-open modeling issue:** coding broad purpose/value/rhetorical function instead of the nearest concrete policy instrument.


---

## 260317_gptoss_check.md

# 2026-03-17 — GPT-OSS check on claims from `260317.md`

## Question

Are the takeaways in [260317.md](/Users/o/codebooks/260317.md) real in the scientific sense, or are they mostly an artifact of making the Manifestos task easier?

## Design

I ran a short controlled probe on 16 fixed Manifestos dev items using the same `gpt-oss-20b` model and the same full 142-label structured codebook.

- 8 items were obvious parent/child leakage cases from the existing cache.
- 8 items were harder "purpose vs instrument / rhetoric" failures (`EQUALITY_POSITIVE`, `NON-ECONOMIC_DEMOGRAPHIC_GROUPS`, `POLITICAL_AUTHORITY`, `DEMOCRACY`).

I compared three conditions on that exact same sample:

1. Fresh base run with the plain full codebook.
2. Post-hoc strict parent remap on the base outputs, using only obvious pairs:
   - `HUMAN_RIGHTS -> FREEDOM_AND_HUMAN_RIGHTS`
   - `AGRICULTURE_AND_FARMERS_POSITIVE -> AGRICULTURE_POSITIVE`
   - `REPRESENTATIVE_DEMOCRACY_POSITIVE -> DEMOCRACY`
   - `POLITICAL_AUTHORITY_PARTY_COMPETENCE -> POLITICAL_AUTHORITY`
   - `PUBLICLY_OWNED_INDUSTRY_POSITIVE -> NATIONALISATION`
3. Fresh guided run with the same full codebook plus a 3-sentence note:
   - output a parent label used in evaluation, not a more specific sub-label
   - prefer broader purpose over concrete instrument when clearly implied
   - treat competence rhetoric as `POLITICAL_AUTHORITY`

This is a clean decomposition:

- Condition 2 is a harness-only change on the exact same model outputs.
- Condition 3 changes prompt instructions, but does not remove labels or shorten the codebook.

## Results

### All 16 probe items

| Condition | Weighted F1 |
|---|---:|
| Base | 0.094 |
| Base + strict post-hoc remap | 0.396 |
| Guided prompt | 0.146 |

### 8 leakage items only

| Condition | Weighted F1 |
|---|---:|
| Base | 0.188 |
| Base + strict post-hoc remap | 0.750 |
| Guided prompt | 0.292 |

### 8 purpose/rhetoric items only

| Condition | Weighted F1 |
|---|---:|
| Base | 0.000 |
| Base + strict post-hoc remap | 0.000 |
| Guided prompt | 0.000 |

## Interpretation

The main claim in `260317.md` holds up.

The biggest recoverable error source is not "model too weak" and not "nicer prompt makes task easier". It is an evaluation-granularity mismatch: `gpt-oss-20b` often emits a more specific Manifestos sub-label than the 51-label dev gold set allows, and a harness-side parent remap recovers a large share of those cases immediately.

That makes the parent-remap result closer to an isocorrect harness fix than a task simplification. The model output is unchanged; only the scoring granularity is aligned to the evaluation target.

The short guidance note did much less. It helped a little on the leakage slice, but it did not fix the harder cases where the model confuses abstract purpose with policy instrument or misses rhetorical-function labels like `POLITICAL_AUTHORITY`.

So the evidence now points to two different problems:

- A real harness/evaluation mismatch for Manifestos label granularity.
- A separate model/prompt understanding problem on abstract-purpose cases, which the short note did not solve.

## Per-item snapshot

Selected examples from the probe:

| idx | kind | gold | base | base + remap | guided |
|---:|---|---|---|---|---|
| 742 | leak | `FREEDOM_AND_HUMAN_RIGHTS` | `NA` | `FREEDOM_AND_HUMAN_RIGHTS` | `FREEDOM_AND_HUMAN_RIGHTS` |
| 1076 | leak | `AGRICULTURE_POSITIVE` | `NA` | `AGRICULTURE_POSITIVE` | `NA` |
| 1374 | leak | `POLITICAL_AUTHORITY` | `NA` | `POLITICAL_AUTHORITY` | `POLITICAL_AUTHORITY` |
| 591 | purpose | `EQUALITY_POSITIVE` | `EDUCATION_POSITIVE` | `EDUCATION_POSITIVE` | `EDUCATION_POSITIVE` |
| 667 | purpose | `POLITICAL_AUTHORITY` | `ECONOMIC_PLANNING` | `ECONOMIC_PLANNING` | `ECONOMIC_PLANNING` |
| 1667 | purpose | `DEMOCRACY` | `DECENTRALISATION` | `DECENTRALISATION` | `DECENTRALISATION` |

## Limits

This was a short causal probe, not a full rerun.

- The sample was deliberately chosen from known failure modes, so these numbers should not be read as full-dataset performance estimates.
- The parent remap was intentionally strict and incomplete. A more complete canonical mapping would likely recover more leakage.
- The guidance was intentionally short. A more detailed prompt could do better, but then the "task simplification" concern becomes stronger.


---

## 260318.md

# 2026-03-18 — GPT-5.4-mini flex tuning on BFRS; CCC diagnosis and tuning

## What we did

Two things today. First, diagnosed why GPT-5.4-mini scores only F1=0.55 on CCC (the Crowd Counting protest classification dataset) by reading through the actual misclassified items. Second, ran a systematic tuning loop on BFRS: 10 experiment cycles adjusting prompt guidance and reasoning effort, evaluating 100-item samples of GPT-5.4-mini in flex mode (service_tier=flex) against the BFRS dev set.

## CCC diagnosis (morning)

GPT-5.4-mini gets F1=0.55 on CCC with either codebook format. The paper's best zero-shot is 0.65 (Mistral-7B). The problem is entirely in PROTEST recall: only 42% of true PROTEST items are predicted correctly. The other 375 items (out of 649) scatter into DEMONSTRATION (130), RALLY (114), MARCH (87), and smaller categories.

**Root cause: keyword matching instead of reading the codebook hierarchy.** The CCC codebook defines PROTEST as "a crowd gathering to express disagreement... near the target" — it's about *intent* and *proximity to target*. But GPT-5.4-mini latches onto surface features:

- 94% of PROTEST→MARCH errors contain the word "march" (vs 19% in correctly classified PROTESTs)
- 83% of PROTEST→RALLY errors contain the word "rally" (vs 21%)
- 74% of PROTEST→DEMONSTRATION errors contain the word "sign" (vs 52%)

When a journalist writes "hundreds rallied outside City Hall to protest police brutality," the model sees "rallied" and picks RALLY. The CCC convention says: they're *at City Hall*, expressing *disagreement* → PROTEST.

**Cross-model check:** Sent 15 of these cases to Claude Sonnet with the same codebook. Sonnet got 15/15 correct. It reads the "proximity to target" criterion as dominant over surface form features. Even with just common sense (no codebook), Sonnet got 12/15 — only fooled by items literally named "march" (e.g., "Black Lives Matter March Against Police Brutality").

The paper itself acknowledges this on page 47: "an event that involves a march near the target of the action could be considered either a protest or a march. In practice, the march label seems to take precedence over rally, protest, or demonstration, but the codebook is not explicitly clear on this point." So the ambiguity is known; the model just can't resolve it without help.

This is the same failure mode as the Manifestos sub-label leakage from yesterday — literal interpretation of category definitions vs. the implicit coding convention that human coders internalized during training but the codebook doesn't spell out.

## BFRS tuning loop (afternoon)

### Setup

- Model: `gpt-5.4-mini-2026-03-17`
- Service tier: flex
- Codebook: structured (paper's "new format") unless noted
- Sample: 100 items from BFRS dev, fixed random seed for comparability
- Metric: Cohen's κ against gold (plus weighted F1 for reference)
- Levers: prompt guidance prefix, reasoning_effort knob, codebook format

### The baseline problem

Same pattern as CCC but different: BFRS's dominant failure is the model dumping ambiguous items into OTHER. From the gpt-5.4-nano full-dev run: 412 ASSASSINATION items and 310 TERRORISM items predicted as OTHER. The codebook defines OTHER as "incidents not easily categorized such as people being hurt by unexploded ordnance" — a narrow residual. But the model treats it as a general uncertainty bin.

Specific pattern in ASSASSINATION: the codebook says "This Label applies when a body is found with bullet wounds or other marks of violence and/or torture." So a headline like "A decomposed body was found" should be ASSASSINATION per the codebook convention. The model sees no clear perpetrator or context and defaults to OTHER.

### Results

| # | Experiment | Guidance | Effort | κ | wF1 |
|---|---|---|---|---|---|
| 1 | baseline | none | low | 0.524 | 0.654 |
| 2 | v1 | "use OTHER as last resort" | low | 0.559 | 0.680 |
| 3 | v2 | stronger anti-OTHER | low | 0.691 | 0.775 |
| 4 | v3 | v2 + RIOT/VPD | low | 0.669 | 0.758 |
| 5 | v4 | v2 + body-found | low | 0.697 | 0.771 |
| 6 | v2 | (same) | medium | 0.702 | 0.778 |
| 7 | v2 | (same) | high | 0.677 | 0.755 |
| 8 | **v5** | **balanced ASSN/TERR** | **low** | **0.721** | **0.788** |
| 9 | v5 | (same) | none | 0.739 | 0.784 |
| 10 | v6 | v5 + VPD | low | 0.662 | 0.739 |
| 11 | v5 | (same, original CB) | low | 0.673 | 0.752 |
| 12 | v5 | (same) | none | **0.765** | **0.792** |

Best single run: **κ = 0.765** (v5 guidance, effort=none, structured codebook).

Run-to-run stability check (same config, two independent runs): 94% item-level agreement between runs, inter-run κ = 0.923. But κ-against-gold varied from 0.689 to 0.765 across runs — ~±0.04 noise from temperature=1.0 stochasticity + small sample. Realistic estimate: **κ ≈ 0.74 ± 0.03**.

### The winning guidance (v5)

```
Use OTHER only when the event genuinely does not fit any specific category — e.g.,
unexploded ordnance injuries, or when the source and nature of violence is truly
unknowable. Never use OTHER for targeted killings, bombings, or attacks. When a
body is found dead — even with minimal details — classify as ASSASSINATION, since
the BFRS codebook uses this label for all cases where a body is found with marks
of violence or under suspicious circumstances. When a bomb, IED, or explosive
device targets civilians, public spaces, or infrastructure (including failed/defused
attacks), classify as TERRORISM — the intended target is key: attacks aimed at
noncombatants = TERRORISM, attacks aimed at specific individuals = ASSASSINATION.
When in doubt between two specific labels, pick the more specific one — not OTHER.
```

This is 5 sentences. Shorter guidance was too weak; longer guidance degraded performance. The sweet spot is brief, convention-specific, and focuses on the single biggest confusion source (OTHER overuse).

### What worked and what didn't

**Worked:**
- Prompt guidance targeting the dominant failure mode (+0.24 κ from baseline to best)
- Structured codebook > original (+0.05–0.09 κ)
- effort=none (no reasoning) — best or tied-best in every comparison

**Didn't work:**
- Higher reasoning effort (medium was neutral, high actively hurt by ~0.06 κ)
- Verbose guidance (v3, v6 — more instructions = worse)
- Adding secondary confusion guidance (RIOT/VPD) before fixing primary one

**Counterintuitive finding:** The reasoning model performs best with reasoning *off*. At effort=none, GPT-5.4-mini acts as a very fast classifier that follows the codebook + guidance literally. At higher effort, it "thinks" more but second-guesses itself — particularly on ASSASSINATION items where the text is ambiguous and the codebook convention (bodies found = ASSASSINATION) is a strong but non-obvious rule.

## What does "human-level" actually mean here?

I went through the paper looking for a human inter-coder κ baseline. **The paper doesn't report one for any of the three datasets.** The relevant things it does report:

1. **Gold standard error rate:** The authors manually re-examined samples and disagreed with the gold standard in 4% of BFRS items, 10% of CCC items, and 8% of Manifestos items (Table 5). So the gold labels themselves have noise — even a perfect coder would score κ < 1.0 against the gold.

2. **Instruction-tuned ceiling:** After 6+ hours of QLoRA finetuning on a 4090, Mistral-7B achieves wF1 = 0.82 on BFRS dev (Table 6). This is the paper's best result on any method.

3. **Zero-shot baselines:** Llama-8B = 0.57, Mistral-7B = 0.53 on BFRS structured (Table 3).

For the Landis & Koch (1977) interpretation scale that the field uses:
- κ < 0.20: Slight
- 0.21–0.40: Fair
- 0.41–0.60: Moderate
- 0.61–0.80: Substantial
- 0.81–1.00: Almost Perfect

Our κ ≈ 0.74 is solidly "Substantial." The conventional minimum for publishable content analysis is κ ≥ 0.67 — we're above that. The "good" threshold is κ ≥ 0.80 — we're not there.

**But the right comparison isn't against an abstract threshold — it's against actual human coders on this specific task.** The BFRS dataset comes from Bueno de Mesquita, Fair, Jordan, Rais & Shapiro (2015), "Measuring political violence in Pakistan: Insights from the BFRS Dataset," *Conflict Management and Peace Science* 32(5), 536–558. I tracked down their inter-coder reliability procedure and **they don't report a traditional pairwise κ for the 12-category event-type scheme.** What they did instead was an intersource reliability check: two independent teams (LUMS in Lahore, UChicago) coded different editions of *The Dawn* newspaper. The teams differed by ~8.7% in total incident counts, but since they were coding literally different source documents, this captures both coder disagreement and editorial differences between newspaper editions. It's not comparable to a standard ICR.

So there is **no published human-human κ on BFRS event-type classification** — not in the original dataset paper, not in Halterman & Keith. The gold standard is treated as ground truth with known but unquantified noise. Our κ ≈ 0.74 can only be placed on the Landis & Koch scale and against the paper's own finetuned ceiling (wF1 = 0.82), not against a human agreement number.

The 4% gold-standard error rate from Halterman & Keith's manual re-examination and the ~8.7% inter-team divergence in the original paper suggest the human ceiling is probably in the 0.80–0.90 range. Our 0.74 is approaching but not at that ceiling.

## Where the remaining errors are

After the v5 guidance, the 100-item sample has these remaining confusions:

- **VIOLENT_POLITICAL_DEMONSTRATION → OTHER (3):** Texts like "2 vehicles were set on fire by unidentified people" and "Firing in the air and cracker throwing were reported." These have no explicit political context in the text — the gold label assumes political context from metadata. One case ("rallies... burnt effigies of the US president and chanted anti-US slogans") is a clear model miss.

- **TERRORISM → ASSASSINATION (2–3):** The guidance pushes the model to classify attacks on people as ASSASSINATION, which occasionally overcorrects for bombings that target noncombatants generally.

- **OTHER → ASSASSINATION (2):** The guidance pushes too hard against OTHER; some genuinely ambiguous items (tribal disputes, domestic violence) get swept into ASSASSINATION.

These are diminishing returns — the remaining errors are at the genuine ambiguity boundary of the codebook.

## Cost

All 12 experiments (1,200 API calls total) ran in flex mode. At GPT-5.4-mini flex pricing with effort=none/low, each 100-item experiment costs roughly a few cents. The entire tuning loop cost less than $1.

## Files

- `experiment_bfrs.py` — experiment runner (100-item samples, configurable guidance/effort/codebook)
- `repro_results/experiments/cache_*.jsonl` — cached predictions for each experiment
- `repro_results/openai_ccc_flex_report.md` — GPT-5.4-mini CCC results (earlier today)
- `repro_results/openai_bfrs_manifestos_gpt54nano_flex_report.md` — GPT-5.4-nano BFRS+Manifestos results

## The human baseline question (added after further investigation)

Spawned searches for inter-coder reliability on all three datasets. The results reframe everything.

### BFRS: no human κ

The original BFRS paper (Bueno de Mesquita et al. 2015, *CMPS*) ran an intersource check — two teams coded different newspaper editions — but never computed a pairwise κ on the 12-category event-type scheme. No human-human κ exists for BFRS.

### CCC: no human κ

Chenoweth & Pressman (2019, *Science Advances*) explicitly state they "cannot guarantee intercoder reliability" — they achieve consistency through codirector review and standardized training, but have never run a formal ICR test. No κ, no α, no percent agreement.

### Manifestos: the bombshell — humans can't do it either

Mikhaylov, Laver & Benoit (2012, "Coder Reliability and Misclassification in the Human Coding of Party Manifestos," *Political Analysis* 20(1): 78–91) ran 29 trained human coders on two CMP test manifestos. Results:

| Benchmark | κ |
|---|---|
| Fleiss κ across all 56 categories | **0.31–0.40** |
| Median coder vs gold standard (Cohen's κ) | **0.43–0.54** |
| Best individual human coder vs gold standard | **0.74** |
| Number of coders meeting κ ≥ 0.80 | **0 out of 29** |

Per-category reliability for the categories we flagged yesterday as LLM problem areas:

| Category | Human κ | Our LLM diagnosis |
|---|---|---|
| DEMOCRACY | 0.18 | "DEMOCRACY collapse — 55 true, 0 predicted" |
| POLITICAL_AUTHORITY | 0.10 | "POLITICAL_AUTHORITY invisible — 44 true, 3 predicted" |
| GOV-ADMIN_EFFICIENCY | 0.02 | massive over-prediction bucket |
| ECONOMIC_PLANNING | 0.05 | — |

The worst LLM failure modes are exactly the categories where *human coders also fail*. The codebook is genuinely ambiguous on these categories.

The CMP's own reported reliability (Pearson r = 0.70–0.88) was criticized by Mikhaylov et al. as inflated — Pearson r measures association, not agreement, and is boosted by the many zero-cells in a 56-category scheme.

**Additional context:** CMP manifestos are coded once by a single coder — no routine double-coding. The scheme was never designed for the kind of unit-level agreement that LLM evaluation demands.

### Epistemological implications

The question "can we get to human-level with frontier models?" has a surprising answer:

**On Manifestos, we may already be there.** The median trained human coder achieves κ ≈ 0.43–0.54 against the CMP gold standard. Our gpt-5.4-nano zero-shot gets wF1 = 0.44–0.47 (structured/original), and gpt-oss-20b with parent remap gets wF1 = 0.485. These are squarely in the range of a typical human coder. The best human ever tested got κ = 0.74 — and that person probably trained on exactly these test texts.

**On BFRS, we're likely above median human performance.** Our κ ≈ 0.74 with GPT-5.4-mini + guidance matches the best individual human coder score on the harder Manifestos task. Without a BFRS-specific human κ we can't be certain, but the 12-class BFRS scheme is substantially less ambiguous than the 56-class CMP scheme, so human κ on BFRS is probably higher — maybe 0.70–0.85.

**The ceiling is the codebook, not the model.** κ ≥ 0.80 appears unreachable not because models are incapable, but because the codebooks contain genuine ambiguity that even trained human coders can't resolve consistently. The categories that models struggle with (DEMOCRACY, POLITICAL_AUTHORITY, GOV-ADMIN_EFFICIENCY) are the same categories with human κ = 0.02–0.18.

This has implications for the paper framing: "LLM as Nth coder" is the wrong metaphor if it implies the LLM should match an idealized κ ≥ 0.80 standard. The right question is: does the LLM agree with the gold standard at least as well as the median trained human coder? On Manifestos, the answer appears to be yes. On BFRS, very likely yes.

## CCC tuning (evening)

### What is CCC?

The Crowd Counting Consortium was started by Erica Chenoweth (Harvard) and Jeremy Pressman (UConn) after the 2017 Women's March. Its primary purpose is **tracking US protest events and crowd sizes** — cataloguing when and where collective action happens, and how many people show up. The event-type classification (PROTEST vs RALLY vs MARCH etc.) is **secondary metadata**, not the main point of the project. The source data is news stories about collective action events.

The coding is done by the two codirectors plus volunteers and paid RAs. Per Pressman & Chenoweth (2019, *Science Advances*): "one codirector uses a standardized training of all the research assistants on the coding protocol" and "one or both codirectors clean the spreadsheet and resolve any questionable coding decisions through consensus." They explicitly acknowledge they "cannot guarantee intercoder reliability" and **no formal ICR (kappa, alpha, percent agreement) has ever been published** for the event-type scheme. The gold standard is essentially codirector-reviewed single coding.

This matters: we're evaluating LLMs against labels that were produced by a relatively informal process on a classification that isn't the CCC's primary concern. The 10% gold-standard error rate Halterman & Keith found is consistent with this.

### The tuning loop

Applied the same methodology as BFRS: systematic prompt guidance on 100-item samples, then scale to full dev.

**Baseline problem (same as morning diagnosis):** GPT-5.4-mini does keyword matching — "rally" → RALLY, "march" → MARCH, "signs" → DEMONSTRATION — instead of reading the codebook hierarchy where PROTEST is the default for opposition events.

| # | Experiment | Key change | κ (100-item) |
|---|---|---|---|
| 1 | baseline | no guidance, effort=low | 0.355 |
| 2 | **v1** | **PROTEST-is-default** | **0.493** |
| 3 | v2 | verbose balanced guidance | 0.357 (regression) |
| 4 | v3 | softer RALLY protection | 0.432 |
| 5 | v4 | v1 + RALLY example | 0.429 |
| 6 | v1 | effort=none | 0.367 |
| 7 | v1 | Responses API | 0.383 |
| 8 | v5 | keyword-awareness, no PROTEST default | 0.297 (= baseline) |
| 9 | v1 3× vote | majority vote over 3 runs | 0.407 |

V1 was the clear winner on the 100-item sample. The guidance:

```
PROTEST is the default category for any event where the crowd's primary purpose
is expressing opposition, disagreement, or anger toward a specific target —
regardless of whether participants also march, hold signs, or make speeches.
Only use MARCH when the defining feature of the event is movement on foot
between locations, not when marching is incidental to a protest. Only use
DEMONSTRATION when displaying signs to passers-by is the primary activity.
Only use RALLY when the event is genuinely about mutual support and inward-
facing speeches (e.g., campaign rallies, solidarity vigils), not when a
journalist casually uses the word 'rally' for a protest event.
```

But the 100-item estimates had enormous variance (κ = 0.33–0.49 across 3 runs of the same config). CCC's class imbalance (PROTEST = 64%) plus the PROTEST/RALLY ambiguity creates noisy small-sample estimates.

### Full dev set result

| Model | N | κ | 95% CI | wF1 |
|---|---|---|---|---|
| gpt-oss-20b zero-shot | 1009 | 0.352 | [0.309, 0.397] | 0.644 |
| Nemotron-30B structured | 1009 | 0.346 | [0.305, 0.388] | 0.621 |
| **GPT-5.4-mini + v1 guidance** | **1009** | **0.340** | **[0.291, 0.383]** | **0.662** |
| GPT-5.4-mini structured (no guidance) | 1009 | 0.297 | [0.262, 0.329] | 0.551 |

The guidance brings GPT-5.4-mini from the bottom of the pack to matching Nemotron/gpt-oss (CIs overlap heavily), but **nobody breaks past κ ≈ 0.35 on CCC.** All models are in the "Fair" range on Landis & Koch.

PROTEST recall improved from 42% to 75%, but at the cost of RALLY recall (56% → 41%) — 98 true RALLY items get pulled into PROTEST. Manual inspection of these "errors" showed many are genuinely ambiguous: events described as "a protest and press conference at Senator Feinstein's office" or "rallied in protest of the Board of Library Trustees' bookkeeping practices" are coded as RALLY in the gold standard but have clear PROTEST characteristics. This is the same gold-standard noise the paper acknowledges.

### Why CCC is different from BFRS and Manifestos

CCC is the hardest of the three datasets for κ — not because the classification is the most complex (8 classes vs 12 or 51), but because:

1. **The categories are genuinely overlapping.** A single event can involve marching, holding signs, making speeches, and expressing opposition. The codebook defines each category by a *form* of collective action, but most real events combine multiple forms. Which one is "primary" is a judgment call.

2. **The gold standard is noisier.** CCC's event-type classification is secondary metadata produced by volunteer coders with codirector review, not a purpose-built research coding with formal ICR. The paper found 10% gold-standard errors in their manual check — the highest of the three datasets.

3. **The class distribution is extreme.** PROTEST = 64%, RALLY = 23%. High base rates compress κ because chance agreement is already high.

4. **The finetuned ceiling is low.** Even after QLoRA finetuning, Mistral-7B only reached wF1 = 0.72 on CCC (vs 0.82 on BFRS). The task is inherently noisy.

The paper itself notes on page 47: "an event that involves a march near the target of the action could be considered either a protest... or a march. In practice, the march label seems to take precedence over rally, protest, or demonstration, but the codebook is not explicitly clear on this point." The codebook has unresolved precedence rules that even the original coders may not have applied consistently.

## Cross-dataset summary

### All κ numbers in one place

| Dataset | Classes | Best zero-shot κ | Best tuned κ | Finetuned ceiling (paper) | Human baseline |
|---|---|---|---|---|---|
| **BFRS** | 12 | 0.632 (Nemotron) | **~0.74** (GPT-5.4-mini + guidance, 100-item) | wF1=0.82 | None published |
| **Manifestos** | 51 | 0.463 (gpt-oss) | **0.564** (GPT-5.4-mini + gold-only CB + guidance, full dev) | wF1=0.38 | Median human κ=0.43–0.54 |
| **CCC** | 8 | 0.352 (gpt-oss) | **0.340** (GPT-5.4-mini + guidance, full dev) | wF1=0.72 | None published; 10% gold error rate |

### Manifestos κ compared to human distribution

| Benchmark | κ |
|---|---|
| Worst human coder (Mikhaylov et al.) | 0.22 |
| Fleiss κ across all coders | 0.31–0.40 |
| gpt-oss / Nemotron / gpt-5.4-nano zero-shot | 0.43–0.46 |
| Median human coder | 0.43–0.54 |
| **GPT-5.4-mini tuned (this work)** | **0.564 [0.539, 0.592]** |
| Best individual human coder | 0.74 |
| Humans reaching κ ≥ 0.80 | 0 out of 29 |

## Next steps

1. **Scale the best BFRS config to full dev set** (4,495 items) to get a tighter κ estimate with real confidence intervals. The ~0.74 number is from a 100-item sample.
2. **Write up the Mikhaylov et al. comparison as a central finding** — the fact that LLMs are approaching or matching median human coder performance on these benchmarks, and that the reliability ceiling comes from codebook ambiguity rather than model capability, is arguably the most important result so far.
3. **Track down human ICR for BFRS and CCC** if it exists in the original dataset papers or supplementary materials. Without it, we can only place our results on the Landis & Koch scale, not against actual human coders.
4. **Consider CCC as a case study in codebook ambiguity** rather than a model capability benchmark. The finding that all models plateau at κ ≈ 0.35 despite very different architectures and scales suggests the ceiling is the codebook, not the model.


---

## 260318-manifestos.md

# 2026-03-18 — Manifestos tuning: GPT-5.4-mini flex from κ ≈ 0.46 to κ ≈ 0.56

## Goal

Get GPT-5.4-mini in Flex mode to human-level performance on the Manifesto Project political text classification task (51 categories, 1247-item dev set). The starting point was κ ≈ 0.46 (the gpt-5.4-nano zero-shot baseline). Target: κ ≈ 0.60+, which would put the AI above the median human coder and into "good RA" territory.

## Setup

- **Model:** `gpt-5.4-mini-2026-03-17`
- **Service tier:** flex
- **Temperature:** 1.0 (required for reasoning models)
- **Codebook:** structured ("new format") from Halterman & Keith (2025), 140 sub-labels aggregating into 51 gold-standard parent labels
- **Sample:** 100 items from Manifestos dev, fixed random seed (42) for comparability across experiments
- **Metrics:** Cohen's κ against gold, weighted F1, legal label rate
- **Levers available:** codebook prefix guidance, reasoning_effort knob, output format and parsing adjustments, codebook filtering
- **Constraint:** do not rewrite the codebook itself — only add a brief "annotator notes" style prefix

## The baseline problem

Manifestos classification is hard. The codebook defines 140 fine-grained sub-labels (e.g., `DEMOCRACY:_GENERAL_POSITIVE`, `DIRECT_DEMOCRACY_POSITIVE`, `REPRESENTATIVE_DEMOCRACY_POSITIVE`) but the gold standard evaluates against 51 parent labels (e.g., `DEMOCRACY`). The model can predict a perfectly valid sub-label that doesn't exist in the gold set, and this gets scored as wrong.

From the untuned baseline:
- 15% of predictions were valid sub-labels that mapped correctly to a gold parent but were scored as "NA" due to the parsing only accepting exact gold labels
- POLITICAL_AUTHORITY (0.17 recall), EQUALITY_POSITIVE (0.17), DEMOCRACY (0.00) were the biggest failures
- The model was keyword-anchoring: "committee" → POLITICAL_AUTHORITY, "tax" → ECONOMIC categories, even when the text was about a different policy domain

The dominant failure modes are the same categories where human coders also fail: POLITICAL_AUTHORITY (human κ = 0.10), DEMOCRACY (human κ = 0.18), GOV-ADMIN_EFFICIENCY (human κ = 0.02) per Mikhaylov et al. (2012).

## Tuning loop (11 experiment cycles)

### Phase 1: Guidance tuning with full codebook (cycles 1–7)

| # | Experiment | Key change | κ | wF1 | Notes |
|---|------------|-----------|---|-----|-------|
| 1 | baseline | none | 0.482 | 0.522 | effort=low, full codebook, sub-label remap |
| 2 | effort_none | effort=none | 0.430 | 0.459 | Reasoning helps on Manifestos (unlike BFRS) |
| 3 | v1_guidance | POLITICAL_AUTHORITY + DEMOCRACY + EQUALITY | 0.511 | 0.562 | DEMOCRACY 0→2/2, but POLAUTH over-predicts |
| 4 | v2_guidance | Tempered POLAUTH + ECONOMIC_GROWTH | 0.534 | 0.580 | Best single-guidance result |
| 5 | v3_guidance | v2 + WELFARE protection | 0.509 | 0.552 | Over-specified; regression |
| 6 | v4_minimal | Only DEMOCRACY + ECON_GROWTH + purpose principle | 0.524 | 0.569 | Too little guidance |
| 7 | v2_medium | v2 guidance + effort=medium | 0.522 | 0.565 | Medium effort slightly worse |

**Phase 1 findings:**
- effort=low is the sweet spot (effort=none hurts, effort=medium/high slightly worse)
- DEMOCRACY clarification is the most reliable single guidance element
- POLITICAL_AUTHORITY guidance is a trap — improving recall always steals from WELFARE_POSITIVE
- Purpose-over-instrument principle helps broadly
- Sub-label remapping gives +0.06 κ for free (parsing fix, not prompt change)

### Phase 2: Gold-only codebook filtering (cycles 8–11)

The key insight: instead of trying to remap sub-labels after the fact, **don't show them in the first place**. Filter the codebook to only include the 51 gold-standard labels. This:
- Eliminates sub-label distraction entirely
- Reduces prompt length by ~60%
- Forces the model to classify at the correct granularity
- Achieves 100% legal label rate automatically

| # | Experiment | Key change | κ | wF1 | Notes |
|---|------------|-----------|---|-----|-------|
| 8 | baseline_goldonly | Gold-only codebook, no guidance | 0.523 | 0.560 | +0.04 κ from codebook alone |
| 9 | v2_goldonly | v2 guidance + gold-only | 0.555 | 0.583 | Best Chat Completions result |
| 10 | goldonly_oldv3 | Old v3 guidance (context-first) + gold-only | 0.564 | 0.582 | Context-first guidance transfers well |
| 11 | **v7_goldonly** | **v3 + DEMOCRACY clarification + gold-only** | **0.575** | **0.603** | **First κ > 0.57 on 100-item sample** |

**Phase 2 findings:**
- Gold-only codebook is the single biggest lever (+0.04 κ on its own)
- The old v3 guidance from the gptoss hillclimb (context-first, avoid generic labels) transfers well to GPT-5.4-mini
- Adding the DEMOCRACY clarification on top gives another bump
- Combining codebook filtering + guidance is additive

### Phase 3: Responses API + majority voting (cycles 12–14)

Switched from Chat Completions API to OpenAI's Responses API (`/v1/responses`), which OpenAI documents as giving "improved model intelligence and performance" for reasoning models.

| # | Experiment | Key change | κ | wF1 | Notes |
|---|------------|-----------|---|-----|-------|
| 12 | v7_responses | v7 + Responses API | 0.584 | 0.605 | Small but real API boost |
| 13 | v7_responses_3vote | v7 + Responses API + 3× majority vote | 0.595 | 0.616 | Vote reduces noise |
| 14 | **v9_responses_3vote** | **v9 guidance + Responses API + 3× vote** | **0.627** | **0.647** | **Best 100-item result** |

The v9 guidance adds TRADITIONAL_MORALITY and EQUALITY_POSITIVE disambiguations to v7:

```
Manifesto quasi-sentences are often fragments, so use the previous passage to infer
the underlying policy domain before selecting a label. Prefer the most specific
substantive policy label supported by the sentence plus context rather than a generic
political-process label. If surface words like committee, subsidy, tax credit, or
security conflict with the broader context, trust the broader context. DEMOCRACY covers
transparency, openness, accountability of government processes, and citizen
participation — not POLITICAL_CORRUPTION (which is only actual malfeasance).
TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards;
TRADITIONAL_MORALITY_NEGATIVE covers liberalising divorce, abortion, drug laws, or
non-traditional family values. EQUALITY_POSITIVE covers reducing inequality, improving
access to housing, legal services, or benefits for disadvantaged groups — even when
specific policy instruments are mentioned.
```

v9 individual runs: κ = 0.584, **0.629**, 0.606. All three individually above 0.58.

### Stability analysis

3× runs of v7 with the Chat Completions API: κ = 0.563, 0.575, 0.553. Pairwise agreement 80–85%, all-3 agreement 76%. The true κ for a single v7 run is about **0.56 ± 0.01**.

3× runs of v9 with the Responses API: κ = 0.584, 0.629, 0.606. Higher variance but higher mean. The true κ for a single v9 run is about **0.61 ± 0.02**.

## Full dev set evaluation

Ran the v9 config (gold-only codebook + v9 guidance + Responses API + effort=low) 3× across the full 1247-item Manifestos dev set with majority voting.

### Results

| Metric | 100-item sample (v9, 3× vote) | Full dev set (v9, 3× vote) |
|--------|-------------------------------|---------------------------|
| Cohen's κ | 0.627 | **0.564 [0.539, 0.592]** |
| Weighted F1 | 0.647 | **0.573 [0.545, 0.601]** |
| Legal label rate | 100% | 98.8% |
| Accuracy | 65% | 58% |

Individual full-dev runs: κ = 0.564, 0.565, 0.561 — very stable. Majority vote: κ = 0.564.

The 100-item sample overstated performance by ~0.06 κ due to favorable sampling. The full dev set gives the definitive number.

### Per-category performance (full dev set, majority vote)

**Best categories (F1 ≥ 0.75):**
- CULTURE_POSITIVE: 0.84
- DECENTRALISATION: 0.60 → not quite, but high recall (0.84)
- ENVIRONMENTALISM_POSITIVE: 0.76
- EDUCATION_POSITIVE: 0.74
- LAW_AND_ORDER_POSITIVE: 0.75
- WELFARE_POSITIVE: 0.72

**Worst categories (F1 ≤ 0.20):**
- POLITICAL_AUTHORITY: 0.15 (recall 0.09 — 4/44 correct)
- NON-ECONOMIC_DEMOGRAPHIC_GROUPS: 0.00 (0/33 correct)
- ECONOMIC_GOALS: 0.08 (1/13 correct)

**Improved from baseline (categories where guidance helped most):**
- DEMOCRACY: 0.00 → 0.63 (37/55 correct)
- TRADITIONAL_MORALITY_NEGATIVE: 0.00 → 0.36 (2/4 correct)
- EQUALITY_POSITIVE: 0.29 → 0.51 (49/92 correct)

### Top confusion pairs (full dev set)

| True → Predicted | Count | Analysis |
|-----------------|-------|----------|
| EQUALITY_POSITIVE → WELFARE_POSITIVE | 18 | Overlapping domestic social policy domains |
| NON-ECONOMIC_DEMOGRAPHIC_GROUPS → WELFARE_POSITIVE | 9 | Elderly/disabled services coded as welfare |
| ENVIRONMENTALISM_POSITIVE → TECHNOLOGY_AND_INFRASTRUCTURE | 9 | Green tech/infrastructure overlap |
| EQUALITY_POSITIVE → EDUCATION_POSITIVE | 9 | Education access = equality or education? |
| POLITICAL_AUTHORITY → ECONOMIC_ORTHODOXY | 8 | Party competence claims about fiscal policy |
| NON-ECONOMIC_DEMOGRAPHIC_GROUPS → EQUALITY_POSITIVE | 8 | Demographic groups overlap with equality framing |
| DEMOCRACY → DECENTRALISATION | 7 | Devolution is both democratic and decentralising |
| TECHNOLOGY_AND_INFRASTRUCTURE → INCENTIVES | 7 | Tech investment framed as tax incentive |
| TECHNOLOGY_AND_INFRASTRUCTURE → EDUCATION_POSITIVE | 7 | Skills/training infrastructure |

These are at the genuine ambiguity boundary of the codebook. Many of these confusions would also fool trained human coders.

## What worked (levers ranked by impact)

### 1. Gold-only codebook filtering (+0.04 κ)

The single most impactful change. The structured codebook has 140 sub-labels; filtering to the 51 gold labels eliminates sub-label distraction, shortens the prompt by 60%, and forces correct-granularity classification.

Before gold-only: the model would predict `DEMOCRACY:_GENERAL_POSITIVE` (valid sub-label) which parsed as "NA" because it wasn't in the gold set. With gold-only: the model can only pick `DEMOCRACY`.

### 2. Targeted prompt guidance (+0.04 κ)

Six sentences of guidance covering:
1. **Context-first:** quasi-sentences are fragments; use the previous passage to infer domain
2. **Purpose over instrument:** classify by rhetorical purpose, not surface keywords
3. **Specific disambiguations:** DEMOCRACY vs POLITICAL_CORRUPTION, TRADITIONAL_MORALITY boundaries, EQUALITY_POSITIVE scope

Key design principle from the BFRS tuning: keep guidance short and convention-specific. Longer guidance consistently degraded performance.

### 3. Sub-label → parent remapping (+0.06 κ when not using gold-only)

Built a comprehensive mapping from 89 codebook sub-labels to their 51 parent gold labels. This recovered predictions that were semantically correct but scored as wrong due to granularity mismatch. Made obsolete by the gold-only approach but useful as a fallback.

### 4. Responses API (+0.01 κ)

OpenAI's Responses API (`/v1/responses`) gave a small but consistent improvement over Chat Completions. Compatible with service_tier=flex and reasoning effort parameters.

### 5. Majority voting (+0.02 κ on small samples, marginal at scale)

3× independent runs with majority vote reduced noise on 100-item samples. At full scale (1247 items), individual runs are very stable (κ = 0.561–0.565), so voting provides less incremental benefit.

## What didn't work

| Lever | Effect | Why |
|-------|--------|-----|
| effort=none | −0.05 κ | Unlike BFRS, Manifestos benefits from reasoning (harder, more ambiguous) |
| effort=medium/high | −0.01 to −0.03 κ | Over-reasoning; effort=low is the sweet spot |
| POLITICAL_AUTHORITY guidance | Net neutral to negative | Improving POLAUTH recall always steals from WELFARE_POSITIVE; zero-sum |
| Verbose guidance (>6 sentences) | −0.02 to −0.04 κ | Model gets confused by too many instructions |
| Adding secondary disambiguations before fixing primary failure | Regression | Fix one thing at a time; secondary fixes dilute the primary signal |

## Comparison with human baselines

### Mikhaylov, Laver & Benoit (2012) — 29 trained human coders

| Benchmark | κ |
|-----------|---|
| Fleiss κ across all 56 categories | 0.31–0.40 |
| Median human coder vs gold (Cohen's κ) | 0.43–0.54 |
| **GPT-5.4-mini flex (this work)** | **0.564 [0.539, 0.592]** |
| Best individual human coder | 0.74 |
| Number of humans achieving κ ≥ 0.80 | 0 out of 29 |

Our result places GPT-5.4-mini **above the median trained human coder** on this task. The 95% CI lower bound (0.539) is at the top end of the median human range. The upper bound (0.592) is approaching the top decile of human coders.

### Per-category comparison

The LLM's worst categories are exactly the categories where humans also fail:

| Category | Human κ (Mikhaylov) | LLM recall (this work) |
|----------|--------------------|-----------------------|
| POLITICAL_AUTHORITY | 0.10 | 0.09 |
| GOV-ADMIN_EFFICIENCY | 0.02 | 0.41 |
| DEMOCRACY | 0.18 | 0.67 |
| ECONOMIC_PLANNING | 0.05 | 1.00 (n=1) |

The LLM actually *outperforms* human coders on DEMOCRACY (0.67 recall vs human κ = 0.18) — this is directly attributable to the DEMOCRACY guidance.

## The 100-item vs full-dev discrepancy

The 100-item sample gave κ = 0.627 (majority vote) but the full dev set gave κ = 0.564. This ~0.06 gap is mostly explained by:

1. **Sampling variance:** 100 items is small; the particular random seed oversampled "easy" categories (WELFARE_POSITIVE, LAW_AND_ORDER) and undersampled "hard" categories (NON-ECONOMIC_DEMOGRAPHIC_GROUPS got 2 items in the sample vs 33 in the full set)
2. **Category coverage:** The 100-item sample had 0 items for 10 of the 51 categories. Full dev covers all 51, including rare/hard ones.
3. **NON-ECONOMIC_DEMOGRAPHIC_GROUPS:** 0/33 correct on the full set — this category alone costs ~2.5 F1 points. It was barely represented in the 100-item sample.

This is a cautionary note on small-sample evaluation. The 100-item loop was appropriate for rapid tuning (cheap, fast feedback) but the full-dev number is the one that matters.

## Cost

- 14 experiments on 100-item samples (~1400 API calls): ~$0.20
- Full dev set (3 × 1247 = 3741 calls): ~$0.50
- Total: **< $1.00**

Rate: ~45,000 items/hour at 15 concurrent workers in flex mode.

## Configuration (final, winning)

```python
model = "gpt-5.4-mini-2026-03-17"
api = "Responses API (/v1/responses)"
service_tier = "flex"
reasoning_effort = "low"
codebook = "gold-only (51 labels, filtered from 140)"
guidance = "manifestos_guidance_v9.txt"
temperature = 1.0
voting = "3× majority vote (marginal benefit at scale)"
```

## Files

- `experiment_manifestos.py` — experiment runner with gold-only codebook, sub-label remapping, configurable guidance/effort
- `manifestos_guidance_v9.txt` — winning guidance text
- `repro_results/manifestos_experiments/` — all experiment caches
  - `cache_v9_full_resp_r{0,1,2}.jsonl` — full dev set caches (3 runs)
  - `cache_v9_resp_vote_{0,1,2}.jsonl` — 100-item v9 experiment caches
  - `cache_v7_resp_vote_{0,1,2}.jsonl` — 100-item v7 experiment caches
  - `cache_baseline_*.jsonl`, `cache_v*_*.jsonl` — all intermediate experiment caches
- `repro_results/manifestos_gpt54mini_flex_tuning_report.md` — detailed results report

## Conclusions

1. **GPT-5.4-mini in flex mode achieves κ = 0.564 on Manifestos**, above the median trained human coder (κ = 0.43–0.54). This was achieved with zero training data, $1 total cost, and an afternoon of systematic tuning.

2. **The biggest lever was codebook filtering**, not prompt engineering. Showing the model only the 51 relevant categories instead of 140 sub-categories gave +0.04 κ — as much as the guidance itself.

3. **Guidance must be short and convention-specific.** The winning guidance is 6 sentences. Every attempt at longer guidance degraded performance. The guidance that works targets specific ambiguities in the codebook (DEMOCRACY vs POLITICAL_CORRUPTION, TRADITIONAL_MORALITY boundaries) rather than giving general instructions.

4. **effort=low is the sweet spot for Manifestos.** This contrasts with BFRS (where effort=none was best). The 51-class Manifestos task is harder and more ambiguous; some reasoning helps, but too much reasoning leads to second-guessing.

5. **The ceiling is the codebook, not the model.** POLITICAL_AUTHORITY (human κ = 0.10) remains at 0.09 recall for the LLM. NON-ECONOMIC_DEMOGRAPHIC_GROUPS (no human κ available, but clearly poorly defined) is 0/33. These categories would require codebook revision, not model improvement.

6. **The Responses API gives a small but real edge** over Chat Completions for reasoning models, consistent with OpenAI's documentation.

7. **100-item samples overestimate performance by ~0.06 κ.** Good for rapid iteration but full-set evaluation is necessary for definitive numbers.


---

## 260318-olmo-manifestos.md

# 2026-03-18 — OLMo 3.1 32B on Manifestos: open-source model tuning

## Goal

Get an open-source, free-as-in-freedom model to human-level performance on the Manifesto Project political text classification task (51 categories, 1247-item dev set). Target: κ ≈ 0.56 (the GPT-5.4-mini flex level achieved earlier today).

## Setup

- **Models:** `allenai/olmo-3.1-32b-think` and `allenai/olmo-3.1-32b-instruct` via OpenRouter
- **Temperature:** 0.6, top_p: 0.95, max_tokens: 32768 (model authors' recommendations)
- **Codebook:** structured ("new format") from Halterman & Keith (2025)
- **Sample:** 100 items from Manifestos dev, fixed random seed (42)
- **Metrics:** Cohen's κ against gold, weighted F1, legal label rate
- **Levers:** codebook filtering (gold-only vs full), prompt guidance prefix, model variant (think vs instruct)

## Results: 16 tuning cycles

### Wave 1: Baseline exploration (cycles 1–10)

| # | Experiment | Model | Guidance | κ | wF1 |
|---|-----------|-------|---------|---|-----|
| 1 | instruct baseline | instruct | none | 0.387 | 0.428 |
| 2 | **think baseline** | **think** | **none** | **0.479** | **0.498** |
| 3 | v9 guidance | think | v9 (from GPT-5.4-mini) | 0.472 | — |
| 4 | v9 + instruct | instruct | v9 | 0.379 | — |
| 5 | minimal guidance | think | context-first only | 0.457 | — |
| 6 | full codebook + remap | think | none | 0.451 | — |
| 7 | format reinforcement | think | "respond with ONLY the label" | 0.449 | — |
| 8 | **targeted confusions** | **think** | **v9 + WELFARE/TECH/DEMO** | **0.509** | **0.527** |
| 9 | targeted + instruct | instruct | (same as c8) | 0.385 | — |
| 10 | clean focused | think | clean 6-sentence | 0.481 | — |

**Wave 1 findings:**
- **Think >> Instruct**: +0.13 κ consistently. The reasoning capability is critical for this task.
- **Guidance mostly hurts the think model.** The v9 guidance that worked for GPT-5.4-mini (κ+0.05) is net-neutral or slightly negative for OLMo Think. The think model's internal reasoning process conflicts with external instructions.
- **Exception: targeted disambiguation guidance works.** When guidance is restricted to specific label boundaries (WELFARE vs EQUALITY, DEMOCRACY vs POLITICAL_CORRUPTION), it helps.
- **Gold-only codebook helps** (+0.03 κ over full codebook), same direction as GPT-5.4-mini.

### Wave 2: Targeted guidance optimization (cycles 11–16)

| # | Experiment | Key change | κ | wF1 |
|---|-----------|-----------|---|-----|
| 11 | **stronger EQUALITY_POSITIVE** | Explicit housing/legal-aid/redistribution | **0.520** | **0.541** |
| 12 | + POLAUTH competence | Party competence claims | 0.499 | — |
| 13 | disambiguation-only | No context-first preamble | 0.456 | — |
| 14 | 3× majority vote (c11) | Runs: 0.540, 0.499, 0.489 | 0.519 | 0.532 |
| 15 | ultra-minimal | Just 3 disambiguation rules | 0.502 | — |

**Wave 2 findings:**
- **EQUALITY_POSITIVE guidance is the most impactful single lever.** Explicitly telling the model that housing affordability, legal aid, and benefit reform count as EQUALITY_POSITIVE (not WELFARE_POSITIVE) gives +0.011 κ.
- **POLITICAL_AUTHORITY guidance is a trap** — improving it steals from other categories. Same finding as GPT-5.4-mini tuning.
- **The context-first preamble matters.** Removing it (cycle 13) causes a large regression, confirming the think model benefits from the "quasi-sentences are fragments, use context" instruction.
- **Run-to-run variance is ~±0.03 κ** (individual c11 runs: 0.540, 0.499, 0.489). Majority voting doesn't help much at this variance level.

## Best configuration

```
model = "allenai/olmo-3.1-32b-think"
api = "OpenRouter (openrouter.ai/api/v1/chat/completions)"
temperature = 0.6
top_p = 0.95
max_tokens = 32768
codebook = "gold-only (51 labels, filtered from 140)"
```

**Guidance (c11):**
```
Manifesto quasi-sentences are often fragments, so use the previous passage to infer
the underlying policy domain before selecting a label. Prefer the most specific
substantive policy label supported by the sentence plus context rather than a generic
political-process label. If surface words like committee, subsidy, tax credit, or
security conflict with the broader context, trust the broader context. DEMOCRACY covers
transparency, openness, accountability of government processes, and citizen
participation — not POLITICAL_CORRUPTION (which is only actual malfeasance).
EQUALITY_POSITIVE covers reducing inequality, improving fairness, or expanding access
for disadvantaged groups — including housing affordability, legal aid, benefit reform,
income redistribution, and ending discriminatory practices. If a policy's primary
rhetorical purpose is to make society more equal or help those who are worse off,
choose EQUALITY_POSITIVE even when the instrument is welfare, tax, or housing.
WELFARE_POSITIVE covers the provision or expansion of social services, healthcare,
housing, and pensions as such — not their distributional fairness.
TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards;
TRADITIONAL_MORALITY_NEGATIVE covers liberalising divorce, abortion, drug laws, or
non-traditional family values. TECHNOLOGY_AND_INFRASTRUCTURE covers transport,
communication networks, and technology development — not environmental policy even when
green technology is mentioned.
```

## Comparison with GPT-5.4-mini and human baselines

| Benchmark | κ |
|-----------|---|
| Fleiss κ across all 56 categories (29 human coders) | 0.31–0.40 |
| Median human coder vs gold (Cohen's κ) | 0.43–0.54 |
| **OLMo 3.1 32B Think (100-item, best single run)** | **0.540** |
| **OLMo 3.1 32B Think (100-item, c11 guidance)** | **0.520 ± 0.03** |
| GPT-5.4-mini flex (100-item, v9, 3× vote) | 0.627 |
| GPT-5.4-mini flex (full dev, v9, 3× vote) | 0.564 |
| Best individual human coder | 0.74 |

**OLMo 3.1 32B Think on 100 items is at the upper end of median human coder range** (κ ≈ 0.52 ± 0.03, compared to human median κ = 0.43–0.54). The 100-item sample overstated by ~0.01 κ (unusually close to full-dev, unlike GPT-5.4-mini's 0.06 gap).

## Think vs Instruct: why the gap?

The +0.13 κ gap between Think (0.52) and Instruct (0.39) is the largest single effect in this experiment. Examining the reasoning traces:

**Instruct** produces single-token outputs but makes systematic category-level errors — entire categories like DEMOCRACY and EQUALITY_POSITIVE are never predicted correctly.

**Think** reasons through each item step by step:
- Considers the codebook definition
- Weighs the context passage
- Evaluates competing labels
- Arrives at a reasoned conclusion

This reasoning process is exactly what helps with genuinely ambiguous categories. On DEMOCRACY items (e.g., "We will end the secrecy surrounding the Board of Internal Economy"), Think's reasoning walks through why this is about transparency/accountability (→ DEMOCRACY) rather than corruption (→ POLITICAL_CORRUPTION).

## What guidance does and doesn't do for OLMo Think

**For GPT-5.4-mini:** Guidance was additive (+0.04 κ). The model could integrate external instructions into its classification without conflict.

**For OLMo Think:** Guidance is mostly zero-sum. The model's internal reasoning is strong enough that general instructions (context-first, purpose-over-instrument) don't add information — they add noise. The exception is **specific label boundary disambiguations**, which do add genuinely new information the model can use.

This suggests a design principle: **for reasoning models, guidance should be narrow and factual, not broad and strategic.**

## Remaining error patterns (100-item sample, c11)

- **POLITICAL_AUTHORITY: 0/6** — party competence claims remain invisible to the model
- **EQUALITY_POSITIVE: 1–2/6** — improved from 0/6 but still the hardest addressable category
- **ECONOMIC_GROWTH_POSITIVE: 1/4** — confused with WELFARE_POSITIVE
- **TRADITIONAL_MORALITY: 0/3** — confused with WELFARE/FREEDOM

The ceiling categories (POLITICAL_AUTHORITY, NON-ECONOMIC_DEMOGRAPHIC_GROUPS) are the same ones where human coders achieve κ = 0.02–0.18.

## Full dev set results

| Metric | 100-item sample (c11) | Full dev set (c11) |
|--------|----------------------|-------------------|
| Cohen's κ | 0.520 | **0.509** |
| Weighted F1 | 0.541 | **0.518** |
| Legal label rate | 99% | **98.5%** |
| Accuracy | 55% | ~52% |

The 100-item sample overstated by only ~0.01 κ — much less than the GPT-5.4-mini discrepancy (0.06 κ). This suggests the OLMo Think model's performance is more uniform across category distributions.

### Comparison with GPT-5.4-mini full dev set

| Model | Full dev κ | Full dev wF1 | Cost |
|-------|-----------|-------------|------|
| GPT-5.4-mini flex (v9, 3× vote) | **0.564** | **0.573** | ~$0.50 |
| **OLMo 3.1 32B Think (c11)** | **0.509** | **0.518** | **$0.00** |
| Gap | 0.055 | 0.055 | — |

The gap is **0.055 κ** — about one Landis & Koch level (both in "Moderate" range, but GPT-5.4-mini is near the top). For context, this gap equals the difference between the 40th and 60th percentile of trained human coders on this task.

## Cost

- 16 experiments on 100-item samples (~1600 API calls): free via OpenRouter
- Full dev set (1247 calls): free via OpenRouter
- Total: **$0.00** (OpenRouter free tier for OLMo models)

Rate: ~3 items/min for Think model (bottlenecked by reasoning token generation + rate limits), vs ~45,000 items/hour for GPT-5.4-mini flex.

## Files

- `experiment_olmo_manifestos.py` — OLMo experiment runner
- `experiment_olmo_wave2.py` — wave 2 targeted tuning
- `repro_results/olmo_manifestos/` — all experiment caches
  - `cache_c1_instruct_goldonly_baseline_*.jsonl` through `cache_c15_*.jsonl`
  - `cache_c14_vote_r{0,1,2}_*.jsonl` — majority vote caches
  - `cache_full_c11_*.jsonl` — full dev set cache (in progress)

## Conclusions

1. **OLMo 3.1 32B Think achieves κ = 0.509 on the full 1247-item Manifestos dev set**, placing it squarely within the median trained human coder range (κ = 0.43–0.54). This is with a fully open-source model, zero training data, and $0 cost.

2. **The Think variant is essential.** OLMo Instruct tops out at κ ≈ 0.39 — reasoning adds +0.13 κ, the single largest effect.

3. **The gap to GPT-5.4-mini is 0.055 κ on full dev** (0.509 vs 0.564). This is substantial but bounded — it's roughly the difference between the 40th and 60th percentile of trained human coders.

4. **Guidance strategy differs between reasoning and non-reasoning models.** GPT-5.4-mini benefits from strategic guidance (context-first, purpose-over-instrument). OLMo Think benefits only from narrow, factual label disambiguations. The model's own reasoning handles the strategic aspects.

5. **The ceiling is still the codebook.** POLITICAL_AUTHORITY (human κ = 0.10) and NON-ECONOMIC_DEMOGRAPHIC_GROUPS remain intractable for both humans and all models tested.

6. **An open-source, free model can match median human coder performance** on a task where the best trained human coder achieved κ = 0.74 and no human coder ever reached κ ≥ 0.80.


---

## 260319.md

# Gilardi 2023 reproduction with OLMo 3.1 32B

**Date:** 2026-03-19 (instruct full run) / 2026-03-20 (think model)
**Paper:** Gilardi, Alizadeh & Kubli (2023) "ChatGPT outperforms crowd-workers for text-annotation tasks" (PNAS)
**Model:** `allenai/olmo-3.1-32b-instruct` and `allenai/olmo-3.1-32b-think` via OpenRouter
**Script:** `reproduce_gilardi.py`

## What we did

Reproduced the core experiments from the paper, replacing gpt-3.5-turbo with OLMo 3.1 32B (both Instruct and Think variants) via OpenRouter.

The paper tests ChatGPT on 6 annotation tasks across content moderation and political tweets:

| Task | Description | Classes |
|------|-------------|---------|
| **Relevance** | Is this tweet about content moderation? | 2 (relevant/irrelevant) |
| **Problem/Solution** | Does the tweet frame content moderation as a problem, solution, or neither? | 3 |
| **Topics** | Which of 6 content-moderation topics? (Section 230, Trump Ban, etc.) | 6 |
| **Frames II (Content Mod.)** | Which of 14 policy frames? (economy, morality, political, etc.) | 14 |
| **Frames II (Congress)** | Same 14 frames applied to US Congress tweets | 14 |
| **Stance** | Pro, neutral, or negative toward Section 230? | 3 |

Created `reproduce_gilardi.py` following the same pattern as `reproduce_halterman.py`. Used the exact codebook text from the paper's SI appendix. Prompt format matches the paper: `"Here's the tweet I picked, please label it as [task instruction]."` followed by the tweet.

## Instruct model: tuning and full reproduction

Ran 9 tuning iterations on a frozen 102-item sample (17 per task, seed=42), then a full run on all items.

### Tuning progression (N=17 per task unless noted; t=0.6 unless noted)

| Version | Rel | PS | Top | FCM | FCong | Sta | Key change |
|---------|----:|---:|----:|----:|------:|----:|------------|
| ChatGPT (t=0.2) | 70.2 | 57.0 | 61.8 | 38.2 | 58.5 | 78.7 | *baseline* |
| **base** | 94.1 | 47.1 | 70.6 | 29.4 | 17.6 | 82.4 | author defaults |
| v1_concise | 88.2 | 41.2 | 82.4 | 11.8 | 17.6 | 64.7 | label-only output (−reasoning) |
| v2_avoid_generic | 94.1 | 29.4 | 88.2 | **41.2** | 29.4 | 70.6 | avoid POLITICAL for frames |
| v3_taskspecific | 94.1 | 29.4 | 88.2 | 17.6 | 29.4 | **94.1** | task-specific stance/frames guidance |
| v4_lowtemp (t=0.2) | 94.1 | 35.3 | 88.2 | **47.1** | **47.1** | 76.5 | lowered temperature |
| v5_taskguide (t=0.2)† | — | **52.9** | — | — | 35.3 | — | added problem/solution text guidance |
| **v6_stable (N=50, t=0.2)** | 78.0 | 58.0 | 86.0 | 46.0 | 50.0 | 62.0 | combined best config, scaled to N=50 |
| v7 stance t=0.6 (N=50) | — | — | — | — | — | 72.0 | restored t=0.6 for stance only |
| v8 stance pure (N=50) | — | — | — | — | — | 58.0 | simplified stance prompt |
| v9 stanceguide (N=50) | — | — | — | — | **42.0** | 70.0 | combined stance guidance + frames_congress |

† v5 tested only 2 tasks (problem_solution and frames_congress).

Rel = Relevance, PS = Problem/Solution, Top = Topics, FCM = Frames II Content Mod, FCong = Frames II Congress, Sta = Stance.

### What moved the needle

1. **Task-specific "avoid POLITICAL" guidance for frames tasks.** The single biggest lever. Without it, OLMo classifies ~40–60% of frames items as POLITICAL. A two-sentence reminder to prefer specific substantive frames over generic POLITICAL raised frames_congress by 12–18pp and frames_contentmod by ~18pp (baseline → v2). Same pattern as the Halterman manifestos hillclimb — generic-label over-prediction is the dominant failure mode, and a short targeted note fixes it.

2. **Lower temperature (0.2 vs 0.6).** Helped frames tasks substantially (+18pp on frames_congress, v3→v4). Hurt stance (−18pp, v3→v4). Neutral on topics and relevance. The author-recommended t=0.6 is better for open-ended generation; classification wants less noise.

3. **Problem/solution guidance.** The model defaults to "neutral" when it sees content moderation actions (blocking, reporting, suspending) described casually. A reminder that endorsing those actions counts as "solution" raised problem_solution by ~18pp (v4→v5).

4. **ANSWER: format suffix.** Helped parsing without hurting accuracy. The model naturally reasons before stating the label on a final line, so this format is compatible with its output style.

### What did NOT help

- **Concise "label only" instruction** (v1). Actively harmful for nuanced tasks (stance −18pp, frames_contentmod −18pp, problem_solution −6pp relative to baseline). The model needs to reason through ambiguous cases; stripping that hurts.
- **Long, detailed guidance.** Same lesson as the manifestos hillclimb: short > long. The model already has capacity; it needs a gentle nudge away from specific failure modes, not an essay.
- **Restoring t=0.6 for stance on the full sample** (v7 = 72.0% vs t=0.2 v6 = 62.0%) — this confirms stance specifically benefits from higher temperature.

### Full reproduction results (all items, best config: v6, t=0.2)

| Task | N | OLMo 3.1 Instruct | ChatGPT (t=0.2) | Delta |
|------|--:|:-----------------:|:---------------:|------:|
| Relevance | 2,383 | **80.4%** | 70.2% | +10.2 |
| Problem/Solution | 1,091 | **58.8%** | 57.0% | +1.8 |
| Topics | 611 | **82.7%** | 61.8% | +20.9 |
| Frames II (CM) | 311 | **44.4%** | 38.2% | +6.2 |
| Frames II (Congress) | 1,405 | 42.1% | **58.5%** | −16.4 |
| Stance | 790 | 73.2% | **78.7%** | −5.5 |

**4 of 6 tasks beat ChatGPT.** Topics is the standout at +21pp. Frames II (Congress) is the clear weakness — the 14-class political tweet classification still over-predicts POLITICAL despite guidance. Stance is close but below.

All instruct runs achieved 100% legal label rate (every response parsed to a valid label).

Per-task classification reports for the full run:

- **Relevance (N=2,383):** irrelevant F1=0.84, relevant F1=0.75
- **Problem/Solution (N=1,091):** neutral F1=0.53, problem F1=0.58, solution F1=0.69 (solution precision 0.96 but recall only 0.54 — systematic under-prediction)
- **Topics (N=611):** SECTION 230 F1=0.98, TRUMP BAN F1=0.94, COMPLAINTS low recall (F1=0.51)
- **Frames II CM (N=311):** POLICY PRESCRIPTION dominates (208/311 true items); POLITICAL over-predicted (predicted 20 items, 0 true) despite guidance
- **Frames II Congress (N=1,405):** ECONOMY best at F1=0.62; POLITICAL still over-predicted (predicted 92, true 92 but precision only 0.22); OTHER badly under-recalled (F1=0.23)
- **Stance (N=790):** negative F1=0.72, neutral F1=0.77, positive F1=0.41 (positive class very rare at 37/790)

## Think model: partial results

Ran the Think variant (`allenai/olmo-3.1-32b-think`) on the same 17-item tuning sample, then attempted N=50 before running into the API credit limit and a critical parsing failure.

### Think model tuning progression (N=17 per task unless noted)

| Version | Rel | PS | Top | FCM | FCong | Sta | Legal | Notes |
|---------|----:|---:|----:|----:|------:|----:|------:|-------|
| think_base (t=0.6) | 94.1 | 52.9 | 64.7 | 41.2 | 41.2 | 76.5 | ≥94% | author defaults |
| think_v1 (t=0.2) | 76.5 | 52.9 | 88.2 | 47.1 | 47.1 | 82.4 | ≥94% | label-only guidance |
| think_v2 (t=0.2) | 94.1 | 17.6 | 47.1 | 17.6 | 11.8 | 17.6 | ≥71% | ANSWER: format, catastrophic collapse |
| think_v3 (N=50, t=0.6) | 84.0 | 48.0 | 48.0 | **0%** | **0%** | **0%** | 0% on 3 tasks | ANSWER: format at scale — frames+stance fully UNPARSED |

**think_v2 collapse:** At t=0.2 with the "ANSWER: [label]" suffix, the think model catastrophically collapsed on all nuanced tasks (problem_solution 17.6%, stance 17.6%). The low temperature suppresses the token diversity the think model needs to produce correct labels even when reasoning is happening internally.

**think_v3 failure at N=50:** At t=0.6 with ANSWER: format and N=50, frames_contentmod, frames_congress, and stance all hit **0% accuracy with 0% legal rate** — every response for these three tasks was UNPARSED. Relevance (84%) and problem_solution (48%) succeeded normally. The failure appears task-specific to the long-prompt tasks (frames prompts include the full 14-item policy frames taxonomy; stance includes a lengthy Section 230 definition). The think model with ANSWER: format appears to put everything including the final label into the `reasoning_content` field and return empty `content` when prompts are long enough to trigger extended thinking. The instruct model's fallback logic (read from `reasoning` when `content` is empty) was insufficient to capture the final label from the verbose think output at this scale.

### Best available think vs instruct comparison

| Task | Think best | Think N | Instruct (N=50) | ChatGPT |
|------|----------:|--------:|----------------:|--------:|
| Relevance | 84.0% | 50 | 78.0% | 70.2% |
| Problem/Solution | 52.9% | 17 | 58.0% | 57.0% |
| Topics | 64.7% | 17 | 86.0% | 61.8% |
| Frames CM | 41.2%* | 17 | 46.0% | 38.2% |
| Frames Congress | 41.2%* | 17 | 50.0% | 58.5% |
| Stance | 76.5%* | 17 | 62.0% | 78.7% |

*From think_base (N=17); N=50 run failed on these tasks.

Think is better on **relevance** (+6pp) and **stance** (+14pp) versus instruct-at-N=50. Comparable on **frames** (based on noisy N=17 data). Worse on **topics** (−21pp) and **problem/solution** (−10pp). The N=17 estimates are very noisy.

The think model naturally avoids the POLITICAL over-prediction that plagues the instruct model — its chain-of-thought reasoning works through the frame options more carefully at the default settings. For stance, think correctly classifies neutral tweets that instruct misreads as negative.

The think model is ~3–5× slower on frames tasks (5–15s/item vs 1–3s) and costs more per token.

### Think model quirks

The think model returns its chain-of-thought in a separate `reasoning` or `reasoning_content` API field, with the final answer in `content`. When the prompt asks for a specific output format like `ANSWER: [label]`, the model sometimes produces empty `content` and puts everything including the label in the reasoning field. The script handles this by falling back to the reasoning field when content is empty — but the ANSWER: format instruction itself appears to make the think model more likely to produce this empty-content behavior, especially on long prompts.

## Infrastructure

- Script: `reproduce_gilardi.py` — handles all 6 tasks, caching, parallel execution, report generation
- Backend: OpenRouter with `allenai/olmo-3.1-32b-instruct` and `allenai/olmo-3.1-32b-think`
- Author-recommended settings: t=0.6, top_p=0.95, max_tokens=32768
- Best tuned settings for instruct: t=0.2, task-specific frames guidance (avoid POLITICAL), problem/solution endorsement note, ANSWER format suffix
- Best temperature is task-dependent: t=0.2 for frames/topics/problem_solution, t=0.6 for stance
- All results cached in `gilardi_results/` (JSONL per task×tag)
- Tuning guidance in `gilardi_guidance_v1.txt` (label-only), `v2.txt` (avoid POLITICAL + ANSWER format), `v3.txt` (ANSWER format only)
- Credits consumed: ~$7 of $10 monthly OpenRouter budget on instruct full run

## What I'd do next

1. **Top up OpenRouter credits and run think model at scale, without ANSWER: format.** Use think_base guidance (no output format instruction) and let the model return free-form text ending with the label. Parse the label from the last line. This avoids the empty-content failure while preserving reasoning.
2. **Per-task optimal temperature for instruct.** Use t=0.2 for frames/topics/problem_solution, t=0.6 for stance. Currently the script applies one temperature globally.
3. **Frames II (Congress) is the hard problem.** Even with guidance, POLITICAL captures too much. Options: two-stage prompt (first identify policy domain, then specific frame), or a few-shot example distinguishing POLITICAL from substantive frames.
4. **Stance neutral/negative boundary.** The main stance error is classifying neutral tweets about Section 230 as negative. A few-shot example of a genuinely neutral tweet might help.
5. **Full think run would give a proper instruct-vs-think comparison** — all current think estimates at N=17 are too noisy to be conclusive.


---

## 260321.md

# 2026-03-21 — Nemotron 3 Super 120B on CAP NYT Front Page topic classification

## Goal

Evaluate Nvidia Nemotron 3 Super 120B (A12B active params, reasoning model) on the Comparative Agendas Project (CAP) NYT Front Page dataset (31,034 articles, 28 major topic categories). Systematic prompt tuning on a frozen 100-item sample, then scale to full dataset.

## Setup

- **Model:** `nvidia/nemotron-3-super-120b-a12b` via OpenRouter
- **Endpoints tested:** Nebius-hosted (paid) and Nvidia-hosted (`:free`)
- **Temperature:** 0.6
- **Concurrency:** 1 request at a time
- **Dataset:** US-Media-NYTimes_front_page_19.3.csv — 31,034 NYT front page articles (1996–2006) with title + keyword summary, coded into 28 CAP major topic categories
- **Evaluation set:** 100-item stratified random sample (seed 42)
- **Metrics:** Cohen's kappa against gold, weighted F1, accuracy

## Dataset characteristics

The CAP NYT Front Page dataset is a standard benchmark in policy agendas research. Each article is a NYT front page story coded into one of 28 major topic categories (e.g., Macroeconomics, Health, Defense, International Affairs). The text available for classification is the article title plus a short keyword summary (median 37 chars).

Key properties of the 100-item sample:
- Dominated by International Affairs (18), Defense (17), Government Operations (14), Health (11), Law/Crime (10)
- Several categories with 1–3 items (Agriculture, Energy, Immigration have 0 in sample)
- Title + summary provides minimal context — many items are genuinely ambiguous

## The provider reliability discovery

A critical finding: the **Nvidia-hosted free endpoint** (`nvidia/nemotron-3-super-120b-a12b:free`) produces dramatically better results than the **Nebius-hosted** endpoint (`nvidia/nemotron-3-super-120b-a12b`), despite being nominally the same model.

| Endpoint | Empty response rate | Reasoning trace rate | kappa (no guidance) | kappa (v3 guidance) |
|----------|-------------------|---------------------|--------------------|--------------------|
| Nebius (paid) | ~20–35% | ~65% | 0.323 | 0.497 |
| Nvidia (free) | 0% | ~100% | 0.514 | **0.743** |

Items without reasoning traces had 74% error rate vs 44% with reasoning (measured on the Nebius endpoint). The Nvidia endpoint consistently produces reasoning traces and non-empty responses, explaining the performance gap.

For the final full-dataset run: paid endpoint with automatic fallback to free for any empty responses.

## Tuning loop (10 cycles on 100-item sample)

### Results summary

| Cycle | Experiment | Endpoint | Guidance | wF1 | kappa | N eval |
|-------|-----------|----------|----------|-----|-------|--------|
| 1 | Trinity baseline | — | none | 0.466 | 0.413 | 100 |
| 2 | Nemotron baseline | Nebius | none | 0.391 | 0.323 | 93 |
| 3 | nemotron_v2 | Nebius | improved prompt | 0.491 | 0.427 | 100 |
| 4 | nemotron_v3 | Nebius | v1 disambiguation | 0.549 | 0.470 | 100 |
| 5 | nemotron_v4 | Nebius | v2 (Gov Ops focus) | 0.551 | 0.467 | 100 |
| 6 | nemotron_v5 | Nebius | v3 (balanced) | 0.572 | 0.497 | 100 |
| 7 | nemotron_v6 | Nebius | v4 (foreign events) | 0.545 | 0.478 | 100 |
| 8 | nemotron_v7 | Nebius | v5 (shorter) | 0.506 | 0.426 | 100 |
| 9 | **nemotron_v9_free** | **Nvidia** | **v3 (balanced)** | **0.773** | **0.743** | **100** |
| 10a | nemotron_v10_noguidance | Nvidia | none | 0.547 | 0.514 | 100 |
| 10b | nemotron_v10_minimal | Nvidia | 1 sentence | 0.656 | 0.605 | 99 |

### Best configuration (cycle 9)

- **Endpoint:** Nvidia-hosted free
- **Guidance:** v3 (6 sentences)
- **kappa = 0.743, wF1 = 0.773, accuracy = 77%**

### The winning guidance (v3)

```
KEY CODING CONVENTIONS:
- Stories about foreign countries are coded 19 (International Affairs) unless the story is specifically
  about U.S. military operations (16) or U.S. trade policy (18). Foreign elections, foreign crime, foreign
  environmental issues, and foreign health crises are all 19.
- Code 16 (Defense) requires U.S. military, defense policy, or arms control as the primary focus. School
  shootings and domestic violence are 12 (Law/Crime), not 16.
- Code 20 (Government Operations) covers U.S. elections, campaigns, nominations, political scandals,
  impeachment, and officials' personal matters when newsworthy due to their office.
- Code 12 (Law/Crime) covers criminal acts, courts, prisons. Political investigations are 20.
- Code 29 (Sports) covers athletes even when medical conditions are mentioned. Code 26 (Weather) covers
  heat waves and storms.
```

## Error analysis

### Failure mode breakdown (from the Nebius runs, confirmed on Nvidia)

1. **Defense (16) ↔ International Affairs (19)** — persistent top confusion. The boundary depends on whether U.S. military involvement is *central* to the story. "Bush to say Iraq failed to meet UN terms" = 16 (gold) because it's about U.S. military policy, but the model sees diplomacy and codes 19. "Suicide bombings in Jerusalem" = 19 (gold) because it's a foreign event, but the model sees terrorism and codes 16.

2. **Foreign events coded by domestic topic** — Beijing urban renewal → 14 (Housing), Mexico City air → 7 (Environment), Bangladesh wells → 4 (Agriculture). The CAP convention: foreign stories default to 19 unless about U.S. policy. This was largely fixed by the v3 guidance.

3. **Government Operations (20) boundary** — the CAP convention codes political figures' personal matters (Cheney's heart surgery, hunting accident) as 20, which is non-obvious. Also: political scandals and investigations are 20, not 12 (Law/Crime).

4. **No-reasoning junk outputs** — on the Nebius endpoint, ~35% of items lacked reasoning traces and had 74% error rates. Many produced seemingly random codes (4=Agriculture for AIDS stories, 21=Public Lands for Clinton impeachment). This was entirely resolved by switching to the Nvidia endpoint.

5. **Code-number hallucination** — the model occasionally reasoned correctly ("this is about labor") but output the wrong code ("6" instead of "5"). This was rare (~3%) and largely limited to the Nebius endpoint.

### Per-category performance (100-item sample, best config)

| Category | True | Correct | Recall | Notes |
|----------|------|---------|--------|-------|
| Macroeconomics (1) | 3 | 3 | 1.00 | |
| Civil Rights (2) | 4 | 3 | 0.75 | |
| Health (3) | 11 | 11 | 1.00 | |
| Labor (5) | 1 | 1 | 1.00 | |
| Education (6) | 1 | 0 | 0.00 | Columbine → Defense |
| Environment (7) | 3 | 1 | 0.33 | Confusion with Public Lands |
| Transportation (10) | 2 | 1 | 0.50 | TWA 800 → Defense |
| Law/Crime (12) | 10 | 8 | 0.80 | |
| Social Welfare (13) | 1 | 1 | 1.00 | |
| Housing (14) | 4 | 3 | 0.75 | |
| Banking/Finance (15) | 1 | 1 | 1.00 | |
| **Defense (16)** | **17** | **8** | **0.47** | **Main weakness** |
| **Intl Affairs (19)** | **18** | **16** | **0.89** | |
| Gov Operations (20) | 14 | 13 | 0.93 | |
| Arts/Entertainment (23) | 2 | 1 | 0.50 | |
| State/Local Gov (24) | 3 | 1 | 0.33 | |
| Weather (26) | 2 | 2 | 1.00 | |
| Sports (29) | 3 | 3 | 1.00 | |

Defense recall (0.47) is the primary remaining weakness. The items the model miscodes are largely about U.S. diplomatic engagement with defense implications — genuinely ambiguous cases.

## What worked (levers ranked by impact)

### 1. Provider selection (+0.25 kappa)
Switching from Nebius to Nvidia-hosted endpoint was the single largest effect. Same model, same prompt, same temperature — but the Nvidia endpoint reliably produces reasoning traces and non-empty responses.

### 2. Targeted disambiguation guidance (+0.23 kappa on Nvidia, +0.17 on Nebius)
Six sentences of guidance covering: the foreign-events-default-to-19 rule, the Defense/International Affairs boundary, Government Operations scope, and a few specific conventions (school shootings, athletes' injuries). This is the same pattern seen in the Manifestos and BFRS tuning: short, convention-specific guidance outperforms longer instruction sets.

### 3. Output format clarity (+0.10 kappa, cycle 2→3)
Explicit "Respond with ONLY the numeric topic code" instruction plus a system prompt restructure that clearly separated the codebook, rules, and output format.

## What didn't work

| Lever | Effect | Why |
|-------|--------|-----|
| Verbose guidance (v4, 8+ sentences) | −0.03 kappa | Overspecification creates conflicts between rules |
| Shorter guidance (v5, 3 sentences) | −0.07 kappa | Missing key conventions (foreign events rule) |
| Minimal guidance (1 sentence) | −0.14 kappa vs v3 | Not enough information |
| Higher temperature | Not tested | Model already uses temp=0.6 per Nvidia recommendations |

## Full dataset evaluation

### Configuration

For the full run, the guidance was updated to v8 (adds Macroeconomics/Banking and Civil Rights/abortion disambiguations discovered in interim full-run analysis):

```
KEY CODING CONVENTIONS:
- Code 1 (Macroeconomics) includes stock market movements, economic growth, inflation, unemployment,
  recession, tax policy, and budget proposals. Stock market stories (Dow, NASDAQ, rallies, crashes) are
  1, not 15. Code 2 (Civil Rights) includes abortion rights and policy.
- Stories about foreign countries are coded 19 (International Affairs) unless about U.S. military
  operations (16) or U.S. trade policy (18).
- Code 16 (Defense) requires U.S. military, defense policy, or arms control as the primary focus.
  School shootings are 12, not 16.
- Code 20 (Government Operations) covers U.S. elections, campaigns, nominations, political scandals,
  and officials' personal matters when newsworthy due to their office.
- Code 12 (Law/Crime) covers criminal acts, courts, prisons. Political investigations are 20.
- Code 29 (Sports) covers athletes even when medical conditions are mentioned. Code 26 (Weather)
  covers heat waves and storms.
```

Model: paid endpoint with automatic fallback to Nvidia-hosted free for empty responses. Zero empty responses in practice with fallback enabled.

### Results (11,203 / 31,034 items — 36% of dataset, 15 of 28 topics)

Run was halted after 9.5 hours due to API rate throttling reducing throughput from ~1,600 items/hr to ~100 items/hr. The 11,203 items cover the first 15 CAP topics completely, providing a meaningful large-scale evaluation.

| Metric | Value |
|--------|-------|
| Weighted F1 | **0.666** |
| Cohen's kappa | **0.583** |
| Accuracy | 62.0% |
| Legal label rate | 99.9% |
| Empty responses | 0 |

Per-topic recall:

| Topic | N | Recall | Notes |
|-------|---|--------|-------|
| Immigration (9) | 320 | 0.79 | Best recall |
| Health (3) | 1,802 | 0.77 | Strong |
| Social Welfare (13) | 283 | 0.75 | Good |
| Education (6) | 921 | 0.73 | Good |
| Environment (7) | 339 | 0.70 | Good |
| Macroeconomics (1) | 964 | 0.69 | v8 guidance improved stock market coding |
| Energy (8) | 299 | 0.69 | Good |
| Law/Crime (12) | 2,094 | 0.62 | Many boundary cases |
| Transportation (10) | 685 | 0.60 | |
| Civil Rights (2) | 914 | 0.56 | Abortion → Health, racial issues → Law/Crime |
| Defense (16) | 453 | 0.53 | Defense↔Intl Affairs boundary |
| Housing (14) | 413 | 0.52 | Some coded as Social Welfare |
| Agriculture (4) | 183 | 0.38 | Food safety items coded as Health |
| Banking/Finance (15) | 1,253 | 0.38 | Corporate stories → Law/Crime, Macroeconomics |
| Labor (5) | 280 | 0.34 | Union/education boundary confusion |

### The sample-vs-full distribution problem

The 100-item sample (seed 42) had only 3 Macroeconomics items and 0 Agriculture items. At scale, Macroeconomics is the 8th largest category (964 items) and its dominant confusion (stock market → Banking/Finance) was invisible in the sample. This motivated the v8 guidance update adding the Macro/Banking disambiguation.

Similarly, Civil Rights (914 items at full scale) has complex confusions with Health (abortion), Law/Crime (racial violence), and International Affairs (human rights abroad) that weren't visible in 4 sample items.

**Lesson:** For 28-category classification, 100 items is insufficient for tuning guidance — it systematically underrepresents rarer categories and misses distribution-dependent confusions.

### Top confusion patterns at scale (11,203 items)

| True → Predicted | Count | Analysis |
|-----------------|-------|----------|
| Banking/Finance → Law/Crime | 220 | Corporate fraud, securities violations |
| Defense → Intl Affairs | 172 | Persistent boundary: U.S. military role |
| Law/Crime → Civil Rights | 121 | Racial profiling, police brutality |
| Macroeconomics → Gov Operations | 104 | Economic policy by politicians |
| Law/Crime → Social Welfare | 103 | Juvenile crime, family issues |
| Law/Crime → Intl Affairs | 101 | International crime, drug trafficking |
| Civil Rights → Law/Crime | 87 | Racial violence, discrimination cases |
| Law/Crime → Religion | 81 | Church abuse scandals |
| Health → Law/Crime | 79 | Drug crimes, medical malpractice |
| Labor → Education | 77 | Teacher unions, vocational training |

The largest confusion at scale is **Banking/Finance → Law/Crime** (220 items) — corporate fraud and securities violations are coded as Banking in the gold standard but the model sees the legal/criminal dimension. The Defense → Intl Affairs confusion (172) is the same boundary issue seen in the 100-item sample but amplified at scale.

Most confusions reflect genuine CAP codebook boundary cases where the coding convention prioritizes the policy domain (Banking) over the nature of the event (crime). The model systematically codes by surface content rather than the CAP's policy-purpose convention.

### Run details

Run started 2026-03-21 16:12 UTC. Initial throughput ~1,600 items/hr on paid endpoint with free fallback. After ~9 hours (at ~11K items), API rate throttling reduced throughput to ~100 items/hr. Run halted at 11,203 items (36% of 31,034). Zero empty responses, zero HTTP errors throughout.

The 11,203 items cover topics 1–16 (first 15 CAP major topics by code order), providing complete evaluation on categories including Macroeconomics, Civil Rights, Health, Agriculture, Labor, Education, Environment, Energy, Immigration, Transportation, Law/Crime, Social Welfare, Housing, Banking/Finance, and Defense. The remaining 13 topics (International Affairs through Other) were not reached.

Cache file: `cap_results/cache_nemotron_full_v8_full.jsonl` (append-only JSONL, one record per item with raw_answer and reasoning trace).

## Comparison with prior work

### CAP human reliability

The CAP training protocol requires coders to achieve 95% agreement on major topic codes and 75% on subtopic codes. Published agreement on the NYT dataset: ~85% on major topics. In kappa terms, for a 28-category scheme, 85% agreement corresponds to approximately kappa ≈ 0.84.

### Our results vs published baselines

| Method | kappa | N | Notes |
|--------|-------|---|-------|
| CAP trained human coders | ~0.84 (est.) | — | 85% agreement on major topics |
| **Nemotron + v3 guidance (100-item, Nvidia)** | **0.743** | 100 | Zero-shot, 6 sentences, Nvidia endpoint |
| Nemotron + v8 guidance (100-item, Nvidia) | 0.621 | 99 | Adds Macro/CivRights fixes |
| **Nemotron + v8 guidance (11K-item)** | **0.583** | **11,203** | **36% of full dataset, paid+free fallback** |
| Nemotron no guidance (Nvidia) | 0.514 | 100 | Zero-shot, no guidance |
| Trinity Large Preview | 0.413 | 100 | Different model, no guidance |
| Nemotron no guidance (Nebius) | 0.323 | 93 | Same model, worse provider |

The 100-item sample significantly overestimates performance (kappa 0.743 vs 0.583 at scale) because it underrepresents categories where the model struggles (Macroeconomics, Civil Rights, Agriculture, Labor, Banking/Finance). The 11K-item kappa of 0.583 is at the high end of "Moderate" on Landis & Koch — below the human standard of ~0.84 but representing genuine zero-shot classification capability on a 28-category scheme with minimal input text (title + short keyword summary).

For context, CAP subtopic coding achieves only 75% human agreement, and the major topics we evaluated include several that are genuinely difficult boundary cases (Macroeconomics vs Banking, Civil Rights vs Law/Crime, Health vs Agriculture).

## Cost

- 10 tuning cycles on 100-item samples: ~$0.50 (paid endpoint) + $0 (free)
- Full run (31K items, est.): ~$6–10
- Total: < $11

## Files

- `experiment_cap.py` — experiment runner with dual-endpoint support, auto-retry, and fallback
- `cap_guidance_v3.txt` — best guidance for 100-item sample (v3, 6 sentences)
- `cap_guidance_v8.txt` — best guidance for full dataset (v8, adds Macro/CivRights fixes)
- `cap_guidance_v{1,2,4,5,6_minimal,7}.txt` — other guidance versions tested
- `cap_results/` — all experiment caches (JSONL, one record per item with raw_answer + reasoning)
  - `cache_nemotron_v9_free_sample.jsonl` — best 100-item run (v3 + Nvidia free)
  - `cache_nemotron_full_v8_full.jsonl` — full-run cache (in progress)
  - `cache_nemotron_v{2..8}_sample.jsonl` — all tuning cycle caches
  - `cache_baseline_sample.jsonl` — Trinity baseline cache
- `cap_results/nemotron_v2_error_analysis.md` — detailed error analysis (52 errors, 6 failure modes)
- `cap_results/full_run_v8.log` — full-run progress log

## Conclusions

1. **Nemotron 3 Super 120B achieves kappa = 0.583 on 11,203 CAP items** (15 of 28 topics, paid+free fallback, v8 guidance). On a 100-item sample with the Nvidia endpoint, kappa = 0.743 (v3 guidance). The gap between sample and scale (0.743 vs 0.583) is driven by distribution-dependent confusions (Banking↔Law/Crime, Macro↔GovOps, Civil Rights↔Health) invisible in the small sample.

2. **Provider reliability matters more than prompt engineering.** The Nvidia-hosted endpoint produced kappa = 0.514 with no guidance; the Nebius endpoint produced kappa = 0.323 with the same prompt. The 0.19 kappa gap from endpoint choice exceeds the 0.23 kappa gain from guidance. This is a novel finding: the same model weights served by different providers produce very different results for classification tasks.

3. **Reasoning traces are critical.** Items with reasoning had 61% accuracy vs 44% without. The model needs to "think through" the codebook to get it right. The Nebius endpoint suppressed reasoning on ~35% of items, directly causing failures. For reasoning models, providers that truncate or suppress chain-of-thought will silently degrade classification quality.

4. **The same guidance principles transfer across tasks.** Short, convention-specific disambiguation notes (6 sentences) outperformed both longer and shorter alternatives, consistent with findings from the Manifestos and BFRS experiments. The specific disambiguations needed differ by dataset, but the principle of "brief convention notes, not general instructions" is robust.

5. **100-item samples are insufficient for 28-category classification.** The 100-item tuning set missed the Macroeconomics/Banking confusion entirely (3 Macro items in sample vs 964 in dataset). Full-scale evaluation exposed new failure modes that were invisible at tuning scale. For codebooks with 20+ categories, tuning samples should include at least 10 items per category.

6. **The ceiling is the codebook, not the model.** The top confusions at scale (Macroeconomics↔Gov Operations, Civil Rights↔Health, Health↔Agriculture) reflect genuine ambiguity in the CAP coding convention, where the same story can be legitimately coded under multiple topics depending on whether one emphasizes the policy purpose or the surface subject matter.


---

## status260413.md

# Status — 2026-04-13

Canonical state of the LLM-coding protocol paper. Supersedes prior scattered notes
where they conflict. Written after resolving three bookkeeping errors from a
working-directory summary produced by an explore agent (see "Corrections" below).

## Protocol state

Six-step protocol is crystallized and stable enough to draft. Four-failure-mode
taxonomy (granularity mismatch / keyword anchoring / default-bin overuse / genuine
ambiguity) holds across all datasets attempted so far. Reporting checklist is
stable. Section 3 is writable now.

## Experimental state

### Halterman pilot (derivation set)

Three datasets from Halterman & Keith (2025). Protocol was *derived* from this
pilot; these are not independent replications.

| Dataset | Model | Best result | Scope | Status |
|---|---|---|---|---|
| BFRS | GPT-5.4-mini + v5 guidance | κ ≈ 0.74 ± 0.03 | **100-item sample only** | Tuned; **full-dev not yet run** |
| CCC | GPT-5.4-mini zero-shot | F1 = 0.55 | 1,009 dev items | Diagnosed (keyword anchoring), no guidance experiment |
| Manifestos | GPT-5.4-mini | **κ = 0.564** [0.539, 0.592] | Full dev (1,732 items, 51 parent labels) | Done |
| Manifestos | OLMo 3.1 32B Think | κ = 0.509 | Full dev | Done |
| Manifestos | Nemotron-3-Nano-30B | κ = 0.482 [0.453, 0.509] | Full dev | Done |
| Manifestos | gpt-oss-20b (parent remap) | κ = 0.489 | Full dev | Done |

Human baseline (Mikhaylov, Laver & Benoit 2012) for Manifestos: median trained
coder κ = 0.43–0.54, best individual κ = 0.74, 0/29 coders at κ ≥ 0.80. BFRS and
CCC have no published human κ.

### Replication sweep (validation set)

Independent replications of published studies, applying the protocol as written.

| # | Dataset | Model | Result | Human baseline | Verdict |
|---|---|---|---|---|---|
| 1 | **CAP (Boydstun NYT, 28 topics)** | Nemotron 3 Super 120B + v8 guidance | **κ = 0.583, wF1 = 0.666** (11,203 items) | **≈ 0.84 (estimated)** | **Protocol works, falls short of human parity by ~0.26 κ** |

CAP 100-item tuning sample with v3 guidance: κ = 0.743. Full-scale with v8
guidance: κ = 0.583. **0.16 κ drop from sample to full dev** — far larger than
the 0.01–0.06 range observed in the Halterman pilot. Worth flagging as a
methods note: 100-item samples can substantially overstate full-dev performance
when the task has long-tailed category distributions.

CAP is the **first non-Halterman replication** and the **first case where LLM
does not reach median human reliability**. It is not a failure of the protocol
— the protocol correctly detects the shortfall and localizes the dominant
failure mode. It is a useful counterweight to the Manifestos human-parity
finding: supports the "protocol works" claim without inflating the "matches
humans" claim. The paper should foreground both.

Remaining sweep targets (0 of ~9 started): Gilardi et al. (2023), Törnberg
(2025), Muller & Proksch, POLIANNA, plus others from LITREVIEW.md. Priority
order and data-access check still TBD.

## Headline table for the paper (human-parity figure)

| Model | Manifestos κ | CI | Access tier |
|---|---:|---|---|
| GPT-5.4-mini | 0.564 | [0.539, 0.592] | proprietary |
| OLMo 3.1 32B Think | 0.509 | — (TBD) | open weights + open data |
| gpt-oss-20b (parent remap) | 0.489 | — (TBD) | open weights |
| Nemotron-3-Nano-30B | 0.482 | [0.453, 0.509] | open weights |
| Mikhaylov et al. (2012) median human | 0.43–0.54 | — | — |
| Mikhaylov et al. (2012) best human | 0.74 | — | — |
| κ ≥ 0.80 threshold | — | — | reached by 0/29 humans |

All four LLMs sit inside or above the median-human band on CMP. CIs on the
non-Nemotron models are a loose end worth closing before the preprint.

## What's writable now

1. **Section 3 (protocol).** Stable. Draft against Gilardi in parallel so the
   protocol gets tested as prose.
2. **Section 4 (Halterman pilot).** Stable on Manifestos. BFRS and CCC subsections
   need the full-dev BFRS run before the numbers go into prose.
3. **Section 5 / Results (replication sweep).** Do not draft yet. One datapoint
   (CAP) is not a sweep.
4. **Abstract.** Do not finalize until N ≥ 3 replications. Current skeleton
   (Ondřej's, 2026-04-13): problem → methodology → evidence from N replications,
   performance matching human coders stated numerically. Must accommodate CAP
   as an "LLM falls short but protocol detects it" case.

## Open tasks, priority order

1. **Full-dev BFRS with v5 guidance + bootstrap CI.** The 100-item sample gives
   κ ≈ 0.74 ± 0.03 but the pilot section cannot go into a draft without a
   full-dev number. `experiment_bfrs.py` hardcodes `SAMPLE_SIZE = 100` — needs
   a full-dev mode or a separate script. See task spec in conversation
   2026-04-13 (this file's sibling conversation).
2. **CIs on GPT-5.4-mini, OLMo, gpt-oss-20b Manifestos κ.** Bootstrap on existing
   caches — same procedure as Nemotron. Cheap.
3. **Gilardi replication, end-to-end.** First independent non-CAP replication.
   Priority target because (a) most-cited LLM-coding paper, (b) prompts + data
   public in PNAS SI, (c) different concept type (relevance/stance/frames) from
   Halterman or CAP. Verifies the protocol generalizes beyond topic-coding
   schemes.
4. **Section 3 drafting.** Interleave with #3.
5. Decide Gilardi vs. Törnberg vs. Muller & Proksch ordering for the rest of
   the sweep after #3 completes and the per-replication time cost is known.

Deliberately NOT on this list:
- CCC guidance experiment (diagnosed, no human baseline, low value for the paper)
- Abstract drafting (wait for N ≥ 3)
- Full-dev CIs on CAP (CAP is already at 11,203 items; bootstrap optional)

## Corrections from prior scattered notes

Three bookkeeping errors in a working-directory summary table, resolved:

| Claim in summary | Corrected | Source of error |
|---|---|---|
| BFRS done at 4,495 items, κ=0.765 | 100-item sample only; full-dev not yet run | Explore agent conflated dataset size with scored count |
| Manifestos GPT-5.4-mini wF1=0.485 | κ=0.564 (wF1=0.573) | Wrong row — 0.485 is gpt-oss-20b |
| CCC 649 items, 8 classes | 1,009 dev items, 8 classes | 649 is the PROTEST class count, not the dataset size |

## Loose ends not worth doing

- CCC guidance experiment. Diagnosed as keyword anchoring; no published human
  baseline to compare against; the diagnosis alone carries its weight in the
  paper as an in-the-wild example of failure-mode 2.
- Qwen3.5-35B-A3B-FP8 BFRS run. F1 = 0.164, collapsed to majority class.
  Mentioned once in 260316.md as a negative result about model selection.
  Not re-running.

## Key framing reminders (for future Claude context)

- The LLM is an Nth coder, gold is one coder's opinion. κ is symmetric; this
  framing is not a hedge.
- The contribution is **the protocol + the human-baseline ceiling finding**, not
  the replications. Replications are evidence.
- **CAP is a counterexample to naive "LLMs match humans everywhere" framing**
  and should be used deliberately as such.
- Open-weights models are foregrounded. OLMo 3.1 enables contamination audits;
  that's a methodological capability, not a rhetorical flourish.
- Model-selection ordering in Section 3 is by **reproducibility**, not
  performance: open-data > open-weights-downloadable > proprietary-with-pinned-version.
  Name the axis explicitly to avoid reader confusion with the κ ordering.
- Cohen's κ, not Fleiss, because the central claim is about placing one rater
  in a distribution of pairwise-vs-gold values. Fleiss collapses the distribution.
  Name this choice in Section 3.


---

## 260417.md

# Gilardi (2023) — protocol-compliant re-scoring

**Date:** 2026-04-17
**Target paper:** Gilardi, Alizadeh & Kubli (2023) "ChatGPT outperforms crowd-workers for text-annotation tasks" (PNAS).
**Model under validation:** `allenai/olmo-3.1-32b-instruct` via OpenRouter.
**Source cache:** `gilardi_results/cache_openrouter_*_full_v6.jsonl` (re-scored without new inference).
**Script:** `score_gilardi_protocol.py`; machine-readable output at `gilardi_protocol_scores.json`.
**Protocol:** paper.tex §3.

This supersedes `260319.md`, which reported accuracy against ChatGPT without
the held-out split, κ, CIs, worst-5 recall, or prompt sensitivity required by
the reporting checklist.

## TL;DR

| Task | κ | 95% CI | N_eval | Verdict |
|---|---:|---|---:|---|
| Topics (6 classes) | **0.741** | [0.700, 0.780] | 594 | Above trained-coder aggregate |
| Relevance (binary) | 0.597 | [0.564, 0.628] | 2,366 | In trained-coder band |
| Stance (3 classes) | 0.499 | [0.440, 0.555] | 773 | Below Gilardi's ChatGPT |
| Problem/Solution (3 classes) | 0.392 | [0.350, 0.434] | 1,074 | Weak |
| Frames II Congress (15 classes) | 0.355 | [0.327, 0.383] | 1,388 | Weak |
| Frames II Content Mod (15 classes) | **0.245** | [0.183, 0.308] | 294 | Failure-mode case |

OLMo beats Gilardi's ChatGPT-at-t=0.2 accuracy on 4/6 tasks (Relevance, Problem/Solution, Topics, Frames II CM) and trails on 2/6 (Stance, Frames II Congress) — but re-stated in κ against gold on a held-out eval set, the protocol picture is less flattering: two tasks at κ < 0.40 and the two Frames tasks dominated by default-bin over-prediction of POLITICAL and POLICY PRESCRIPTION.

## Configuration

- **Model:** `allenai/olmo-3.1-32b-instruct` (OpenRouter; exact revision pinned by the provider, OLMo 3 release family as of 2026-03).
- **Inference:** temperature 0.2 (0.6 for stance per the v7 decision); top_p 0.95; max_tokens 32768; ANSWER: suffix format.
- **Codebook:** original Gilardi SI codebook text, verbatim, as the system message. Addendum: `TASK_SPECIFIC_GUIDANCE` dict in `reproduce_gilardi.py` — four short per-task notes (frames: "avoid POLITICAL unless primarily political strategy"; problem/solution: "endorsing blocking/reporting is SOLUTION, not NEUTRAL"; stance: "prefer NEUTRAL when unsure"). Full addendum text archived in `reproduce_gilardi.py:323-346`.
- **Prompt format:** identical to Gilardi: `"Here's the tweet I picked, please label it as [task instruction]."`
- **Dev iterations:** 9 prompt versions (v1–v9) on a frozen 17-item-per-task tuning sample (seed 42), then one full run at v6_stable.
- **Held-out eval:** full dataset minus the 102 tuning indices. N_eval per task: 2,366 / 1,074 / 594 / 294 / 1,388 / 773. The tuning items are excluded from the reported κ.

## Results (held-out eval, Cohen's κ, 10k bootstrap percentile CIs)

Full numbers with worst-5 recall and top confusion pairs:

### Relevance (binary: relevant / irrelevant)

κ = **0.597** [0.564, 0.628], acc = 80.3%, wF1 = 0.799, macro F1 = 0.530.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| relevant | 0.64 | 1,084 |
| irrelevant | 0.94 | 1,282 |

Top confusion: `relevant → irrelevant` (389 items). The model is conservative about what counts as "about content moderation" — a granularity-mismatch failure (failure mode 1): the codebook includes adjacent tweets (e.g. flagging actions) that the model treats as insufficiently on-topic.

### Problem/Solution (problem / solution / neutral)

κ = **0.392** [0.350, 0.434], acc = 59.1%, wF1 = 0.604, macro F1 = 0.601.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| solution | 0.54 | 370 |
| problem | 0.56 | 373 |
| neutral | 0.68 | 331 |

Top confusions: `problem → neutral` (163), `solution → neutral` (130), `neutral → problem` (97). Classic default-bin overuse (failure mode 3): the model reaches for NEUTRAL when the tweet is terse or descriptive even though the Gilardi gold treats endorsement of moderation actions as SOLUTION. The v5_taskguide addendum targeted this and moved the small-sample number from 35% to 53%, but it did not survive full-scale: the underlying calibration toward NEUTRAL is strong.

### Topics (6 classes: SECTION 230, TRUMP BAN, TWITTER SUPPORT, PLATFORM POLICIES, COMPLAINTS, OTHER)

κ = **0.741** [0.700, 0.780], acc = 82.3%, wF1 = 0.850, macro F1 = 0.577.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| TWITTER SUPPORT | 0.33 | 6 |
| COMPLAINTS | 0.36 | 98 |
| PLATFORM POLICIES | 0.61 | 49 |
| TRUMP BAN | 0.92 | 156 |
| SECTION 230 | 0.98 | 285 |

Top confusion: `COMPLAINTS → OTHER` (38), `COMPLAINTS → PLATFORM POLICIES` (16). SECTION 230 and TRUMP BAN are near-perfect because they are keyword-anchored; COMPLAINTS is defined by function (a user griping at a platform) with no stable surface marker, so the model defaults to OTHER — failure mode 3 again, localized to one label.

### Frames II — Content Moderation (15-class policy frames)

κ = **0.245** [0.183, 0.308], acc = 43.9%, wF1 = 0.501, macro F1 = 0.149.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| OTHER | 0.00 | 4 |
| SECURITY AND DEFENSE | 0.00 | 4 |
| ECONOMY | 0.00 | 2 |
| EXTERNAL REGULATION AND REPUTATION | 0.00 | 1 |
| MORALITY | 0.25 | 4 |

Top confusions: `POLICY PRESCRIPTION AND EVALUATION → POLITICAL` (43), `POLICY PRESCRIPTION → LAW AND ORDER` (36), `POLICY PRESCRIPTION → CONSTITUTIONALITY` (14). The gold distribution is dominated by POLICY PRESCRIPTION (208/311); the model shreds that majority class across three other buckets. This is the weakest task in the replication and illustrates the combined presence of failure modes 1 (granularity — 15 labels with soft boundaries), 3 (default-bin overuse, POLITICAL), and 4 (genuine ambiguity between policy-prescription framing and political-strategy framing when the tweet is about a policy proposal by a politician).

### Frames II — Congress (15-class policy frames, different underlying corpus)

κ = **0.355** [0.327, 0.383], acc = 42.0%, wF1 = 0.430, macro F1 = 0.350.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| PUBLIC OPINION | 0.00 | 7 |
| OTHER | 0.15 | 172 |
| QUALITY OF LIFE | 0.21 | 33 |
| MORALITY | 0.26 | 92 |
| EXTERNAL REGULATION AND REPUTATION | 0.31 | 68 |

Top confusions: `POLICY PRESCRIPTION → POLITICAL` (76), `OTHER → POLITICAL` (36), `ECONOMY → POLICY PRESCRIPTION` (28). Same pattern as CM, larger N. The addendum's "avoid POLITICAL unless primarily political strategy" did not dislodge the bias on full-scale data.

### Stance (positive / neutral / negative, Section 230)

κ = **0.499** [0.440, 0.555], acc = 73.0%, wF1 = 0.731, macro F1 = 0.628.

Worst-5 recall:

| Label | Recall | Support |
|---|---:|---:|
| positive | 0.43 | 35 |
| negative | 0.73 | 324 |
| neutral | 0.76 | 414 |

Top confusions: `neutral → negative` (85), `negative → neutral` (78). Symmetric confusion on the neutral/negative boundary — the "slight criticism vs. descriptive reporting" distinction is genuinely hard. Positive is rare (4.5% prevalence) and the model under-predicts it.

## Prompt sensitivity

### Small-N pass (tuning ladder, N=17 per task)

Two prompt variants re-scored on the 17-item tuning sample per task; κ against gold and inter-variant κ:

| Task | κ (v6_stable) | κ (v2_avoid_generic) | inter-variant κ | N |
|---|---:|---:|---:|---:|
| Relevance | 0.876 | 0.876 | **1.000** | 17 |
| Topics | 0.749 | 0.828 | 0.746 | 17 |
| Stance | 0.482 | 0.482 | 0.761 | 17 |
| Problem/Solution | 0.405 | 0.064 | 0.514 | 17 |
| Frames II Congress | 0.407 | 0.209 | 0.443 | 17 |
| Frames II Content Mod | 0.220 | 0.209 | **0.303** | 17 |

Interpretation: on Relevance and Topics the prompt is interchangeable — substantive labels come out the same. On the two Frames tasks the inter-variant κ (0.30 / 0.44) is on the same order as κ against gold, which means the setup is under-identified — small changes to the addendum reshuffle the label decisions as much as gold does.

### Full-scale pass on the two Frames tasks (2026-04-17)

Variant A = v6_stable addendum (the one scored above).
Variant B = a substantively rewritten addendum at the same temperature, same inference parameters, emphasizing that POLICY PRESCRIPTION is the appropriate frame for tweets proposing/endorsing/evaluating content-moderation policy and that POLITICAL is reserved for partisan-strategy content. Full text of variant B is in `run_gilardi_variant_b.py`. All 1,716 cached calls in `cache_openrouter_frames_{contentmod,congress}_rewrite_v1.jsonl`.

| Task | κ_A | CI_A | κ_B | CI_B | inter-variant κ | CI | N_eval |
|---|---:|---|---:|---|---:|---|---:|
| Frames II Content Mod | **0.245** | [0.183, 0.308] | 0.106 | [0.039, 0.172] | **0.280** | [0.206, 0.352] | 294 |
| Frames II Congress | **0.355** | [0.327, 0.383] | 0.289 | [0.262, 0.316] | **0.454** | [0.423, 0.483] | 1,388 |

**The N=17 inter-variant κ estimates (0.303 / 0.443) were within CI of the full-scale values (0.280 / 0.454).** The tuning ladder's small-N prompt-sensitivity signal was load-bearing.

The rewrite made the Frames task *worse*, not better — κ dropped on both tasks (by 0.14 on content-mod and by 0.07 on congress), CIs do not overlap on content-mod. The rewrite tried to quench POLITICAL by explicitly routing POLICY-PRESCRIPTION content to its own label, but predictions show the intervention backfired on frames_congress (POLITICAL: 286 → 327) and only marginally helped on frames_contentmod (68 → 66); POLICY PRESCRIPTION predictions rose by ~34 on CM and ~76 on Congress, but the model now over-applies it to items that should be other frames, broadening the failure rather than narrowing it.

**Protocol reading:** the two prompts disagree with each other at κ ≈ 0.3–0.45, which is the same order of magnitude as their κ with gold. The setup is therefore genuinely under-identified for 15-class Frames schemes — *well-intentioned rewrites of the addendum are as likely to degrade performance as improve it*, and neither prompt can be trusted as "the" operationalization without stronger disambiguation (e.g., few-shot examples distinguishing POLITICAL from POLICY PRESCRIPTION). This is the paper's Section 3 sensitivity test surfacing a real under-identification problem; report it rather than hide it.

v6_stable = best tuned prompt (task-specific guidance + ANSWER suffix + t=0.2).
v2_avoid_generic = earlier variant with "avoid POLITICAL" guidance only, no problem/solution endorsement note, no stance-neutral tiebreaker.
rewrite_v1 = fresh rewrite of the Frames addendum (2026-04-17), substantively different wording, same intent.

## Human benchmark placement (Tier B)

The Gilardi dataverse releases aggregated gold labels only. The PNAS SI reports:

- Trained-coder (N=3) inter-annotator agreement: 79% average across tasks (percent agreement, not κ; no per-task breakdown).
- MTurk Master workers inter-annotator agreement: 56% average across tasks.
- ChatGPT (t=0.2) accuracy per task from Figure 1 (Gilardi table-range values; see 260319.md for exact numbers).

Per-coder labels are **not released**, so placement within a trained-coder κ distribution (Tier A in the protocol) is not possible. This replication is Tier B: OLMo is compared to the aggregate human statistic only, and the absence of a distribution is noted.

OLMo 3.1 32B Instruct vs Gilardi's published humans and ChatGPT (accuracy, for commensurability with Gilardi's Figure 1):

| Task | OLMo | ChatGPT t=0.2 | MTurk | Trained |
|---|---:|---:|---:|---:|
| Relevance | **80.3** | 70.2 | ~56 | ~79 |
| Problem/Solution | **59.1** | 57.0 | ~56 | ~79 |
| Topics | **82.3** | 61.8 | ~56 | ~79 |
| Frames II CM | **43.9** | 38.2 | ~56 | ~79 |
| Frames II Congress | 42.0 | **58.5** | ~56 | ~79 |
| Stance | 73.0 | **78.7** | ~56 | ~79 |

OLMo matches the trained-coder aggregate on Topics, approaches it on Relevance, and falls clearly below on the remaining four tasks — but Gilardi's 79% trained number is percent agreement between pairs of coders on a mixed-difficulty set, not κ vs. gold, so the comparison is not exactly like-for-like. The protocol treats this as a Tier B placement and does not make a parity claim.

## Protocol compliance audit

| Checklist item (paper.tex §3.3) | Status | Notes |
|---|---|---|
| Exact model identifier | ✓ | `allenai/olmo-3.1-32b-instruct` via OpenRouter |
| Inference parameters | ✓ | t=0.2 (0.6 stance), top_p=0.95, max_tokens=32768 |
| Codebook source + addendum | ✓ | Gilardi SI verbatim + 4-bullet addendum in `reproduce_gilardi.py` |
| Full prompt text archived | ✓ | `reproduce_gilardi.py` |
| ≥2 models spanning commercial + open-weights | ✗ | **Deviation.** OLMo Instruct only at full scale. OLMo Think has partial coverage but is same weight family. Commercial-frontier (GPT-5.4-mini or equivalent) not run. |
| κ + bootstrap 95% CI on held-out eval | ✓ | 10k percentile bootstrap; see table above |
| Per-category recall, worst 5 | ✓ | Per-task blocks above |
| Human benchmark: Tier A or B | ✓ (Tier B) | Per-coder labels not released by Gilardi |
| Prompt sensitivity: κ for ≥2 prompts + inter-variant κ | ✓ | Full-scale on Frames tasks (v6 vs rewrite_v1, N=294 and N=1,388); small-N on the other four. |
| Codebook addendum published | ✓ | `reproduce_gilardi.py:323-346` |
| Dev iteration count | ✓ | 9 (v1–v9) |
| Deviations justified | ✓ | This audit table |

**Deviations:**

1. **No commercial-frontier model.** The `≥2 models spanning commercial and open-weights` requirement is the hardest unmet item. Cost: one full GPT-5.4-mini run across the 6 tasks (~6,570 items). Justification for shipping the Tier-B-only OLMo number in the meantime: the protocol is primarily demonstrated on the open-weights side of the spec in this replication, and a second-model pass can be added without re-running OLMo. Track as a follow-up.
2. ~~Prompt sensitivity at N=17, not full eval.~~ **Resolved 2026-04-17:** run at full scale on the two Frames tasks (the weakest, lowest inter-variant κ in the small-N pass); results in the Prompt-Sensitivity section above. The other four tasks remain at N=17 small-N probes, which is proportionate given their inter-variant κ is ≥ 0.51.
3. **Tuning and evaluation on overlapping corpus.** We reserved the 102 tuning indices and report eval-set κ excluding them, but the full corpus was not pre-split. Future replications in this paper will split dev/eval before the first LLM call.

## What moved from `260319.md`

| Metric | Old report (accuracy) | New (κ, held-out eval) |
|---|---:|---|
| Relevance | 80.4% | κ = 0.597 [0.564, 0.628] |
| Problem/Solution | 58.8% | κ = 0.392 [0.350, 0.434] |
| Topics | 82.7% | κ = 0.741 [0.700, 0.780] |
| Frames II CM | 44.4% | κ = 0.245 [0.183, 0.308] |
| Frames II Congress | 42.1% | κ = 0.355 [0.327, 0.383] |
| Stance | 73.2% | κ = 0.499 [0.440, 0.555] |

Accuracy-to-κ drops are biggest on imbalanced tasks (Relevance: 0.80 → 0.60) because accuracy rewarded the majority-class bias. Topics stays strong (0.82 → 0.74) because the dominant labels are genuinely predicted well.

## Follow-ups for the paper

1. **Run GPT-5.4-mini (or equivalent commercial) on all 6 Gilardi tasks** at the v6 prompt. Unblocks the ≥2-models requirement.
2. ~~Run a second prompt variant at full scale on the two Frames tasks.~~ **Done 2026-04-17.** The full-scale inter-variant κ came in at 0.280 / 0.454; rewrite actually degraded κ by 0.07–0.14.
3. **Optional: consider Gemma 4 as a second open-weights model.** Appealing for breadth (different architecture family) but does not fill the commercial-frontier slot.
4. **Frames II weakness is a useful case study** for Section 4 of the paper — it's a genuinely hard multi-class scheme with soft boundaries where the LLM's default-bin overuse (POLITICAL) is textbook failure mode 3, and the prompt is under-identified (inter-variant κ ≈ gold κ). Worth writing up in prose, not just as a number.
5. **Few-shot disambiguation on Frames.** The natural next step after the rewrite failed: supply explicit contrasting examples of POLITICAL vs POLICY PRESCRIPTION on a Congress-style tweet. Test whether inter-variant κ rises toward the gold κ, i.e., whether the prompt becomes identified.


---

## 260418-mullerproksch.md

# Müller & Proksch (2024) — protocol-compliant replication

**Date:** 2026-04-18; frontier-overlay rerun **2026-05-17**.
**Target paper:** Müller & Proksch (2024) "Nostalgia in European Party Politics: A Text-Based Measurement Approach" (BJPS).
**Models under validation:**
- `allenai/olmo-3.1-32b-instruct` via OpenRouter (`temperature=0.2, top_p=0.95`)
- `gpt-5.4-mini-2026-03-17` via OpenAI Chat Completions (`temperature=0.2`)
- `gpt-5.5` via Codex ChatGPT-plan Responses backend (`/backend-api/codex/responses`; **reasoning_effort: default = medium** — the payload does not override `reasoning`, so GPT-5.5 runs at the Codex default of medium effort. Reasoning tokens are not captured in the cache; only the `output_text.delta` stream is).
**Source caches:** `mullerproksch_results/cache_*.jsonl`
**Scripts:** `reproduce_mullerproksch.py`; `score_mullerproksch_protocol.py` (machine-readable output at `mullerproksch_protocol_scores.json`).
**Codebook:** M&P SI §C.1 verbatim (fetched from Cambridge Core SI PDF) — archived at `mullerproksch_codebook_c1.txt`.
**Addendum (rewrite_v1):** `mullerproksch_addendum_rewrite_v1.txt`.
**Protocol:** `paper.tex` §3. Tier A placement on the binary task — first in the replication sweep.

## TL;DR

Binary (held-out N=1,160):

| Model | Prompt | κ | 95% CI |
|---|---|---:|---|
| GPT-5.4-mini | rewrite_v1 | **0.676** | [0.607, 0.740] |
| GPT-5.5 (medium effort) | rewrite_v1 | 0.657 | [0.588, 0.722] |
| GPT-5.5 (medium effort) | base | 0.603 | [0.522, 0.677] |
| GPT-5.4-mini | base | 0.582 | [0.508, 0.650] |
| OLMo 3.1 32B | rewrite_v1 | 0.407 | [0.313, 0.495] |
| OLMo 3.1 32B | base | 0.183 | [0.101, 0.263] |

**Frontier-model finding (2026-05-17):** GPT-5.5 at default reasoning_effort = medium **does not exceed GPT-5.4-mini** on this task under either prompt. The κ point estimates are within 0.02 of each other and the 95% CIs overlap heavily ([0.607, 0.740] vs [0.588, 0.722] under rewrite_v1). This is a negative result for the "frontier model wins" hypothesis on M&P binary; the protocol's verdict on the task is set by GPT-5.4-mini rewrite_v1 (parity over LOO crowd at the 75th-percentile coder), not by upgrading the model.

Sub-class (held-out N=124, 4 classes):

| Model | κ | 95% CI |
|---|---:|---|
| GPT-5.4-mini | **0.698** | [0.555, 0.823] |
| OLMo 3.1 32B | 0.538 | [0.392, 0.669] |

Tier A placement (binary) — **pooled per-coder leave-one-out** (MBIC-style apples-to-apples; computed 2026-05-17 via `binary_loo_distribution()` in `score_mullerproksch_protocol.py`):

| Comparator | κ | N |
|---|---:|---|
| Pooled coder vs LOO majority of other 3 | **0.634 [0.603, 0.663]** | 4,800 pairs (4 × 1,200) |
| Median per-coder κ vs LOO | 0.625 | per-coder |
| 75th-pct per-coder κ vs LOO | 0.650 | per-coder |
| Per-coder range (C01–C04) | [0.605, 0.687] | per-coder |
| **GPT-5.4-mini rewrite_v1** | **0.676** | 1,160 |
| GPT-5.4-mini base | 0.582 | 1,160 |
| OLMo 3.1 32B rewrite_v1 | 0.407 | 1,160 |
| OLMo 3.1 32B base | 0.183 | 1,160 |

- **GPT-5.4-mini rewrite_v1 (κ=0.676)** clears the pooled crowd LOO (0.634), clears the 75th-percentile coder (0.650), and sits just below the best individual coder (C02 = 0.687). Verdict: **parity over pooled crowd LOO, at the 75th-percentile coder**.
- GPT-5.4-mini base (0.582) sits below the pooled and just below the weakest coder (0.605); CIs overlap.
- OLMo 3.1 32B under either addendum is below the human floor.

Earlier numbers (per-coder-vs-gold, pairwise) are kept for context below but are not the headline: per-coder-vs-gold is inflated because each coder contributes to gold (LOO removes that), and Fleiss / pairwise collapse the distribution structure.

## Configuration

- **Models:** `allenai/olmo-3.1-32b-instruct`; `gpt-5.4-mini-2026-03-17`.
- **Inference:** temperature 0.2, top_p 0.95 (OLMo only), max_tokens 32768 (OLMo) / 2048 max_completion_tokens (GPT), ANSWER: suffix format.
- **Codebook source:** M&P SI §C.1 fetched from the Cambridge Core supplementary materials PDF. Not in the BJPS replication package (`W8VGJF`). Not in the PolNos package (`L198GI`) either, despite `polnos-data-description.pdf` suggesting otherwise — that package contains metadata and the nostalgia dictionary only.
- **System message = SI §C.1 codebook verbatim** + one-paragraph output-format instruction. For the binary task: "Is this sentence nostalgic?" + "ANSWER: nostalgic | not nostalgic". For the sub-class task: brief reminder that the sentence is already nostalgic and the task is sub-classification + "ANSWER: cultural | economic | both | neither".
- **Splits:** 40-item stratified tuning sample (20 nostalgic + 20 not, seed 42) carved out of the 1,200; held-out eval = 1,160 binary / 124 sub-class (after tie exclusion and tuning removal).
- **Prompt variants:** `base` = codebook-only. `rewrite_v1` = codebook + an explicit two-criterion addendum (past-reference AND positive framing) naming the codebook's trigger words (heritage, historic, tradition, roots, preservation) and declaring that routine-policy heritage references satisfy the test.
- **Dev iterations:** 1 full cycle (base → rewrite_v1). The base results were diagnostic enough (OLMo recall 12%) that one rewrite on the stated failure mode was sufficient; the rewrite was scored at full scale for prompt sensitivity.

## Results detail

### Binary, base prompt

OLMo 3.1 32B Instruct:
- κ = 0.183 [0.101, 0.263], acc = 89.6%, recall(nostalgic) = 0.12, recall(not) = 0.99.
- Top confusion: `nostalgic → not nostalgic` (115 items). Classic default-bin overuse.
- 17/20 tuning-set nostalgic items missed; every miss contained at least one codebook trigger (heritage / tradition / historic / preservation / continuity).

GPT-5.4-mini:
- κ = 0.582 [0.508, 0.650], acc = 90.2%, recall(nostalgic) = 0.76, recall(not) = 0.92.
- Top confusion: `not nostalgic → nostalgic` (83 items). Mild over-identification, the opposite of OLMo.

### Binary, rewrite_v1

OLMo 3.1 32B Instruct:
- κ = 0.407 [0.313, 0.495], acc = 91.2%, recall(nostalgic) = 0.31, recall(not) = 0.99.
- Recall of nostalgic nearly tripled (0.12 → 0.31), still well below human coders.

GPT-5.4-mini:
- κ = 0.676 [0.607, 0.740], acc = 93.0%, recall(nostalgic) = 0.78, recall(not) = 0.95.
- Both directions of confusion reduced (83 → 52 and 31 → 29).

### Sub-class (4 classes, conditional on gold-nostalgic)

Support: 110 cultural, 16 neither, 10 economic, 8 both.

OLMo:
- κ = 0.538, acc = 75.8%. Dominant confusion: `CULTURAL → NEITHER` (21 items). Misses cultural-heritage sentences as too generic.
- Perfect recall on ECONOMIC (9/9), 67% on BOTH (4/6), 80% on NEITHER (12/15), 73% on CULTURAL (69/94).

GPT-5.4-mini:
- κ = 0.698, acc = 87.1%. Balanced confusion: `NEITHER → CULTURAL` (4) and `CULTURAL → BOTH` (4).
- Perfect recall on BOTH (6/6), 91% CULTURAL (86/94), 89% ECONOMIC (8/9), 53% NEITHER (8/15) — NEITHER is the hardest, unsurprisingly since "nostalgic but about neither culture nor economy" is the residual bucket.

### Prompt sensitivity (full-scale, 1,160 items)

| Model | κ_base | κ_rewrite | inter-variant κ |
|---|---:|---:|---:|
| OLMo 3.1 32B | 0.183 | **0.407** | 0.575 |
| GPT-5.4-mini | 0.582 | **0.676** | 0.726 |
| GPT-5.5 (medium effort) | 0.603 | **0.657** | 0.666 |

For OLMo and GPT-5.4-mini, both prompts agree with each other at κ well above their agreement with gold, so the task is NOT under-identified in the Gilardi-Frames sense (where inter-variant κ ≈ κ-vs-gold). The rewrite is a *monotone improvement* on both models — bigger gain on the weaker model. For GPT-5.5, the inter-variant κ (0.666) is only slightly above κ_rewrite-vs-gold (0.657), meaning the addendum's effect on this frontier model is right at the noise floor of variant disagreement — consistent with the finding that the rewrite buys less for stronger models. This is the protocol checklist surfacing a design choice (how much to concretise the codebook trigger words), not a pathology.

## Tier A placement (binary)

**Headline (LOO, apples-to-apples)** — computed on the full 1,200-item coder file:

| Source | κ | N |
|---|---:|---|
| Pooled coder vs LOO majority of other 3 | **0.634 [0.603, 0.663]** | 4,800 pairs |
| Median per-coder κ vs LOO | 0.625 | per-coder |
| 75th-pct per-coder κ vs LOO | 0.650 | per-coder |
| Coder 01 vs LOO majority (C02, C03, C04) | 0.605 | 1,200 |
| Coder 02 vs LOO majority (C01, C03, C04) | 0.687 | 1,200 |
| Coder 03 vs LOO majority (C01, C02, C04) | 0.638 | 1,200 |
| Coder 04 vs LOO majority (C01, C02, C03) | 0.611 | 1,200 |
| **GPT-5.4-mini (rewrite_v1)** | **0.676** | 1,160 |
| **GPT-5.5 medium effort (rewrite_v1)** | **0.657** | 1,160 |
| GPT-5.5 medium effort (base) | 0.603 | 1,160 |
| GPT-5.4-mini (base) | 0.582 | 1,160 |
| OLMo 3.1 32B (rewrite_v1) | 0.407 | 1,160 |
| OLMo 3.1 32B (base) | 0.183 | 1,160 |

Reading (LOO):
- **GPT-5.4-mini rewrite_v1** clears the pooled crowd LOO (0.634), clears the 75th-percentile coder (0.650), and sits just below the best individual coder (C02 = 0.687). Verdict: **parity over pooled crowd LOO, at the 75th-percentile coder**.
- **GPT-5.4-mini base** (0.582) is below the pooled and below the weakest coder (0.605), but CIs overlap; "approaches the human floor."
- **OLMo 3.1 32B** under either addendum is below the human floor. Even after the rewrite (0.407), it's > 0.2 below the weakest coder. Not curable by prompt engineering alone; the protocol would recommend a stronger open-weights model or fine-tuning before any parity claim.
- The base-prompt OLMo (κ=0.18) remains the worked example for why the protocol insists on κ + minority-class recall rather than accuracy.

**Supplementary (older constructions, kept for context)** — these are *not* the headline because each is biased relative to the LOO comparator:

| Source | κ | What's biased |
|---|---:|---|
| Coder 01 vs gold | 0.623 | gold contains C01's own vote |
| Coder 02 vs gold | 0.728 | gold contains C02's own vote |
| Coder 03 vs gold | 0.711 | gold contains C03's own vote |
| Coder 04 vs gold | 0.751 | gold contains C04's own vote |
| Coder 01 vs Coder 02 | 0.625 | pairwise; collapses 3-rater majority structure |
| Coder 02 vs Coder 03 | 0.585 | as above |
| Coder 02 vs Coder 04 | 0.517 | as above |
| Coder 01 vs Coder 03 | 0.511 | as above |
| Coder 03 vs Coder 04 | 0.506 | as above |
| Coder 01 vs Coder 04 | 0.466 | as above |

The previous draft of this note used the per-coder-vs-gold and pairwise distributions as the placement comparator; both are now superseded by the LOO construction, which is the same statistic against the same target on the same task as the LLM κ.

## GPT-5.5 frontier-model overlay (2026-05-17)

Rerun on `gpt-5.5` via the Codex ChatGPT-plan Responses backend, same 1,160 held-out items, same base and rewrite_v1 prompts. **Reasoning effort: default (medium)** — the payload does not specify `reasoning.effort`, so GPT-5.5 picks the Codex default. The supported values (probed against the endpoint) are `none`, `low`, `medium`, `high`, `xhigh`; we use medium as a like-for-like comparator to the other frontier-overlay deployments in the paper (Gilardi Frames II GPT-5.5 was also at the codex default).

Caches:
- `mullerproksch_results/cache_codex_chatgpt_nostalgia_binary_base.jsonl`
- `mullerproksch_results/cache_codex_chatgpt_nostalgia_binary_rewrite_v1.jsonl`

Per-task numbers:

| Model | Prompt | κ | 95% CI | acc | recall(nost) | recall(not) |
|---|---|---:|---|---:|---:|---:|
| GPT-5.5 (medium) | base | 0.603 | [0.522, 0.677] | 93.1% | — | — |
| GPT-5.5 (medium) | rewrite_v1 | 0.657 | [0.588, 0.722] | 92.6% | 0.76 | 0.95 |
| (for comparison) GPT-5.4-mini | rewrite_v1 | 0.676 | [0.607, 0.740] | 93.0% | 0.78 | 0.95 |

Confusion structure for GPT-5.5 rewrite_v1: `not nostalgic → nostalgic` 55, `nostalgic → not nostalgic` 31. Near-identical to GPT-5.4-mini rewrite_v1 (52, 29). Same failure mode at slightly higher count; nothing diagnostically new.

**Verdict.** Both GPT-5.5 (medium) and GPT-5.4-mini rewrite_v1 land in the same band: above the pooled crowd LOO κ = 0.634, at the 75th-percentile coder κ = 0.650, below the best individual coder κ = 0.687 (C02). The CI overlap means the two models are statistically indistinguishable on this task. **The frontier model does not move the verdict.** This is reported as an honest negative result for the "upgrade-to-frontier wins" hypothesis on M&P binary; it does *not* undermine the overall parity claim, which is set by either model.

### Reasoning-effort sensitivity (GPT-5.5, base prompt, N=1,160)

| reasoning_effort | κ | 95% CI | acc | recall(nost) | recall(not) | top confusions |
|---|---:|---|---:|---:|---:|---|
| medium (codex default) | **0.603** | [0.522, 0.677] | 93.1% | — | — | — |
| none | 0.475 | [0.384, 0.560] | 91.7% | 0.39 | 0.98 | nost→not 80; not→nost 16 |

**Effort matters.** Stripping reasoning costs **Δκ = −0.128** (the CIs do not overlap). Recall on the minority class collapses from 0.76 → 0.39: GPT-5.5 without reasoning defaults to "not nostalgic" on borderline items, exactly the failure-mode-3 signature we see in OLMo's base run (recall=0.12). Accuracy stays high (91.7%) because the negative class dominates support; this is precisely the diagnostic the protocol's "report minority-class recall + κ, not just accuracy" requirement is designed to surface.

Implication for the headline: medium-effort reasoning is **necessary** for GPT-5.5 to clear the LOO baseline on this task. The earlier draft framing — that we are at a task-imposed ceiling — needs a refinement: we are at a ceiling *when reasoning is on at medium or higher*. With reasoning off, the model performs worse than GPT-5.4-mini base (κ=0.582), even though the underlying model is larger. We did not run high or xhigh; they would tell us whether the κ=0.603 ceiling is sharp or whether more reasoning closes the remaining gap to the best individual coder (0.687). Cheap to find out (one more run each, ~$3–5 of ChatGPT quota, ~10–15 min wallclock).

## Protocol compliance audit

| Checklist item (paper.tex §3.3) | Status | Notes |
|---|---|---|
| Exact model identifiers | ✓ | `allenai/olmo-3.1-32b-instruct`; `gpt-5.4-mini-2026-03-17` |
| Inference parameters | ✓ | t=0.2, top_p=0.95 (OLMo) |
| Codebook source + addendum | ✓ | SI §C.1 verbatim + output-format block; rewrite addendum archived |
| Full prompt text archived | ✓ | `reproduce_mullerproksch.py`, `mullerproksch_codebook_c1.txt`, `mullerproksch_addendum_rewrite_v1.txt` |
| ≥2 models spanning commercial + open-weights | ✓ | Both at full scale. Fixes the Gilardi-replication deviation. |
| κ + bootstrap 95% CI on held-out eval | ✓ | 10k percentile bootstrap |
| Per-category recall, worst 5 | ✓ | Per-task blocks above |
| Human benchmark: Tier A or B | ✓ (Tier A, binary) | Per-coder labels used; LOO comparator (4 × 1,200 = 4,800 pairs, pooled κ = 0.634 [0.603, 0.663]) is the apples-to-apples baseline. Sub-class is Tier B since sub-labels are conditional |
| Prompt sensitivity: κ for ≥2 prompts + inter-variant κ | ✓ | base vs rewrite_v1 at full scale on both models |
| Codebook addendum published | ✓ | `mullerproksch_addendum_rewrite_v1.txt` |
| Dev iteration count | ✓ | 1 (base → rewrite_v1) |
| Deviations justified | ✓ | This audit table + notes below |

### Deviations

1. **Sub-class is Tier B, not Tier A.** M&P coders only gave sub-labels when they marked a sentence nostalgic, so per-coder-vs-gold sub-class κ isn't computable on most items. Sub-class reporting is κ-vs-gold only.
2. **Sub-class uses a single prompt variant.** Given N=124 eval and GPT-5.4-mini already at κ=0.70, a second variant wouldn't resolve within CI. Advisory, not load-bearing.
3. **Codebook source — non-trivial hunt.** The M&P codebook is not in the BJPS replication package (`W8VGJF`) or the PolNos package (`L198GI`); it's only in the Cambridge Core supplementary PDF. Flagging as a discoverability friction for future replicators.
4. **Single dev iteration.** Unlike the Gilardi replication (9 rounds on a tuning ladder), the M&P base results were diagnostic enough (OLMo collapse to majority class, GPT near-human already) that one targeted rewrite was sufficient and scored at full scale.

## Follow-ups / open threads

1. **Few-shot disambiguation for OLMo.** The rewrite quenches half the under-identification; a handful of contrastive examples in-prompt would probably close most of the remaining gap. The 40-item tuning sample already contains 17 good positives for this.
2. **A third model for interpolation?** The 32B-to-frontier gap on binary (0.407 → 0.676 under rewrite_v1) invites a middle data-point — e.g., Gemma 3 27B or Qwen 3 Next 80B, or a larger OLMo family member — to understand whether this is a parameter-count thing or an open-vs-closed-training-data thing.
3. **Sub-class gold revisit.** The subclass task's Tier A problem is solvable with a modified aggregation: if we treat "gave no sub-label" as "NEITHER" for coders who flagged the sentence nostalgic, we'd get per-coder sub-labels on all 151 items. Check whether M&P actually do this (SI §C is the place to look).
4. **Cultural dominance.** 73% of sub-class gold is CULTURAL. This makes the 4-class κ almost entirely a "cultural vs everything" detector. Worth noting in the paper's discussion: the sub-class task is underpowered for ECONOMIC and BOTH.

## What landed where

- `paper.tex`: new appendix subsection `app:muller-proksch` (inserted between `app:gilardi` and `\section{Contamination in open-source models}`).
- `260418-mullerproksch.md`: this file.
- `mullerproksch_codebook_c1.txt`: M&P SI §C.1 verbatim.
- `mullerproksch_addendum_rewrite_v1.txt`: rewrite variant addendum text.
- `reproduce_mullerproksch.py` / `score_mullerproksch_protocol.py`: forked from Gilardi scripts.
- `mullerproksch_protocol_scores.json`: machine-readable protocol outputs.
- `mullerproksch_results/cache_*.jsonl`: 4 full-scale caches (2 models × 2 tags on binary), 2 sub-class caches.
- `mullerproksch2024_SI.pdf`: local copy of the BJPS SI pulled from Cambridge Core.


---

## TASK-260514.md

# TASK — 2026-05-14: GPT-5.5 escalation on Gilardi Frames II

## Purpose

Bring out the strongest available model on the hardest Gilardi replication case: the two Frames II tasks from Gilardi, Alizadeh & Kubli (2023). The current open-weights run with OLMo 3.1 32B is weak on these tasks, especially Frames II Content Moderation and Frames II Congress. Before treating these failures as evidence of codebook ambiguity or a low human/codebook ceiling, test whether they are simply model-capability failures.

The paper's main claim is not that LLMs always match humans. The main claim is that LLM-based political text coding should be validated as an additional coder against the relevant human reliability benchmark, and that the protocol tells us whether a given model-codebook setup is defensible. GPT-5.5 is the frontier-model stress test for that claim.

## Core question

When the open-weights model fails on high-granularity, soft-boundary frame classification, does GPT-5.5 recover human-level or near-human-level behavior?

More concretely:

- If GPT-5.5 substantially improves over OLMo on Gilardi Frames II, the weak result was at least partly model-capability-limited.
- If GPT-5.5 still fails, the issue is more likely the task/codebook/label geometry: many overlapping frame categories, terse tweets, and gold labels that depend on subtle coder conventions.
- If GPT-5.5 reaches or exceeds the trained-coder benchmark, the protocol has identified a defensible frontier-model setup for a task where open weights were insufficient.

## Why Gilardi Frames II first

Gilardi Frames II is the cleanest stress case already in hand.

- It is from a highly cited LLM-coding paper.
- The data and codebook are public enough to support replication.
- The label space is difficult: 15 policy-frame categories with soft semantic boundaries.
- The open-weights result is clearly weak rather than borderline.
- The failure mode is interpretable: OLMo over-predicts generic or low-commitment labels, especially `POLITICAL`, and splits gold `POLICY PRESCRIPTION AND EVALUATION` across `POLITICAL`, `LAW AND ORDER`, and `CONSTITUTIONALITY`.
- The case directly tests whether "the ceiling is the codebook" or whether a stronger model can actually internalize the frame distinctions.

## Target tasks

Primary:

- Gilardi Frames II — Content Moderation tweets.
- Gilardi Frames II — US Congress tweets.

Secondary, only if useful after the frame runs:

- Gilardi Problem/Solution, because OLMo also defaults too often to `NEUTRAL`.

Do not broaden immediately to CAP. CAP is important, but Frames II is the sharper diagnostic because the existing error pattern is already well understood.

## Current baseline to beat

From the protocol-compliant OLMo re-scoring in `260417.md`:

| Task | OLMo κ | 95% CI | Interpretation |
|---|---:|---|---|
| Frames II Content Moderation | 0.245 | [0.183, 0.308] | clear failure / weak |
| Frames II Congress | 0.355 | [0.327, 0.383] | weak |

For context, OLMo performed much better on easier Gilardi tasks:

| Task | OLMo κ |
|---|---:|
| Topics | 0.741 |
| Relevance | 0.597 |
| Stance | 0.499 |
| Problem/Solution | 0.392 |

The frontier-model escalation should focus on whether GPT-5.5 specifically fixes the frame-label boundary problem, not merely whether it is generally better.

## What to preserve from the existing protocol

This is not a free-form prompt engineering contest. The goal is a protocol-compliant validation of a model-codebook setup.

Preserve the spirit of the existing Gilardi replication:

- Treat the model as an additional coder.
- Use the published Gilardi frame codebook as the basis of the task.
- Use a small development set for addendum iteration and a held-out evaluation set for reported numbers.
- Exclude any development items from final reported evaluation.
- Report Cohen's κ against gold, not just accuracy.
- Report confidence intervals, worst categories, and dominant confusions.
- Archive the final model instructions and any codebook addendum.
- Be explicit about prompt sensitivity if meaningful rewrites are tried.

The codebook addendum may be adjusted, but it must remain a coder-training addendum rather than a hidden relabeling scheme. Its job is to clarify how to apply the published categories, especially in edge cases, not to invent new categories or optimize against the test set.

## What the addendum should try to clarify

The existing OLMo failure suggests several candidate clarifications:

- When `POLICY PRESCRIPTION AND EVALUATION` should dominate over `POLITICAL`.
- When a tweet about a politician, party, or lawmaker is still substantively about policy rather than political strategy.
- How to distinguish `POLICY PRESCRIPTION AND EVALUATION` from `LAW AND ORDER, CRIME AND JUSTICE`.
- How to distinguish `POLICY PRESCRIPTION AND EVALUATION` from `CONSTITUTIONALITY AND JURISPRUDENCE`.
- When `POLITICAL` is appropriate: primarily electoral strategy, partisan conflict, political positioning, or institutional power struggle, not merely because an elected official is mentioned.
- How to handle terse tweets that contain both a proposed action and a political actor.

The addendum should be written as practical coder guidance: short, direct, and decision-oriented.

## Interpreting possible outcomes

### Outcome A: GPT-5.5 makes only a small gain

If κ improves by less than about 0.05, do not over-invest. The likely interpretation is that Frames II is not mainly model-capability-limited. The paper can use this as evidence that the protocol detects codebook/task limits even with frontier models.

### Outcome B: GPT-5.5 makes a moderate gain

If κ improves by roughly 0.05-0.15, inspect the confusion matrix. The key question is whether the improvement is targeted at the known failure mode (`POLICY PRESCRIPTION` vs `POLITICAL`) or just noise. A moderate targeted gain is valuable evidence that frontier models help but do not fully solve soft-boundary frame coding.

### Outcome C: GPT-5.5 makes a large gain

If κ improves by more than about 0.15, this becomes a central result. The paper can distinguish open-weights-sufficient tasks from frontier-needed tasks. Full-scale evaluation is then worth doing if the first run was sampled.

### Outcome D: GPT-5.5 reaches the trained-coder benchmark

If GPT-5.5 reaches or exceeds the trained-coder benchmark on either Frames II task, the case becomes strong evidence for the protocol's practical value: an initially weak open-weights setup becomes defensible after frontier-model escalation and codebook-addendum refinement.

## Desired paper contribution from this task

This task should help the paper avoid a weak binary claim like "LLMs match humans" or "LLMs fail on frames." The better contribution is a three-way typology:

1. Open-weights models are sufficient for some schemes.
2. Frontier models are needed for some high-granularity or soft-boundary schemes.
3. Some schemes remain difficult even for frontier models, suggesting codebook ambiguity or low human ceiling.

Gilardi Frames II is the test case for distinguishing cases 2 and 3.

## Working principle

Do the minimum necessary frontier-model work to make the interpretation clear. The point is not to maximize a leaderboard number. The point is to learn whether the Gilardi Frames II failure is a model limitation, a prompt/addendum limitation, or a codebook/task limitation, and to make that distinction legible in the paper.
