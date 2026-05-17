# CHANGES.md

Every judgment call made while rebuilding `paper.tex` from the ~50/50
protocol/empirical-sweep draft into a protocol-paper. Per the brief: what
changed, why, and what we would have done with more compute. Decisions are
keyed to the five binding fixes and to the reviewer-anticipation list in the
rebuild prompt.

---

## Stage 0 audit — provenance ledger

Wrote `RESULT_LEDGER.md` with one row per candidate empirical number,
columns for dev/eval status, addendum iterations, tier, and metric
commensurability. Used the ledger to drive every downstream cut.

- Resolved the **N=1247 vs 1732 Manifestos denominator** discrepancy. The
  1,732 figure in `status260413.md` is a bookkeeping error; the Halterman &
  Keith Manifestos dev split (per `experiment_manifestos.py` and
  `repro_results/openai_bfrs_manifestos_gpt54nano_flex_report.md`) is 1,247.
  All Manifesto κ values are over 1,247.
- Resolved the Gilardi held-out construction: the 102 tuning indices
  (17/task × 6) were post-hoc excluded from the scored N rather than
  pre-split. Flagged as a deviation in the Gilardi case section rather than
  re-running. With more compute we would re-split before the v1 call and
  re-score from existing caches; the cache structure (per-item with
  raw_answer) makes this trivial except for the iterated dev pool.

---

## Binding fix 1 — Manifestos dev/eval

**What we did:** Option (a). Re-scored the GPT-5.4-mini v9 cache excluding
the 100 seed-42 tuning indices. Held-out result on N = 1,147 items:
**κ = 0.564 [0.534, 0.593]**, virtually identical to the full-set
κ = 0.567 (Δ = −0.003). Manifestos is restored to the body as a
Tier A within-distribution case (§4.5). The §3 footnote disclosing the
failure-mode taxonomy's inductive origin (BFRS, CCC, Manifestos) remains.

**Why we changed our mind:** The first version of this file demoted
Manifestos to a "development case" partly on a procedural ground (tuning
items inside the scored N) and partly on a circularity ground (the
failure-mode taxonomy was developed by reading Manifestos errors). The
procedural ground is recoverable from the cache — and was recovered: see
the re-score script reproduced in `RESULT_LEDGER.md`. The circularity
ground was overcautious. Developing a method on a dataset and validating
it on that dataset alongside others is a normal methods-paper move;
Halterman & Keith do exactly this with their three pilot sets, and
several PA / BJPS methods papers follow the same pattern. What the
protocol requires is (i) honest disclosure of the lineage and (ii) a
held-out partition for the measurement protocol's output. Both are now
in place: the lineage in the §3 footnote, the held-out partition in §4.5.

**What the re-score involved.** Loaded the three existing v9 caches
(`cache_v9_full_resp_r{0,1,2}.jsonl`); reproduced the seed-42 100-item
tuning sample from `experiment_manifestos.py`; majority-voted predictions
across the three runs; excluded the 100 tuning indices; computed Cohen's
κ and a 10k-resample percentile bootstrap CI on the remaining 1,147 items.
No new inference. Sanity-check on the full 1,247 reproduced the originally
reported κ = 0.564 [0.539, 0.592] to within rounding (we got 0.567
[0.538, 0.595]; the small discrepancy is a different bootstrap seed plus
parsing-edge cases in the majority-vote step).

**What we would still do with more compute:** Compute bootstrap CIs for
the OLMo 3.1 32B Think and gpt-oss-20b Manifestos rows. The numerator
is in the cache and the work is one script away; we deferred it because
those three rows are baseline (no addendum iteration) and already
held-out on the full 1,247.

---

## Binding fix 2 — MBIC metric commensurability

**What we did:** Replaced the "model far above Fleiss κ = 0.21" framing with
the leave-one-out construction:

- LLM GPT-5.4-mini + v2 held-out κ = 0.591 [0.545, 0.636] (N = 1,451).
- Human pooled annotator-vs-LOO-majority κ = 0.463 (N = 15,715 individual
  annotations).
- Median per-annotator LOO-vs-majority κ = 0.477; 75th-percentile = 0.689.
- Fleiss κ = 0.205 is reported in §4.1 but explicitly *not* the
  parity comparator, because it collapses the pairwise-vs-gold distribution
  the protocol's claim depends on.

**Why:** Model-vs-majority Cohen's κ against multi-coder Fleiss κ is not
the same statistic. The like-for-like comparator is the pooled
annotator-vs-LOO-majority Cohen's κ on the same per-annotator labels. This
was already computed in
`mbic/gpt54mini_addendum_methodology_research_note.md`; we promoted it to
the body and demoted the Fleiss comparison.

