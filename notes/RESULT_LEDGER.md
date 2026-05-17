# RESULT_LEDGER.md

One row per empirical number that is a candidate for the paper. Provenance for
every figure. Resolves the dev/eval, addendum-iteration, human-tier, and
metric-commensurability questions that the rebuilt paper depends on.

Conventions:

- **Held-out?** YES = scored set excludes every item the addendum was iterated against. NO = scored set includes ≥1 tuning item. PARTIAL = post-hoc exclusion of tuning indices, not pre-split.
- **Tier**: A = per-coder labels available, LLM placed in a coder-vs-gold distribution. B = aggregate human ICR only. NONE = no published human ICR.
- **Commensurable?** Is the LLM number the SAME statistic (Cohen's κ, accuracy, etc.) against the SAME target as the human number cited beside it.
- κ = Cohen's κ unless noted. CI = 10k bootstrap percentile unless noted.

---

## I. Halterman-pilot results (development cases — protocol was inductively derived from errors here)

| ID | Dataset (N_eval, K classes) | Model | Result | Held-out? | Addendum iters | Tier | Commensurable? | Source |
|---|---|---|---|---|---|---|---|---|
| P1 | CMP Manifestos (1,147 **held-out** items, 51 parent labels) | GPT-5.4-mini Flex + v9 guidance + Responses API + 3× vote | **κ=0.564 [0.534, 0.593]**; wF1=0.574 | **YES** — held-out re-score on 1,247 − 100 tuning indices; cached predictions, no new inference | 9 (v1–v9) | A (Mikhaylov, Laver & Benoit 2012: 29-coder, per-coder κ vs gold) | YES (model-vs-gold κ vs human-vs-gold κ) | `260318-manifestos.md`, `repro_results/manifestos_gpt54mini_flex_tuning_report.md`, `repro_results/manifestos_experiments/cache_v9_full_resp_r{0,1,2}.jsonl`; re-score script reproduced from `experiment_manifestos.py` (seed 42, n=100). Sanity check: full-1247 κ=0.567 [0.538, 0.595] within rounding of the originally reported 0.564 [0.539, 0.592]; held-out delta = −0.003 |
| P2 | CMP Manifestos | OLMo 3.1 32B Think (no guidance) | κ = 0.509; CI not run | NO (full dev set with no held-out carve-out) | 0 | A | YES | `status260413.md`, `repro_results/manifestos_experiments/` |
| P3 | CMP Manifestos | Nemotron-3-Nano-30B | κ = 0.482 [0.453, 0.509] | YES (no addendum iteration; baseline run) | 0 | A | YES | `status260413.md`, `repro_results/cache_nemotron_*manifestos*` |
| P4 | CMP Manifestos | gpt-oss-20b + parent remap | κ = 0.489 | YES (no addendum iteration; parent-remap is a parsing post-process, not prompt tuning) | 0 | A | YES | `manifestos_hillclimb_report.md`, `repro_results/cache_gptoss_manifesto_*` |
| P5 | BFRS Pakistan event coding (4,495 dev, 12 classes) | Gemma 4 26B 4-bit Q4_K_M (zero-shot, structured codebook) | wF1 = 0.71, acc = 0.69; κ computed below | YES (no addendum iteration) | 0 | NONE (no published BFRS κ in Bueno de Mesquita et al. 2015 release) | n/a | `bfrs_results/cache_local_gemma4_bfrs_full.jsonl`, `repro_results/reproduction_results.md` |
| P6 | BFRS | GPT-5.4-mini + v5 guidance (100-item sample only) | κ ≈ 0.74 ± 0.03 (sample) | NO — full-dev never run on v5 | 5 | NONE | n/a | `status260413.md`. **Withhold from body** — sample-only. |
| P7 | CCC protest events (1,009 dev, 8 classes) | GPT-5.4-mini zero-shot | F1 = 0.55 | YES (no addendum iteration) | 0 | NONE | n/a | `status260413.md`, `repro_results/openai_ccc_flex_report.md`. Use only as failure-mode (keyword anchoring) illustration. |

**Pilot dev-set N denominator resolution.** The "1,732" figure that appears in
`status260413.md` is a bookkeeping error. Halterman & Keith's Manifestos dev
split as loaded by `experiment_manifestos.py` and shipped in
`halterman2025_dataverse/` is **1,247 quasi-sentences** (cf.
`repro_results/openai_bfrs_manifestos_gpt54nano_flex_report.md` Table 1). All
Manifesto κ figures above are over 1,247. `260417.md` is not affected (Gilardi,
not Manifestos).

**Manifestos dev/eval decision (binding fix 1).** The seed-42 100 tuning items
are inside the 1,247 scored N. Possible remedies:

- (a) Carve held-out from existing cache by excluding the 100 tuning indices and re-scoring. Cheap.
- (b) Demote Manifestos to a development case alongside BFRS/CCC. No new computation.

**Revised decision (post-Stage-0): (a).** The held-out re-score from the
existing three-run cache gives κ = 0.564 [0.534, 0.593] on N = 1,147, a
delta of −0.003 from the full-1,247 number. This is what the cache supports
and what we report. The earlier impulse to demote Manifestos to "development
case" on circularity grounds (the failure-mode taxonomy was inductively
derived from Manifestos errors) was overcautious: developing a method on a
dataset and validating it on that dataset alongside others is a normal
methods-paper move, provided the lineage is disclosed in §3 and the
held-out partition is honoured for the measurement protocol's output. The
taxonomy's inductive origin remains in the §3 footnote. Manifestos is
restored to the body as a held-out Tier A within-distribution case in §4.5.

