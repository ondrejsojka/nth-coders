# Muller & Proksch replication — scaffolding

First Tier A replication in the sweep. Per-coder labels on 1,200 sentences released, which means an actual placement of the LLM in a coder-vs-gold distribution — the thing §3.1 calls for and the Gilardi replication couldn't deliver.

## Context

- Protocol: @paper.tex §3.
- Paper + SI (codebook in §C.1): @mullerproksch2024.pdf 
- Annotations: `mullerproksch2024.zip` — unzip, poke around.
- M&P entry in @LITREVIEW.md for the dataset summary; @260417.md for the status-report shape and compliance-audit format I want back; @reproduce_gilardi.py and @score_gilardi_protocol.py as templates to fork.
- @CORE.md for big picture

## Goals

1. Protocol-compliant replication on both the binary (nostalgic / not) and 4-class sub-classification (cultural / economic / both / neither) tasks.
2. Tier A placement: LLM κ situated in the distribution of (coder vs. gold) and (coder vs. coder) κ on the 1,200 four-coder items.
3. Two models at full scale — one open-weights (OLMo 3.1 32B Instruct), one commercial frontier (GPT-5.4-mini). No deviation on the two-model requirement.
4. Status markdown analogous to @260417.md , with compliance audit against the `paper.tex` §3.3 checklist.

## Splits

1,200 four-coder items are the Tier A eval and stay held out. Small frozen tuning sample (~30–50) for prompt iteration. The remaining two-coder items are not a dev set — ignore them for now; if useful later, they're a potential second Tier B eval.

## Blocking questions to resolve before running anything

Return a Stage 1 inventory report answering these, then stop for confirmation:

- What text is actually in the Dataverse package? MT-English sentences or MP corpus IDs requiring registration?
- Are all 1,200 four-coder items covered by all four coders, or is the 4-coder overlap partial?
- What aggregation rule produced the gold label? Replicate M&P's rule.
- Can M&P's reported α = 0.56 / Fleiss' κ = 0.56 be reproduced on the four-coder set? If not, something's wrong with the data or the metric choice before any LLM ever runs.

## Don'ts

- Don't touch the 1,200 eval items during prompt iteration.
- Don't mutate the Gilardi scripts in place — fork.
- Don't start Step 5 hillclimbing before baselines are scored.

Use judgment on everything else.

---

Want it as a file?
