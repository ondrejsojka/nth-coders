# Computational Political Science: LLM-Based Content Analysis

## Background and context

### The landscape of political text analysis

Political scientists study framing, narratives, securitization moves, rhetorical
strategies, and ideological positioning in political texts. The analytical concepts
are rich and theory-driven — not "positive/negative/neutral" but "who is the
securitizing actor, what is the referent object, what is the threat construction?"

The data infrastructure is largely solved. ParlaMint covers 26+ European national
parliaments in TEI-XML with rich metadata. ParlLawSpeech links speeches to bills
and adopted laws. ParlaCAP has applied CAP topic coding and sentiment analysis to
over 8 million speeches in 20+ languages. ParlaSpeech covers Croatian, Serbian,
Czech, and Polish with audio-text alignment. The Czech parliament is well-covered
across multiple datasets.

The big comparative codebooks are public and well-documented:
- **Comparative Agendas Project (CAP):** 21 major topic categories with full
  definitions, examples, decision rules. Published master codebook online.
- **Manifesto Project (CMP):** Party manifesto coding for left-right positioning.
  Translates manifestos to English. Public codebook.
- **Chapel Hill Expert Survey (CHES):** Expert-coded party positions. Benchmark
  for validation.

These are EU-funded infrastructure projects (Horizon 2020, CLARIN, OPTED) with
real teams behind them. Data collection and basic classification at scale is their
domain.

### What researchers actually do: content analysis with codebooks

The core workflow in political science text analysis:

1. **Codebook development.** PI reads sample data, develops coding scheme from
   theory (deductive) or inductively. Categories get definitions, inclusion/
   exclusion criteria, boundary cases, decision trees, examples and
   counter-examples.

