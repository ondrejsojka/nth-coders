# KNOWN_WEAKNESSES.md

The residual soft spots a PA reviewer could still raise, ordered by likely
severity. Each entry is named, located in the paper, and given a
concession line (the response we would offer if pressed).

---

## 1. ~~Manifestos remains a development case~~ — RESOLVED.

Re-scored the existing v9 cache on the 1,147 items not used for addendum
hill-climbing; held-out κ = 0.564 [0.534, 0.593], virtually identical to
the full-set 0.567 (Δ = −0.003). Manifestos is now a body case (§4.5)
under Tier A within-distribution. The §3 footnote retains the disclosure
that the failure-mode taxonomy was developed in part by reading
Manifestos errors. The remaining open item — bootstrap CIs for the
OLMo 3.1 32B Think and gpt-oss-20b rows — survives below as Weakness 3.

---

## 2. CAP held-out is partial (36 % of the full corpus)

**Location:** §4.4; mentioned in CHANGES.md.

**Issue:** The CAP run halted at 11,203/31,034 items because of API rate
throttling. The first 15 of 28 CAP major topics are completely covered;
the remaining 13 are not. A reviewer can argue that the result is
selection-biased toward the more frequent (and possibly easier) topics.

**Concession:** The 15 topics that are covered include both the most
prevalent CAP categories (International Affairs, Government Operations,
Defense, Law/Crime) and several mid-prevalence ones with distinct
confusion patterns (Banking/Finance, Macroeconomics, Civil Rights).
Completion is straightforward and bounded — ~20–30 hours of additional
wall-clock at the throttled rate observed on the second half of the
original run. We will complete the run and reissue Table 1 before the
formal submission.

---

## 3. CIs missing on two of the four Manifestos baseline-model rows

**Location:** §4.5 table; footnote $\ddagger$.

**Issue:** The OLMo 3.1 32B Think and gpt-oss-20b rows on the Manifestos
development table report κ point estimates without bootstrap CIs. Nemotron
and GPT-5.4-mini do have CIs. A reviewer will note the inconsistency.

**Concession:** The bootstrap is computable from the cached predictions
(the cache files are listed in Appendix B). The GPT-5.4-mini row now has
a CI from the 1,147-item held-out re-score; the remaining two rows
(OLMo 3.1 32B Think, gpt-oss-20b) are still point estimates. With one day
of additional time we would compute both.

---

## 4. Prompt sensitivity reported on small N for two cases

**Location:** §4.2 (Gilardi); §4.1 (MBIC, not run).

**Issue:** Gilardi inter-variant κ is from N=17 per task. MBIC inter-variant
κ was not run at all. The protocol's reporting checklist requires it; we
flag both as deviations but a reviewer can fairly argue that the
checklist requirement is more honored in the breach than in the rule when
we run our own cases.

**Concession:** Acknowledged. The Frames II inter-variant κ at N=17 is
"on the same order as κ-vs-gold," which is itself the signal the protocol
intends to surface; we are catching the under-identified-setup case
correctly, just at low statistical resolution. A full-scale second-variant
run for Frames II Congress (N≈1,388) is the natural follow-up; for MBIC
the inter-variant run at the held-out N=1,451 is cheap (one additional API
call per item).

---

## 5. Tier-A claim for MBIC is over a binary task with low original ICR

**Location:** §4.1.

**Issue:** MBIC is binary, with Fleiss κ = 0.21. A reviewer might argue
that "parity over LOO crowd at κ = 0.59 on a task where the crowd
disagrees that much is a low bar" — i.e. the parity claim is real but
unimpressive. They might prefer Müller-Proksch as the parity row.

**Concession — RESOLVED via option (a).** Müller-Proksch is now run AND
promoted to the body as §4.2, accompanying MBIC. Binary κ on
GPT-5.4-mini rewrite_v1 = 0.676 [0.607, 0.740] clears the pooled crowd
LOO (0.634) and reaches the 75th-percentile coder (0.650). The two
Tier A binary rows live in opposite reliability regimes (MBIC Fleiss
κ = 0.21 vs M&P Krippendorff α = 0.56), demonstrating the protocol
across the agreement spectrum rather than only at one end.

---

## 6. Contamination auditing is asserted, not demonstrated

**Location:** §5.4.

**Issue:** The §5.4 paragraph is softer than the previous draft's
"OLMo enables contamination audits" but still names contamination
auditability as a methodological advantage. We do not actually perform an
audit in this paper. A skeptical reviewer can argue that "auditable in
principle" is a slogan, not a contribution.

**Concession:** Correct — the paragraph deliberately says so and points to
a future piece of work. The substantive contribution is the protocol; the
contamination motivation is a sentence of context for the spine-model
choice in §4, not a primary claim. If the reviewer requests removal, we
can cut §5.4 entirely without changing the protocol or any of the verdict
rows.

---

## 7. Manifestos N denominator reconciliation is silent in the paper body

**Location:** §4.5.

**Issue:** The 1,247 vs 1,732 discrepancy is documented in RESULT_LEDGER.md
but not addressed in the paper body (the paper body simply uses 1,247). A
reviewer who has seen the previous draft (e.g. an early sharing) might
ask where 1,732 went.

**Concession:** Acknowledged. We can add a one-line footnote in §4.5
naming the correction if requested; otherwise it lives in the replication
package CHANGES.md.

---

## 8. Worked example uses MBIC, which is not in the Halterman / Manifesto /
   CAP / Gilardi pilot family

**Location:** §3.7.

**Issue:** A reviewer who wants the worked example to be on the "main"
political-science codebook (CAP) might prefer that. MBIC is binary, which
is the simplest possible shape and arguably hides multi-class subtleties.

