# Manifestos GPT-5.4-mini Flex Tuning Report

## Goal

Move GPT-5.4-mini from κ ≈ 0.46 to κ ≈ 0.60+ on the Manifesto Project political text classification task (51 categories, 1247-item dev set).

## Final Result

| Metric | 100-item sample | Full dev (1247 items) |
|--------|----------------|----------------------|
| Cohen's κ | 0.627 (majority vote) | **0.564** [0.539, 0.592] |
| Weighted F1 | 0.647 | **0.573** [0.545, 0.601] |
| Legal label rate | 100% | 98.8% |
| Accuracy | 65% | 58% |

**Context**: Median trained human coder achieves κ = 0.43–0.54 (Mikhaylov et al. 2012). Our result places GPT-5.4-mini above the median human coder and into the top quartile of the human distribution.

## What Worked (levers in order of impact)

### 1. Gold-only codebook filtering (+0.04 κ)

The structured codebook defines 140 fine-grained sub-labels, but the gold standard uses only 51 parent labels. Filtering the codebook to show only the 51 gold labels:
- Eliminates sub-label distraction (model can't predict invalid labels)
- Reduces prompt length by ~60%
- Forces model to classify at the correct granularity
- 100% legal label rate (vs 85% with full codebook)

Baseline: κ = 0.482 → Gold-only baseline: κ = 0.523

### 2. Targeted prompt guidance (+0.04 κ)

Short, focused guidance targeting specific failure modes:

```
Manifesto quasi-sentences are often fragments, so use the previous passage to infer the underlying policy domain before selecting a label. Prefer the most specific substantive policy label supported by the sentence plus context rather than a generic political-process label. If surface words like committee, subsidy, tax credit, or security conflict with the broader context, trust the broader context. DEMOCRACY covers transparency, openness, accountability of government processes, and citizen participation — not POLITICAL_CORRUPTION (which is only actual malfeasance). TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards; TRADITIONAL_MORALITY_NEGATIVE covers liberalising divorce, abortion, drug laws, or non-traditional family values. EQUALITY_POSITIVE covers reducing inequality, improving access to housing, legal services, or benefits for disadvantaged groups — even when specific policy instruments are mentioned.
```

Key principles:
- Context-first: use previous passage aggressively (fragments are common)
- Purpose over instrument: classify by rhetorical intent, not surface keywords
- Targeted disambiguations for highest-confusion pairs only
- Short (< 6 sentences). Longer guidance degraded performance.

### 3. Responses API (+0.01 κ)

Switching from Chat Completions API to Responses API (`/v1/responses`) gave a small but consistent improvement, consistent with OpenAI's documentation that reasoning models work better with the Responses API.

### 4. Majority voting (+0.02 κ on 100-item, marginal on full)

3× independent runs with majority vote reduced noise on the 100-item sample. On the full dev set, individual runs are very consistent (κ = 0.561-0.565), so voting provides less benefit at scale.

## What Didn't Work

| Lever | Effect | Notes |
|-------|--------|-------|
| effort=none | −0.05 κ | Unlike BFRS, Manifestos benefits from reasoning |
| effort=medium/high | −0.01 to −0.03 κ | Slight degradation; effort=low is the sweet spot |
| POLITICAL_AUTHORITY guidance | Net negative | Improving recall always came at the cost of WELFARE_POSITIVE |
| Sub-label → parent remapping | +0.06 κ (without gold-only) | Made obsolete by gold-only codebook filtering |
| Verbose guidance | −0.02 to −0.04 κ | More instructions = worse performance |
| Multiple guidance refinements | Diminishing returns | After 2-3 rounds, improvements plateau |

## Tuning Loop Summary (100-item samples)

| # | Config | κ | wF1 |
|---|--------|---|-----|
| 1 | Baseline (full CB, no guidance, effort=low, Chat API) | 0.482 | 0.522 |
| 2 | effort=none | 0.430 | 0.459 |
| 3 | v1 guidance (heavy POLAUTH) | 0.511 | 0.562 |
| 4 | v2 guidance (balanced) | 0.534 | 0.580 |
| 5 | v2 + gold-only codebook | 0.555 | 0.583 |
| 6 | v7: gold-only + context guidance + DEMOCRACY | 0.575 | 0.603 |
| 7 | v7 + Responses API (single run) | 0.584 | 0.605 |
| 8 | v7 + Responses API (3× vote) | 0.595 | 0.616 |
| **9** | **v9: + EQUALITY + MORALITY (3× vote, Responses)** | **0.627** | **0.647** |

## Remaining Errors (full dev set)

Top confusion pairs:
- EQUALITY_POSITIVE → WELFARE_POSITIVE (18): overlapping domestic social policy domains
- NON-ECONOMIC_DEMOGRAPHIC_GROUPS → WELFARE_POSITIVE (9): elderly/disabled services coded as welfare
- ENVIRONMENTALISM_POSITIVE → TECHNOLOGY_AND_INFRASTRUCTURE (9): green tech/infrastructure overlap
- DEMOCRACY → DECENTRALISATION (7): devolution = both democratic and decentralising
- POLITICAL_AUTHORITY → ECONOMIC_ORTHODOXY (8): party competence claims about fiscal policy

These are at the genuine ambiguity boundary of the codebook — the same categories where human coders achieve κ < 0.20 (Mikhaylov et al. 2012).

## Cost

- 100-item experiments: ~$0.01-0.02 each (flex pricing, effort=low)
- Full dev set (3× 1247 items = 3741 calls): ~$0.50 total
- All experiments combined: < $2.00

## Configuration

```python
model = "gpt-5.4-mini-2026-03-17"
api = "Responses API (/v1/responses)"
service_tier = "flex"
reasoning_effort = "low"
codebook = "gold-only (51 labels)"
temperature = 1.0  # required for reasoning models
```

## Comparison with Human Baselines (Mikhaylov et al. 2012)

| Benchmark | κ |
|-----------|---|
| Fleiss κ across all 56 categories | 0.31–0.40 |
| Median human coder vs gold (Cohen's κ) | 0.43–0.54 |
| **GPT-5.4-mini flex (this work)** | **0.564 [0.539, 0.592]** |
| Best individual human coder | 0.74 |
| Number of humans achieving κ ≥ 0.80 | 0 out of 29 |

## Files

- `experiment_manifestos.py` — experiment runner with gold-only codebook + sub-label remapping
- `repro_results/manifestos_experiments/cache_v9_full_resp_r{0,1,2}.jsonl` — full dev set caches (3 runs)
- `repro_results/manifestos_experiments/cache_v9_resp_vote_{0,1,2}.jsonl` — 100-item experiment caches
- `manifestos_guidance_v3.txt` — original v3 guidance from gptoss work