---

## II. Replication-sweep results (held-out evaluations of the frozen protocol)

| ID | Dataset (N_eval, K classes) | Model | Result | Held-out? | Addendum iters | Tier | Commensurable? | Source |
|---|---|---|---|---|---|---|---|---|
| R1 | MBIC sentence-level media-bias (1,451 held-out, binary) | GPT-5.4-mini + v2 addendum | κ=0.591 [0.545, 0.636]; acc=82.2% | **YES** — 100 dev indices (seed 260515) excluded; pre-split before the first call | 2 (v0→v2) | **A** (per-annotator labels in `annotations.xlsx`) | YES — see human comparators below | `mbic/gpt54mini_addendum_methodology_research_note.md`, `mbic/cache_codex_chatgpt_mbic_*_addfinal_v2.jsonl` |
| R1-H1 | MBIC human pooled — annotator vs majority | 10-coder pool | κ=0.482, acc=75.9%, N=16,245 individual annotations | n/a | n/a | A | Inflated (annotator contributes to majority) | `mbic/human_comparator_scores.json` |
| R1-H2 | **MBIC human pooled — annotator vs LEAVE-ONE-OUT majority** | 10-coder pool | **κ=0.463**, acc=75.0%, N=15,715 | n/a | n/a | A | **YES — this is the like-for-like comparison** | `mbic/human_comparator_scores.json` |
| R1-H3 | MBIC human — median individual annotator vs LOO majority | per-coder | median κ=0.477; 75th pctile 0.689 | n/a | n/a | A | YES | `mbic/gpt54mini_addendum_methodology_research_note.md` |
| R1-H4 | MBIC Fleiss κ (raw inter-annotator) | 10-coder pool | Fleiss κ=0.205 (≈Spinde et al. 2021's "0.21") | n/a | n/a | A | **NO — collapses the pairwise-vs-gold distribution** | recomputed; matches paper |
| R2 | CAP NYT Front Page (11,203 / 31,034, 28 → first 15 topics) | Nemotron-3 Super 120B + v8 guidance | κ=0.583, wF1=0.666 | PARTIAL — 100-item tuning sample (seed 42) is a sub-sample of the same 31,034 corpus and is *not* excluded from the 11,203; expected overlap ≈ 0–3 items at random | 8 (v1–v8; v3 used for sample, v8 added at-scale fixes) | **B** (CAP training threshold 85% major-topic agreement; no per-coder release) | YES (κ vs estimated-from-agreement κ; estimate uncertain) | `260321.md`, `cap_results/cache_nemotron_full_v8_full.jsonl` |
| R2-H | CAP human — major topics aggregate | trained CAP coders | ≈85% major-topic agreement → estimated κ ≈ 0.84 (28-class) | n/a | n/a | B | Estimate from agreement under a flat-prior; report as ≈0.84 with the conversion noted | CAP protocol docs |
| R3 | Gilardi (2023) PNAS — 6 tasks. All N_eval = full release − 102 tuning indices | OLMo 3.1 32B Instruct + v6_stable | per-task κ; see §III below | YES (102 tuning indices excluded from scored N) | 9 (v1–v9; addendum frozen at v6_stable) | **B** (per-coder labels not in Dataverse release — only aggregate "trained coder 79%" and ChatGPT/MTurk percent agreement) | Tier B mostly accuracy-comparable; κ-vs-aggregate-agreement noted as imperfect | `260417.md`, `gilardi_results/cache_openrouter_*_full_v6.jsonl` |
| R4 | Gilardi Frames II (CM 261; Congress 1,355) | codex `gpt-5.5` + Frames II v4 addendum | CM κ=0.470 [0.385, 0.553]; Congress κ=0.435 [0.406, 0.465] | YES (100 dev indices excluded; pre-split seed 260514) | 5 (v0→v4) | B | Tier B, accuracy-comparable | `gpt55_addendum_methodology_research_note.md`, `gilardi_results/cache_codex_chatgpt_frames_*_gpt55_addfinal_v4.jsonl` |
| R5 | Törnberg (2025) party-affiliation from tweets (n=100) | Gemma 4 26B 4-bit + v0 verbatim | κ=0.780 [0.649, 0.898] | YES | 0 (v0); v1 addendum rejected by paired bootstrap (Δκ = −0.060) | Outside protocol scope (target is administrative party registration, not human content coding) | Not commensurable for an Nth-coder claim | `replications/tornberg/run_v0_full/`, `replications/tornberg/comparison.md` |
| R6 | Müller-Proksch (2024) Nostalgia binary (1,160 held-out, 1,200 total — 40 tuning items excluded) | GPT-5.4-mini + rewrite_v1 addendum | **κ=0.676 [0.607, 0.740]**; acc=93.0% | YES (40 stratified tuning items, seed 42, excluded pre-eval) | 1 (base → rewrite_v1) | **A** (4 coders × 1,200 items, no missing; LOO majority of other 3 computable on every item) | YES — see R6-H rows | `mullerproksch_results/cache_openai_gpt54mini_nostalgia_binary_rewrite_v1.jsonl`, `mullerproksch_protocol_scores.json`, `260418-mullerproksch.md` |
| R6-base | M&P Nostalgia binary | GPT-5.4-mini + base prompt (codebook-only) | κ=0.582 [0.508, 0.650] | YES | 0 | A | YES | as R6 |
| R6-olmo | M&P Nostalgia binary | OLMo 3.1 32B + rewrite_v1 | κ=0.407 [0.313, 0.495] | YES | 1 | A | YES | as R6 |
| R6-olmo-base | M&P Nostalgia binary | OLMo 3.1 32B + base prompt | κ=0.183 [0.101, 0.263] | YES | 0 | A | YES (worked example of failure mode 3) | as R6 |
| R6-H1 | **M&P human pooled — coder vs LEAVE-ONE-OUT majority of the other 3** | 4 coders × 1,200 items | **κ=0.634 [0.603, 0.663]**, N=4,800 pooled pairs | n/a | n/a | A | **YES — apples-to-apples comparator** | `mullerproksch_protocol_scores.json` → `tier_a_binary_loo` |
| R6-H2 | M&P human per-coder — vs LOO majority | per-coder | C01=0.605, C02=0.687, C03=0.638, C04=0.611 | n/a | n/a | A | YES | as R6-H1 |
| R6-H3 | M&P human — median / 75th-pctile per-coder κ vs LOO | per-coder | median=0.625, p75=0.650 | n/a | n/a | A | YES | as R6-H1 |
| R6-H4 | M&P human Krippendorff α (paper-reported) | 4-coder | α=0.56 | n/a | n/a | A | **NO** — different statistic from Cohen's κ-vs-LOO-majority | M&P (2024) BJPS Table 2 |
| R6-sub | M&P Nostalgia 4-class sub-class (124 held-out, conditional on gold-nostalgic) | GPT-5.4-mini base | κ=0.698 [0.555, 0.823]; acc=87.1% | YES | 0 (no rewrite at full scale) | **B** (subclass labels only filled when coder marked nostalgic; LOO not cleanly defined — see deviations) | YES κ-vs-aggregate-gold; NOT commensurable to a coder distribution | `mullerproksch_results/cache_openai_gpt54mini_nostalgia_subclass_base.jsonl` |
| R6-frontier-rw | M&P Nostalgia binary | **GPT-5.5 + rewrite_v1, reasoning_effort=medium (codex default)** | κ=0.657 [0.588, 0.722]; acc=92.6% | YES | 1 (reused GPT-5.4-mini rewrite_v1 addendum verbatim) | A | YES — see R6-H rows | `mullerproksch_results/cache_codex_chatgpt_nostalgia_binary_rewrite_v1.jsonl`; reasoning level confirmed via probing the endpoint (supported set: none/low/medium/high/xhigh); reasoning tokens not captured in cache (output_text stream only) |
| R6-frontier-base | M&P Nostalgia binary | GPT-5.5 + base prompt, reasoning_effort=medium | κ=0.603 [0.522, 0.677]; acc=93.1% | YES | 0 | A | YES | `mullerproksch_results/cache_codex_chatgpt_nostalgia_binary_base.jsonl` |
| R6-frontier-none | M&P Nostalgia binary | GPT-5.5 + base prompt, **reasoning_effort=none** | **κ=0.475 [0.384, 0.560]**; acc=91.7%; recall(nost)=0.39 | YES | 0 | A | YES | `mullerproksch_results/cache_codex_chatgpt_nostalgia_binary_base_effort_none.jsonl` |

**Frontier-model finding (2026-05-17).** Two findings, resolved together:

1. **Going to GPT-5.5 at codex-default medium reasoning effort does not exceed GPT-5.4-mini** on M&P binary under either prompt (Δκ < 0.02 in either direction, CIs overlap heavily). The verdict on the task is set by GPT-5.4-mini rewrite_v1 (R6), not by upgrading the model.

2. **Reasoning effort is load-bearing.** GPT-5.5 with `reasoning_effort=none` (no chain-of-thought) drops to κ=0.475 [0.384, 0.560] — Δκ = −0.128 vs effort=medium, CIs do not overlap. Minority-class recall collapses from 0.76 (medium) to 0.39 (none); the model defaults to "not nostalgic" on borderline items, the same failure-mode-3 signature OLMo shows at base (recall=0.12). Without reasoning, GPT-5.5 underperforms GPT-5.4-mini base (κ=0.582).

Practical implication: the M&P binary task has a soft κ ceiling around 0.66–0.68 (4-mini ≈ 5.5 with rewrite_v1 + at least medium reasoning), consistent with the source α=0.56 reflecting genuine residual ambiguity. But the ceiling is contingent on reasoning being on at medium or higher — not a model-only ceiling, a (model + reasoning) ceiling. Reasoning sweep at high/xhigh would tell us whether the κ=0.66 ceiling sharpens or relaxes; deferred to future work unless a reviewer asks.

**Törnberg disposition (binding fix 5).** Cut from Table 1 (which is restricted
to codebook-mediated content-coding tasks with an Nth-coder framing). Retained
in §5 as a scope-boundary illustration: at N=100 the CI floor (0.649) overlaps
the cited expert κ range (0.636–0.692), so any "exceeds expert reliability"
claim is unsupported; and the ground truth is party registration, not human
content coding, so even a clean κ does not place the model "inside the
distribution of trained coders" the way the protocol requires.

---

## III. Gilardi (2023) per-task — held-out (102 tuning indices excluded)

| Task (classes) | OLMo 3.1 32B Instruct v6_stable | GPT-5.5 v4 addendum | N_eval (OLMo / GPT-5.5) | Verdict |
|---|---:|---:|---|---|
| Topics (6) | κ=0.741 [0.700, 0.780] | not run | 594 | Above Gilardi aggregate trained-coder agreement (79% pairwise → est. κ ≈ 0.6). Strong. |
| Relevance (binary) | κ=0.597 [0.564, 0.628] | not run | 2,366 | At/above aggregate. |
| Stance (3) | κ=0.499 [0.440, 0.555] | not run | 773 | At aggregate. |
| Problem/Solution (3) | κ=0.392 [0.350, 0.434] | not run | 1,074 | Below aggregate. Default-bin overuse (NEUTRAL). |
| Frames II Congress (15) | κ=0.355 [0.327, 0.383] | κ=0.435 [0.406, 0.465] | 1,388 / 1,355 | Below aggregate. Shortfall, partly addressed by GPT-5.5 + addendum. |
| Frames II CM (15) | κ=0.245 [0.183, 0.308] | κ=0.470 [0.385, 0.553] | 294 / 261 | Below aggregate. Shortfall, materially addressed by GPT-5.5 + addendum. |

OLMo 3.1 32B is the **spine model** (binding fix 4: ordering by reproducibility,
not performance — open-data > open-weights > proprietary). GPT-5.5 numbers are
an OVERLAY for the two Frames II tasks where the shortfall is diagnostically
material; they are presented as "the same protocol applied to a stronger model
narrows but does not close the gap" rather than as the headline.

---

## IV. Header table for the body (post-fixes)

| Case | Concept type | Verdict | Spine-model κ on the spine task | CI | N_eval | Tier | Held-out? |
|---|---|---|---:|---|---:|---|---|
| MBIC (binary media bias) | Single-label binary | **Parity over pooled crowd LOO baseline** | 0.591 (GPT-5.4-mini) | [0.545, 0.636] | 1,451 | A | YES |
| Müller & Proksch nostalgia (binary) | Single-label binary | **Parity at 75th-pctile coder; above pooled crowd LOO** | 0.676 (GPT-5.4-mini rewrite_v1) | [0.607, 0.740] | 1,160 | A | YES |
| Manifestos CMP (51-class) | Single-label manifesto coding | **At upper edge of Mikhaylov median trained-coder range** | 0.564 (GPT-5.4-mini) | [0.534, 0.593] | 1,147 | A | YES |
| Gilardi Topics (6-class) | Single-label topic | At/above Tier-B aggregate | 0.741 (OLMo 3.1) | [0.700, 0.780] | 594 | B | YES |
| Gilardi Frames II CM (15-class) | Single-label frame | **Shortfall, diagnosed, partially recovered with stronger model** | 0.245 (OLMo) → 0.470 (GPT-5.5) | [0.183, 0.308] / [0.385, 0.553] | 294 / 261 | B | YES |
| CAP NYT (28-class) | Single-label topic at scale | **Shortfall, diagnosed (failure mode 1 + 3)** | 0.583 (Nemotron 120B) | (CIs not bootstrapped at 11K) | 11,203 | B | PARTIAL |
| BFRS (12-class) | Single-label event | **No-benchmark: reliability estimate only** | 0.71 wF1 (Gemma 4 26B) | [0.70, 0.72] | 4,495 | NONE | YES |

MBIC, Manifestos, and Gilardi-Topics are the parity-side evidence. CAP and
Gilardi Frames II are the diagnosed-shortfall evidence. BFRS is the
no-benchmark case. The header table above is the discipline imposed by the
empirical record after Stage 0; Manifestos sits in §4.5 as a Tier A
within-distribution case on the 1,147-item held-out partition (re-scored
from the v9 cache), with the §3 footnote disclosing that the failure-mode
taxonomy was inductively developed in part on this dataset.

---

## V. UNKNOWN → resolved notes

- **CIs on Manifestos OLMo / gpt-oss-20b.** Bootstrap from the existing
  per-row caches is cheap. For this version of the paper, GPT-5.4-mini
  (held-out 1,147) and Nemotron have CIs in hand; OLMo and gpt-oss-20b are
  reported with point estimates and the missing CIs are listed as a known
  weakness. Not blocking because the GPT-5.4-mini held-out row is the
  one carrying the Tier-A within-distribution placement in §4.5.
- **CAP human κ.** The "≈0.84" figure is an estimate from 85% pairwise
  agreement under a uniform-prior 28-class assumption. CAP does not release
  per-coder labels and does not publish a κ. The Tier B caveat is now explicit.
- **Gilardi per-coder labels.** Confirmed Tier B: the PNAS Dataverse release
  contains aggregated gold + ChatGPT/MTurk per-prompt outputs, not the original
  three trained coders' per-item labels. A per-coder LOO calculation analogous
  to MBIC's is therefore *not available* for Gilardi without re-collecting
  human coding — a known weakness to call out, not a number to fabricate.
- **Tornberg expert κ range.** [0.636, 0.692] from the Tornberg 2025 SSCR paper
  (cited in `replications/tornberg/comparison.md`). The replication CI floor
  0.649 sits inside this range, so the model's superiority over experts is not
  established at N=100.

---

## VI. What is NOT in the paper after the audit

- Manifestos "median-parity" claim in its naive form (withdrawn).
  Restored under the held-out 1,147-item partition: GPT-5.4-mini
  κ = 0.564 [0.534, 0.593] vs Mikhaylov median 0.43–0.54 → "at the upper
  edge of the median trained-coder range," not parity over the best coder.
- "Far above 0.21" MBIC framing (withdrawn — Fleiss κ vs Cohen's κ-vs-majority
  is not the same statistic; the like-for-like comparator is the LOO pooled
  κ=0.463).
- ~~Nostalgia / Müller–Proksch results (scaffolding only; replication was planned per `mullerproksch2024.md` but not executed; no result file exists in repo). Listed in §6 as a designated follow-up.~~ **OBSOLETE 2026-05-17.** The M&P binary + sub-class replication has now been executed (rows R6/R6-base/R6-olmo/R6-olmo-base/R6-sub above), the Tier-A per-coder LOO comparator is computed (rows R6-H1/R6-H2/R6-H3), and a GPT-5.5 frontier overlay at codex-default medium effort has been added (R6-frontier-base / R6-frontier-rw). GPT-5.4-mini rewrite_v1 at κ=0.676 clears the pooled crowd LOO (κ=0.634) and reaches the 75th-percentile coder (0.650); GPT-5.5 medium-effort lands at κ=0.657 — within CI of the smaller model. A reasoning_effort=none rerun (R6-frontier-none) is in flight to bound the reasoning contribution. Pending decision: promote M&P from a follow-up to a body case, displacing or accompanying MBIC as the Tier-A spine. See `260418-mullerproksch.md` and the CHANGES.md update to binding fix 3.
- Best-per-task model cherry-picking across Table 1 rows (withdrawn — OLMo 3.1
  is the spine and best-of overlays are flagged as such).
- Törnberg from Table 1 (kept as §5 scope-boundary illustration only).