**Concession:** Counter-argument: a worked example should be on the
*cleanest* case for didactic purposes, and MBIC is the cleanest because it
is Tier A, held-out, two iterations, two-step diagnosis. A CAP worked
example would have to walk through 8 iterations and a long-tailed
confusion matrix, which is too much to fit a §3.7 narrative. The CAP case
in §4.4 is the longer demonstration; §3.7 is the short one. We can swap if
the reviewer prefers.

---

## 9. Six-step protocol may read as "machine learning checklist for
   political scientists" — i.e. nothing genuinely new

**Location:** §3 generally; §3.1 (the steps).

**Issue:** The steps individually are not novel. The dev/eval split, the
held-out evaluation, the bootstrap CI, the Cohen's κ choice, the per-category
recall — none of these is a methodological invention. A reviewer can argue
the contribution is just "be a careful ML practitioner."

**Concession:** Yes, in part. The novel parts are: (i) the Nth-coder
framing that maps onto Tier A / B / no-benchmark explicitly, with
prescriptive wording in each tier; (ii) the codebook addendum as a
reportable object; (iii) the four-mode failure-mode diagnostic with
matrix signatures and tied remediations; (iv) the explicit minimum-eval-N
guidance with the Tornberg cautionary tale. The rest is "be a careful ML
practitioner, but the careful ML practice was not written down for
political-science readers." Stating that clearly in §1 is part of the
honest framing.

---

## 10. We do not establish that the protocol *generalises* across coding
    traditions

**Location:** §5.1 (scope).

**Issue:** The protocol is demonstrated on policy-topic coding (CAP,
Manifestos), event coding (BFRS), framing (Gilardi Frames II), media bias
(MBIC), and topic coding (Gilardi Topics). It is not demonstrated on
populism scaling, securitisation, narrative analysis, or any of the
qualitative-tradition tasks our LITREVIEW catalogues. A reviewer can
argue the generalisation claim is empirically thin.

**Concession:** Agreed. We claim demonstration across single-label
single-class-set codebook tasks of multiple shapes; we do not claim
demonstration across all of political content analysis. The natural
follow-ups in §6 — multi-label POLIANNA, Tier A Nostalgia — are the
generalisation moves. We will run them; this submission is the protocol
plus the first four head cases.

---

## 11. Frames II GPT-5.5 overlay uses a different model class than the
    spine (commercial frontier vs OLMo)

**Location:** §4.2.

**Issue:** The overlay is "stronger model + longer addendum partially
recovers shortfall." This conflates the model change and the addendum
change. A clean ablation would hold one constant.

**Concession:** Correct. The overlay is presented as a diagnostic
illustration (the shortfall is at least partly model-capacity-bound) and
explicitly says "the residual gap is task-intrinsic." A clean ablation
requires either GPT-5.5 + empty addendum (to isolate model effect) or
OLMo 3.1 + v4 addendum (to isolate addendum effect). The v4 addendum is
GPT-5.5-tuned and may not transfer cleanly to OLMo; an OLMo-tuned v4 is
the right comparison. We have not run it. Two additional inference runs
(~$3, ~2 hours) close this.

---

## 12. The "addendum as reportable object" claim is not validated by an
    audit of current practice

**Location:** §1; §3.5.

**Issue:** We assert that current LLM-coding papers do not publish their
addenda in a comparable way. A reviewer can ask for a survey: of N
recently published LLM-coding papers in political science, how many
released a separable addendum, and what was its average length?

**Concession:** We have not done that audit. The qualitative evidence is
in §2 (Gilardi published prompts but no separable addendum; Halterman
restructured the codebook but did not separate an "addendum" object; etc.),
but a quantitative survey would strengthen the claim. ~1 week of work.

---

## 13. Sensitivity to model version and provider

**Location:** §3.6 reporting checklist (asks for version string and
provider); §4.4 ("provider reliability discovery").

**Issue:** We discover in CAP that the same model served by different
providers (Nvidia-hosted free vs Nebius-hosted paid) gives radically
different results (κ = 0.514 vs 0.323 with no guidance). This is a
significant practical concern but is mentioned only in passing. A reviewer
will ask whether all reported numbers in this paper are robust to such
provider effects.

**Concession:** Yes for CAP (explicitly mitigated by paid+free
fallback). For Gilardi (OpenRouter routing OLMo to whichever backend has
capacity), the underlying provider for each call is logged in the cache;
re-running the bootstrap stratified by provider would close this. For
MBIC (ChatGPT-Codex backend, one provider), this concern does not apply.
For BFRS (local llama.cpp), the provider is fixed and reproducible. We
should add a one-line note per case naming the provider stability stance.

---

## 14. The protocol does not give guidance on cost

**Location:** none.

**Issue:** A reviewer in a methods journal may ask "what does this cost
to run, in dollars and time, for a typical PhD project?" We have the
numbers (~$1 for Manifestos full dev, ~$11 for CAP at scale, ~$0 for
local-Gemma BFRS) but they do not appear in the paper.

**Concession:** This is a minor omission. A one-paragraph cost-and-time
note in §3.6 or §5 would close it. We will add it on the next pass.

---

## Summary

The body claims four held-out replications, one development case, and a
protocol. The residual weaknesses are predominantly compute-bound (1, 2,
3, 4, 11) and scope-bound (5, 10, 12) rather than methodological — the
protocol itself does not have a structural flaw in this version, but the
empirical demonstration is the first pass and the natural follow-ups
listed in §6 are exactly the items that would close these weaknesses.