2. **Coder training.** 2-3 RAs (usually master's students) receive codebook,
   attend training session, then independently code a calibration set of
   30-50 items that the PI already coded as gold standard.

3. **Reliability check.** Compute inter-coder reliability (Cohen's kappa for 2
   coders, Krippendorff's alpha for more). Threshold: κ ≥ 0.67 acceptable,
   κ ≥ 0.80 good. Below threshold → reconciliation meeting → refine codebook
   → repeat. This can take 3-4 rounds and weeks of time.

4. **Full coding.** Once reliability established, RAs code full corpus. Usually
   single-coded (double-coding too expensive). 10-20% spot-checked for drift.

5. **Reporting.** Paper reports: number of coders, training procedure,
   calibration sample size, agreement metric and value, spot-check results.

**The operation itself:** a unit of text (sentence, paragraph, speech, tweet) goes
in; one or more labels from a predefined set come out. Binary ("about immigration?
yes/no"), categorical ("which frame dominates?"), multi-label ("which of these are
present?"), scalar ("how populist, 1-5?"), or structured extraction ("identify
actor, referent object, threat").

**Known problems with the RA-based approach:**
- **Drift:** Coder at month 1 ≠ coder at month 4. Subtle shifts go undetected.
- **Context effects:** Batch of extreme speeches recalibrates sense of "moderate."
- **Fatigue:** Quality degrades over long coding sessions. Everyone knows, nobody
  measures.
- **Coder bias:** Political science students have political opinions. Kappa catches
  systematic inter-coder bias but not shared bias.
- **PI's thumb on the scale:** PI wrote codebook, coded gold standard, runs
  reconciliation. Deep structural bias, rarely discussed.
- **Cost:** Well-done coding with 2 RAs on 5,000 items costs €5,000-15,000 plus
  months of PI time. This constrains most studies to hundreds of items when
  corpora contain millions.

**A codebook entry is functionally a system prompt with few-shot examples.** The
entire intellectual tradition of codebook design — how to write clear instructions,
reduce ambiguity, handle edge cases, provide examples and counter-examples — is
prompt engineering avant la lettre. Decades of methodological refinement transfer
directly.

### What recent published papers look like

Papers from Politics in Central Europe (2025), European Political Science Review,
and related journals study questions like:

- "How Czech Politicians and Parties Securitise Refugees: Comparing the MENA and
  Ukrainian Crises" (Rod & Plundrich) — Manual content analysis of tens of
  thousands of Facebook, Twitter, media posts. Keyword filtering, direct speech
  only. Copenhagen School securitization framework.

- "Converging Narratives on the European Green Deal" (Walewicz) — 351 Facebook
  posts from 82 MEPs, original synthesis of framing + narrative + affective
  analysis, four meta-narratives identified inductively.

- Kovář's framing work — Quantitative content analysis, N=7,910 media items,
  predefined frame categories (security/cultural/economic/victimization).

**The pattern:** Sophisticated theory-driven analytical frameworks, bottlenecked
by manual coding capacity. Scale constrained by human reading speed. 351 posts
or 7,910 articles is substantial for manual work but tiny compared to available
data.

### The current state of LLM adoption in political science

A literature review (March 2026) of papers using generative LLMs via prompting
for political text coding found it is already happening in top journals:

| Paper | Venue | Task | Validation approach |
|-------|-------|------|-------------------|
| Heseltine & Clemm von Hohenberg (2024/25) | R&P | Political/negativity/sentiment/ideology | % agreement with experts; prompt sensitivity (full vs simple); run-to-run variation |
| Törnberg (2025) | SSCR | Party affiliation from tweets, 11 countries | Accuracy vs known ground truth; Krippendorff's α for stability; model version pinned (gpt-4-0314) |
| Di Leo et al. (2025) | PA | Party ideology via pairwise scaling | Correlations with CHES/CMP/TEV; extensive robustness (prompt, ordering, temperature, multiple models); Code Ocean + Dataverse replication |
| Le Mens & Gallego (2025) | PA | Ideological positioning via "ask and average" | Correlations + split-half reliability; multi-model comparison with explicit version IDs |
| Müller & Proksch (2024) | BJPS | Nostalgic rhetoric in manifestos | GPT-3.5 as one comparator; manifesto-level correlations; no prompt sensitivity for LLM |
| Hulme (2025) | APSR | Congressional speech sentiment/support | GPT-3.5 as robustness check; human κ=0.60; no prompt/model sensitivity |
| Gilardi et al. (2023) | PNAS | Relevance, stance, topic, frame | ChatGPT vs MTurk vs trained annotators; temperature variation; repeated runs for "LLM intercoder" agreement |

**Key observation:** Everyone validates, but everyone improvises differently.
Percent agreement, accuracy, macro-F1, Cohen's kappa, Krippendorff's alpha,
correlations with external benchmarks, downstream invariance — all appear, but
not as a field-wide standard. Some pin model versions exactly, others say
"GPT-4 chat client." Some test prompt sensitivity rigorously, others don't
mention it. The DSL paper warns that even 85% accuracy can badly bias
regressions, but application papers aren't engaging with this.

Gilardi (2023, PNAS) is the closest to a general methodological contribution —
"ChatGPT outperforms crowd-workers" — but it's a benchmark paper on specific
tasks, not a comprehensive protocol.

**No standardized validation protocol exists** that simultaneously covers:
1. Conceptual validity (does the prompt operationalize the codebook correctly?)
2. Inter-method reliability (human vs LLM, measured with established metrics)
3. Prompt sensitivity (alternative wordings, example selection, instruction style)
4. Model sensitivity (across architectures, versions, weight families)
5. Reproducibility (exact versioning, audit trails, replication packages)
6. Downstream inference validity (how labeling error propagates into regressions)

This seems like a gap that's very fillable.

### ParlaCAP vs the prompting-based workflow

ParlaCAP fine-tuned a BERT-like classifier (teacher-student paradigm) for CAP
topic coding. Their contribution is a coded dataset and trained model. Different
from the prompting-based workflow that's exploding in the field — researchers
writing ad-hoc system prompts from their codebooks and running GPT-4 on their
data. ParlaCAP is one potential test case for a validation protocol, not a
competitor.

## Technical considerations

### Open-weight models and contamination

OlMo 3 (AI2) is fully open — architecture, weights, AND training data. This
allows direct assessment of whether benchmark political texts appeared in
training data, which is a unique methodological contribution. "Was the Manifesto
Project codebook in the training set?" is answerable with OlMo, unanswerable
with GPT-4.

OlMo 3 is English-only. This is fine for v1 — Manifesto Project translates to
English, many benchmark datasets are English or have English translations.
Multilingual is stated limitation and future work.

But the paper should NOT be tied to one model. Protocol should be model-agnostic,
demonstrated across 2-3 models:
- OlMo 3: open-data contamination argument, runs on a Macbook (7B)
- Something in the 7B-27B range via llama.cpp for practical local use
- GPT-4o as commercial baseline

Given these are instruction-following tasks on well-defined codebooks, smaller
models (7B-27B) may be sufficient. This would be a finding itself — you don't
need frontier models for codebook-based classification.

### The LLM advantages over human coders

Several properties of LLMs are genuine methodological improvements, not just
cost savings:
- **Consistency:** Deterministic at temperature 0. No drift, no fatigue, no bad
  days. Bias is consistent and measurable.
- **Sensitivity analysis becomes cheap:** Run the full corpus 5 times with 5
  prompt variants in a weekend. Test things that were untestable with RAs due
  to cost.
- **Full audit trail:** Archive every prompt, every response, every parameter.
  Perfect reproducibility. RAs don't produce this.
- **Scale:** Millions of items instead of hundreds. Cost drops from euros/item
  to fractions of a cent.

### Sensitivity analysis

Sensitivity analysis = "I made choices in my methodology. If I had made slightly
different choices, would my conclusions change?"

With LLMs, the things to wiggle:
- Prompt wording (rephrase the codebook instructions)
- Example selection (different few-shot examples)
- Model choice (OlMo vs Llama vs GPT-4o)
- Temperature (deterministic vs stochastic)
- Unit of analysis (sentence vs paragraph)
- Codebook operationalization (narrow vs broad definition)

If kappa between prompt variant A and variant B is 0.95, findings are robust.
If 0.60, results depend on phrasing — that's a problem to address before
publishing.

With human coders, most of these sensitivity tests are too expensive to run.
The LLM approach enables MORE rigorous methodology than the traditional approach.

## Relevant expertise and positioning

- Published ACL paper using Cohen's kappa and permutation testing for
  indistinguishability assessment (hyphenation domain, but the statistical
  methodology transfers directly)
- Czech native — understands Czech political substance, language, context
- ML engineering background: fine-tuning (LoRA), model serving, backend infra
- Can run local models via llama.cpp on personal hardware
- Familiar with the PatGen/Liang tradition of pattern-based text processing

The methodological parallel to the ACL paper is direct: there, the question was
"can an LLM hyphenate indistinguishably from an expert?" using F₁.₇ and Cohen's
kappa. Here, the question is "can an LLM code political text indistinguishably
from a trained RA?" using the same family of agreement metrics.

## Key references

### Methodological foundations
- Grimmer & Stewart (2013), "Text as Data" — Political Analysis, ~5,000 citations.
  The "how to think about automated text analysis" paper. A 2026 LLM-era successor
  to this framing would be high-impact.
- Krippendorff (1980), Content Analysis — defined systematic text analysis methodology
- Cohen (1960) — inter-rater agreement metric, kappa
- Entman (1993) — operational definition of framing

### LLM text coding papers (direct predecessors)
- Gilardi, Alizadeh & Kubli (2023, PNAS) — ChatGPT vs crowd-workers, temperature
  variation, "LLM intercoder agreement"
- Törnberg (2025, SSCR) — cross-national party classification, pinned model version
- Di Leo et al. (2025, PA) — pairwise ideology scaling, exemplary reproducibility
  (Code Ocean, Dataverse, logged API calls)
- DSL paper on surrogate label inference bias — warns that high accuracy doesn't
  guarantee valid downstream regression

### Political science codebook sources
- Comparative Agendas Project (CAP) — public master codebook, 21 topics
- Manifesto Project (CMP) — public codebook, coded manifestos
- Securitization framework (Copenhagen School) — Buzan, Wæver, de Wilde
- Framing analysis tradition — Entman, Snow & Benford

### Data sources
- ParlaMint — 26+ European parliaments, TEI-XML, rich metadata
- ParlaSpeech — Croatian, Serbian, Czech, Polish with audio alignment
- ParlaCAP — 8M speeches, CAP + sentiment coded
- ParlLawSpeech — speeches linked to bills and laws

### Infrastructure
- Gilardi's published prompts/codebooks (PNAS SI)
- CAP master codebook (public, online)
- Manifesto Project codebook (public)
- Harvard Dataverse, Code Ocean for replication data from existing papers

## Open questions

- Which specific published papers have released BOTH their codebook AND their
  human-coded annotations publicly? These are the replication targets.
- What's the minimum model size that achieves acceptable kappa on standard
  codebooks? If 7B suffices, that's a strong practical finding.
- How does prompt design map onto codebook design principles? Is there a
  systematic translation procedure, or is it ad hoc?
- The "PI's thumb on the scale" problem — does it get better or worse with LLMs?
  (Probably the same: bias lives in the codebook/prompt, not the coder/model.)
- Publication venue: Political Analysis (methods), PSRM, or computational social
  science venues? Or NLP venues (EMNLP, ACL) framed as an annotation study?