**What we would have done with more compute:** Bootstrap the per-annotator
κ_h^LOO distribution and report a proper 95% interval rather than a 25/50/75
sketch. The per-annotator support is small (median ≈ 20 annotations per
worker), so the per-coder κ is noisy; the pooled κ = 0.463 is the load-
bearing number, and that is well-determined.

---

## Binding fix 3 — Tier A Nostalgia leave-one-out

**What we did:** Cut the Nostalgia / Müller-Proksch case from the body
entirely. It appears in §6 as the designated highest-priority follow-up
("the cleanest remaining Tier A target — releases per-coder labels for
1,200 four-coder sentences").

**Why:** The replication was not executed. `mullerproksch2024.md` is a
scaffolding plan, not a results file. There is no Nostalgia cache in
`repro_results/`. Per the project memory ("Identified as strong Tier A
candidate ... Claude Code scaffolding prompt written and finalized"), the
replication was scaffolded but not run. The clean MBIC case fills the Tier
A slot in the body; Nostalgia is the natural next move and is named as such.

**What we would have done with more compute:** Run the Müller-Proksch
scaffolding end-to-end as the body's Tier A case. ~$5 in API costs at our
observed Manifestos throughput; ~6 hours of replication and per-coder LOO
computation; the result would replace MBIC as the body's Tier A row
(MBIC is media bias, which is political-adjacent rather than core political
content coding) and MBIC would move to the appendix.

**Update 2026-05-17 — done, body promotion pending.** Both halves of "with
more compute" have happened:

1. **Replication executed.** Binary + sub-class on OLMo 3.1 32B and
   GPT-5.4-mini, base + rewrite_v1 addendum, full-scale. See
   `260418-mullerproksch.md` and `mullerproksch_protocol_scores.json`. Held-out
   N = 1,160 binary / 124 sub-class.
2. **Per-coder LOO computed.** Pooled κ = 0.634 [0.603, 0.663] on 4 × 1,200 =
   4,800 (coder, LOO-majority-of-other-3) pairs; median per-coder κ = 0.625;
   75th-pctile = 0.650; per-coder range [0.605, 0.687]. Added to
   `score_mullerproksch_protocol.py::binary_loo_distribution()`.

GPT-5.4-mini rewrite_v1 at κ = 0.676 [0.607, 0.740] **clears the pooled crowd
LOO (0.634)** and **reaches the 75th-percentile coder (0.650)**, sitting just
below the best individual coder (C02 = 0.687).

**Decision resolved — option (a): promote and accompany.** Müller-Proksch
is now §4.2 in `paper.tex` (between MBIC and Gilardi), and Table 1 carries
both MBIC and M&P as Tier A binary rows. Reason for picking (a) over (b):
the two cases live in opposite reliability regimes (MBIC's original
Fleiss κ = 0.21 is a low-agreement task; M&P's Krippendorff α = 0.56 is
a mid-agreement task). The protocol producing a clean LOO-based parity
verdict in both regimes is stronger evidence than either case alone, and
the §4.2 paragraph "Pair with MBIC" makes that comparison explicit.
MBIC stays as §4.1 because its low-ICR worked example is pedagogically
valuable (it is also the §3.7 worked example for the protocol's six
steps).

**Frontier-model overlay added 2026-05-17.** GPT-5.5 via the Codex
ChatGPT-plan Responses backend (`/backend-api/codex/responses`) was run on
the same 1,160 held-out items, base + rewrite_v1, at the codex default
**reasoning_effort = medium** (the supported set on this model is
`none/low/medium/high/xhigh`, confirmed by probing the endpoint). Results:

- base κ = 0.603 [0.522, 0.677]
- rewrite_v1 κ = 0.657 [0.588, 0.722]

These land **within CI of GPT-5.4-mini** under either prompt (Δκ < 0.02 in
both directions). The frontier model does *not* meaningfully beat the
smaller commercial-API model on this task. Reported in §4.2 / Table 1 as
a "frontier overlay" row, not as the headline — analogous to how Frames II
GPT-5.5 is reported. The honest framing is: **M&P binary κ is bounded at
~0.66–0.68 from both 4-mini and 5.5 with the codebook addendum**, which
suggests we are approaching a task-imposed ceiling (genuine residual
ambiguity in M&P's binary nostalgia annotation, consistent with the
α = 0.56 source statistic) rather than a model-capability ceiling.

**Reasoning_effort=none result (2026-05-17).** GPT-5.5 base prompt with
`reasoning: {"effort": "none"}`: **κ = 0.475 [0.384, 0.560]**, accuracy
91.7%, recall(nostalgic) = 0.39, recall(not nostalgic) = 0.98. Confusion
matrix is highly asymmetric — 80 `nostalgic → not nostalgic`, 16
`not → nostalgic` — the classic failure-mode-3 default-bin underuse of
the minority class.

**Δκ vs effort=medium = −0.128.** The CIs do not overlap. Reasoning is
*load-bearing* on M&P binary: without it, GPT-5.5 collapses to a recall
profile that looks like OLMo at base (recall=0.12) rather than like
GPT-5.4-mini at base (recall=0.76). So the earlier framing that we were
near a task-imposed ceiling needs a refinement: we are near a ceiling
**only when reasoning is on at medium or higher**. The 0.66–0.68 band is
a `(model + reasoning)` ceiling, not a model-only ceiling.

A high / xhigh effort sweep was *not* run; it would tell us whether the
ceiling sharpens or relaxes, and is cheap to add (≈$3–5 of ChatGPT quota
each, ~10–15 min wallclock). Deferred unless a reviewer asks.

Reporting consequence for the body: the §4.2 paragraph noting GPT-5.5 is
"within CI of GPT-5.4-mini" should mention in a footnote that this
equivalence is contingent on reasoning being on at the codex default
(medium); stripping reasoning is a Δκ = −0.128 hit. We do this rather
than burying the reasoning lever in an appendix, because the protocol's
"report what you ran" requirement applies to inference-time knobs the
same way it applies to prompt text.

---

## Binding fix 4 — Spine model

**What we did:** Designated **OLMo 3.1 32B Instruct** as the protocol's
spine model. Gilardi six-task is the spine-model case (all six tasks
scored with OLMo 3.1). Manifestos dev case includes OLMo as one of the
four model rows. CAP and MBIC use other spine choices for case-specific
reasons (Nemotron-3 Super 120B at CAP because the 28-class long-tailed
scale requires a frontier open-weights model; GPT-5.4-mini at MBIC because
that is the actual experiment we ran). The Frames II GPT-5.5 numbers are
explicitly an OVERLAY on the OLMo spine, not the headline.

**Why:** Cherry-picking the best model per row is the easiest way to make
the protocol look like a model-shopping exercise. The reproducibility-axis
ordering (open data > open weights > pinned proprietary) gives OLMo 3.1 a
principled spine claim, per the project memory and per status260413's
"Model-selection ordering in Section 3 is by reproducibility, not
performance." We name the axis in §4.

**What we would have done with more compute:** Run OLMo 3.1 32B Think on
CAP NYT (open-weights spine consistency) and on MBIC (Tier A consistency).
At observed CAP throughput (~1,600 items/hour) a full OLMo CAP run would
take ~20 hours; we did not have the budget in this iteration. The Nemotron
result stands and is flagged as a scale-driven model choice rather than the
spine.

---

## Binding fix 5 — Törnberg

**What we did:** Cut Törnberg from Table 1 (the header case table is now
restricted to codebook-mediated content-coding tasks). Retained in §5.1 as
the scope-boundary illustration: the CI floor at N=100 overlaps the cited
expert range, and the ground truth is administrative (party registration),
which puts the task outside the "Nth coder" framing.

**Why:** Per the brief: "Cut it from Table 1. Keep it ONLY as the §5
scope-boundary illustration. That is the one job it does well." The
underlying issue is that Tornberg's task is a classifier benchmark with
external ground truth, not a content-coding task placing the LLM in a
human-coder distribution. Including it in Table 1 muddles the protocol's
own scope claim.

**What we would have done with more compute:** Run Törnberg at the full
SSCR sample size (~1,700) to close the CI and either confirm or refute the
"exceeds expert reliability" claim cleanly; not strictly needed for our
paper since we are cutting Törnberg from the verdict table.

---

## §3 protocol section — doubled and disciplined

**What we did:** Rewrote §3 as the largest section of the paper. Two-layer
structure made explicit (Layer 1 = six numbered steps; Layer 2 = the
failure-mode diagnostic). Each step has "what you do / what you produce /
what decision gate it feeds." The four failure modes are a labelled
diagnostic with confusion-matrix signature and remediation for each.
Tier A / Tier B / no-benchmark are prescriptive, with no-benchmark using
wording that precludes a parity claim. Codebook addendum gets its own
subsection (§3.5) with three real example addenda. Reporting checklist is
a tcolorbox in the template grey-fill aesthetic. Worked example
(MBIC end-to-end) is in §3.7.

**Why:** Per the brief: §3 is the contribution; "must let a PhD student
EXECUTE the protocol without improvising." Previous draft was thin —
~5 pages — and Results outweighed it. Body is now §3 ≈ 8 pages, §4 ≈ 4
pages, §5 ≈ 2 pages, appendix ~3 pages. §3 is the largest section by
intentional design.

**What we would have done with more compute:** A second worked example on
a multi-label task (POLIANNA) so the reader sees the protocol on a shape
of task other than single-label. Multi-label is currently scoped out in §5.3
rather than worked through.

---

## Empirical section discipline

**What we did:** Cut from N=many cases to N=4 clean cases in §4 + 1
development case in §4.5. Each header case is one verdict type
(parity / shortfall-but-diagnosed / no-benchmark). Frames II GPT-5.5 is an
overlay inside the Gilardi case, not a separate row.

**Why:** "Keep 3–4 CLEAN cases that demonstrate protocol executability
across task types and across the three verdict outcomes." Heterogeneity is
the rebuttable charge against the old draft; concentration on the verdict
types is the defence.

**What we would have done with more compute:** Add a 5th body case at full
multi-label scope (POLIANNA, §5 mentions it as a scope gap rather than a
case).

---

## Reviewer-anticipation list

| Reviewer concern | How addressed |
|---|---|
| Minimum eval N | §3.4 has a dedicated paragraph; Törnberg used as cautionary tale with the [0.649, 0.898] CI explicit and the "exceeds expert range" claim withdrawn from anywhere it appeared. |
| Downstream validity / DSL | §5.2 engages \citet{egami2023} explicitly, noting median-human κ is necessary but not sufficient; per-category recall in the checklist is the artefact for downstream orthogonality checks. |
| Contamination auditing | §5.4 softened to "auditable in principle"; explicit promise that a full audit is a separate piece of work; reproducibility-axis ordering still names the contamination motivation. |
| Related Work specific to LLM-validation prior art | §2 engages \citet{gilardi2023}, \citet{halterman2025}, \citet{tornberg2025}, \citet{muellerproksch2024}, \citet{lemens2025}, \citet{dileo2025}, \citet{egami2023} on what each does and how the protocol differs. |
| Multi-label tasks | §5.3 has a dedicated paragraph naming the per-label κ variant, applying the six steps unchanged, and naming this as a scope gap. |
| Empty Notes section | Filled with two notes: failure-mode-taxonomy inductive origin; κ vs Krippendorff α reconciliation rule. |
| Cohen's κ vs Fleiss / Krippendorff defence | §3.3 has a "Choice of statistic" paragraph with the explicit Fleiss-collapses-the-distribution argument; Notes section gives the reconciliation rule for sources that publish α or Fleiss only. |

---

## Other judgment calls

- **Did not run new inference.** Every number in the paper is from existing
  caches, in line with the process rule "default to NOT running." The only
  recomputations are bootstrap CIs (already computed in the source notes)
  and the LOO MBIC comparator (already computed by the MBIC methodology
  research note).
- **Did not write a separate `paper.bib`.** Bibliography is embedded as
  `thebibliography` in `paper.tex` so the build is single-file. The
  previous `paper.tex`, which was a BibTeX file of unrelated astronomy
  references, was removed (not part of the paper-coding-LLMs project).
- **Anonymisation.** Title page lists "Anonymous (under review at Political
  Analysis)." All cited authors are external. No author/institution-revealing
  reference exists in the body; self-references are absent because there
  is no prior published work by the authors in this thread that we needed
  to cite. If a self-cite becomes necessary it should be replaced by a
  placeholder before submission.
- **Tornberg case: kept the "$\kappa = 0.780$" number in §5.1 to give the
  scope-boundary illustration empirical content; explicitly stated the CI
  floor 0.649 overlaps the expert range so a "superhuman" claim is not
  supported at N=100.
- **CAP case: kept the 36%-of-full-corpus run.** Tagged as PARTIAL held-out
  in the result ledger; explicit in §4.4. With more compute we would
  complete the run (≈ 20–30 hours wall clock at the throttled rate observed
  on day 1) and report κ over all 28 topics.
- **Manifestos table in §4.5:** retained the four-model row table (GPT-5.4-mini,
  OLMo 3.1 32B Think, gpt-oss-20b, Nemotron-3-Nano-30B) because it carries
  weight against the Mikhaylov human distribution. The GPT-5.4-mini row is
  scored on the 1,147-item held-out partition (tuning indices excluded);
  the other three rows are baseline-only (no addendum) and remain on the
  full 1,247.
- **BFRS row:** weighted F$_1 = 0.71$ stands as the headline metric because
  Cohen's κ against a constructed gold without a published human comparator
  would imply a comparison the data do not support. The κ is computable from
  the cache and is mentioned in Appendix B.

---

## Section weight check

Approximate page weight after compile (18-page total):

- §1 Intro: ~1.5pp
- §2 Related: ~1pp
- **§3 Protocol: ~7pp** (target: largest section ✓)
- §4 Cases: ~4pp
- §5 Discussion: ~2pp
- §6 Conclusion + Notes: ~1pp
- Refs + Appendices: ~1.5pp

§3 is the largest by a comfortable margin. Results+Discussion (§4 + §5)
≈ 6pp does not outweigh §3.
