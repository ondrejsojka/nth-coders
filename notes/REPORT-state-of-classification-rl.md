# State Of Classification In OLMo RL

Date: 2026-03-20

## Executive summary

Short answer: **they did not RL on anything very close to BFRS / CCC / Manifestos style codebook classification**.

The OLMo 3 RL recipe is centered on four domains:

1. **Math**: exact-answer reasoning.
2. **Code**: program synthesis judged by test cases.
3. **Instruction following**: satisfy explicit, machine-checkable constraints.
4. **General chat**: helpfulness / quality judged by an LM, sometimes against a reference answer.

The only part that is genuinely "classification-shaped" in a codebook sense is the **instruction-following** slice, and even that is not semantic labeling of texts into categories. It is closer to a **constraint program** than to a political-science codebook: each item carries a small list of explicit rule IDs plus arguments, and reward is computed by checking whether the answer satisfied them.

So, relative to what we are doing with codebooks: **OLMo RL is much closer to verifiable instruction execution and judge-scored QA/chat than to semantic content analysis over a fixed label inventory**.

## What they RL'd on

The OLMo 3 report says Think RL used roughly 100K prompts across four domains, and Table 20 names the source datasets for both Think RL and Instruct RL ([local PDF extract](./contamination-olmo/olmo3-1.txt), lines 6347-6565).

### Think RL

From the report:

- **Math**: Open-Reasoner-Zero, DAPO-Math, AceReason-Math, KlearReasoner-MathSub, OMEGA-train.
- **Code**: AceCoder, KlearReasoner-Code, Nemotron Post-training Code, SYNTHETIC-2.
- **Instruction following**: IF-RLVR, sampled from IFEval and IFBench-Train, with up to 5 constraints.
- **General chat**: Tulu 3 SFT, WildChat-4.8M, Multi-Subject RLVR.

Reward types:

- **Math**: rule-based exact / equivalent answer checking.
- **Code**: test-case execution.
- **IF**: per-constraint checking.
- **Chat**: LM judge, with or without a reference answer.

The key report lines are:

- four-domain RL dataset: [olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L6347)
- verifier definitions: [olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L6416)
- Table 20 prompt sources: [olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L6444)

### Instruct RL

The paper says Instruct RL modifies the Think RL pool by using easier math/code datasets and skipping offline difficulty filtering, and describes training on a mixture of **general chat, math, and code** ([olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L8221)).

But the released training script shows something more specific:

- it still mixes in **IF** data explicitly:
  - `allenai/IF_multi_constraints_upto5... 38000`
- plus a general chat mix:
  - `allenai/rlvr_general_mix... 50000`
- plus easier math/code datasets:
  - Polaris, ORZ math, DAPO-Math, MathSub, AceCoder, OMEGA

Source:

- Think RL script: [32b_think_rl.sh](/home/agent/codebookss/contamination-olmo/open-instruct/scripts/train/olmo3/32b_think_rl.sh#L6)
- Instruct RL script: [32b_instruct_rl.sh](/home/agent/codebookss/contamination-olmo/open-instruct/scripts/train/olmo3/32b_instruct_rl.sh#L8)

So the paper-level summary slightly understates how much explicit IF remains in the released Instruct RL recipe.

### RL-Zero

RL-Zero is the same basic four-domain story, but from the base model rather than from SFT/DPO. The report explicitly says RL-Zero covers **math, code, precise instruction following, and general chat**, with decontamination against pretraining and eval data ([olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L561), [olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L8511)).

## What the "classification" actually looks like

### 1. Instruction following: the closest thing to a codebook

This is the nearest analog to codebook work.

Public IF rows look like:

- `messages`: the prompt
- `ground_truth`: a serialized structure containing
  - `instruction_id`: a list of constraint IDs
  - `kwargs`: per-constraint arguments
- `constraint_type`: often `multi`
- `constraint`: a human-readable concatenation of the constraints

Example sampled from the HF dataset server for `allenai/IF_multi_constraints_upto5`:

- one row uses `detectable_format:sentence_hyphens` plus `last_word:last_word_answer`
- another combines `copy:copying_multiple`, `length_constraints:number_paragraphs`, and `keywords:exclude_word_harder`

The verifier in `open-instruct` parses that structure and gives **mean reward over the constraint list**:

- [ground_truth_utils.py](/home/agent/codebookss/contamination-olmo/open-instruct/open_instruct/ground_truth_utils.py#L312)

And the rule inventory comes from the IFEval registry:

- keyword existence / frequency / forbidden words
- response language
- number of sentences / paragraphs / words
- JSON format, title, bullet-list count, section count
- quotation, no comma, punctuation patterns
- copy / repeat / span-copy tasks
- first-word / last-word constraints
- counting-style constraints

Sources:

- verifier helper says "covers all 25 constraints from the IFEval taxonomy": [if_functions.py](/home/agent/codebookss/contamination-olmo/open-instruct/open_instruct/if_functions.py#L6)
- registry of constraint IDs: [instructions_registry.py](/home/agent/codebookss/contamination-olmo/open-instruct/open_instruct/IFEvalG/instructions_registry.py#L56)

My read: this is **codebook-adjacent in form**, but not in substance.

Why adjacent:

- explicit operationalization
- hand-auditable rule inventory
- compositional multi-label structure
- deterministic or near-deterministic checking

Why not actually the same:

- the labels are not semantic categories of the source text
- the target is response-format / response-content compliance
- ambiguity is intentionally minimized, not theory-managed

This is closer to a **checklist / rubric / executable annotation protocol** than to a CMP- or CAP-style coding scheme.

### 2. General chat: not codebook classification, mostly judge-scored helpfulness

The report splits chat into two reward shapes:

- **Chat-reference**: judge against a provided reference answer
- **Chat-open-ended**: judge answer quality without a reference

The judge prompt is generic helpfulness scoring, not category assignment. It asks for a short explanation plus a **1-10 score**, returned as JSON ([olmo3-1.txt](/home/agent/codebookss/contamination-olmo/olmo3-1.txt#L12395), [judge_utils.py](/home/agent/codebookss/contamination-olmo/open-instruct/open_instruct/judge_utils.py#L26)).

Public dataset rows make this concrete:

- `hamishivi/rlvr_general_mix` rows have dataset tags like `general-quality` and `general-quality_ref`
- `ground_truth` is usually either a reference continuation / answer, or absent in the open-ended sense
- `predicted_label` exists, but looks like coarse **filter metadata**, e.g.
  - `assisting or creative writing`
  - `analysis or decision explanation`
  - `factual information (general or professional), history or common practices`

I sampled the first 100 public rows of `hamishivi/rlvr_general_mix` via the HF datasets server:

- 68 were `general-quality`
- 32 were `general-quality_ref`
- all 100 came from `new-wildchat-english-general_filtered`
- the `predicted_label` field looked like broad intent metadata, not the reward target

This matters: the RL objective here is **scalar quality judgement**, not "pick one of N semantic classes."

### 3. Multi-Subject RLVR: objective QA, not coding

`Multi-subject RLVR` is part of the general-chat bucket in the paper, but the public rows are just exam-style prompts with one short correct answer.

Example row fields:

- `query`: system + user messages
- `label`: short gold answer like `10%`
- `subject`, `subset`

That is closer to factual QA / short-answer grading than to classification. It has a gold answer, but not a label taxonomy in the codebook sense.

### 4. Code and math: verifiable outputs, no class inventory

These are the least codebook-like parts.

- **Code** rows carry a prompt plus `ground_truth` as a list of assert-style test cases.
- **Math** rows carry a prompt plus a reference answer.

Again: exact-answer / pass-fail / partial-pass verification, not semantic labeling.

## Comparison to our codebook setting

If the benchmark is "does this look like Manifestos / CCC / BFRS style semantic coding?", my answer is:

- **Math/code**: no.
- **General chat**: no, except in the very weak sense that an LM judge applies a generic rubric.
- **Multi-subject RLVR**: no, it is objective QA.
- **Instruction following**: partially, but only structurally.

The strongest overlap is this:

- both use explicit operationalization
- both can serialize annotation criteria into machine-readable instructions
- both can decompose a task into auditable sub-decisions

But the core difference is important:

- **our codebooks** map naturally occurring text onto a theory-laden label space
- **their RL tasks** mostly map prompts onto exact answers, constraint satisfaction, or judge-scored response quality

So if the real question is "did OLMo 3 get post-trained on codebook-like classification tasks that might transfer directly into political text coding?", the evidence here says:

**not really**

The transferable part is mostly methodological:

- executable constraint checking
- rubric formalization
- judge-mediated scoring
- compositional reward design

Not the presence of a learned inventory of semantic annotation categories comparable to CAP / CMP / BFRS / CCC.

## Bottom line

The OLMo RL stack does contain one component that rhymes with codebooks: **IF-RLVR**, where each item is a small bundle of named constraints with arguments and a checker. That is the closest thing they have to structured classification.

But they were **not** RL'ing on open-ended semantic document coding over fixed category sets. Their recipe is dominated by:

- exact-answer reasoning
- unit-test-verified code
- executable constraint satisfaction
- LM-judge helpfulness scoring

If we are asking whether their RL data looks like "content analysis with a codebook," the answer is mostly **no**.

## Sources used

- OLMo 3 report PDF extract: `/home/agent/codebookss/contamination-olmo/olmo3-1.txt`
- OLMo release scripts: `/home/agent/codebookss/contamination-olmo/open-instruct/scripts/train/olmo3/`
- OLMo verifier code: `/home/agent/codebookss/contamination-olmo/open-instruct/open_instruct/`
- Public dataset rows via HF datasets-server:
  - `https://datasets-server.huggingface.co/rows?dataset=allenai%2FIF_multi_constraints_upto5&config=default&split=train&offset=0&length=2`
  - `https://datasets-server.huggingface.co/rows?dataset=hamishivi%2Frlvr_general_mix&config=default&split=train&offset=0&length=3`
  - `https://datasets-server.huggingface.co/rows?dataset=virtuoussy%2FMulti-subject-RLVR&config=default&split=train&offset=0&length=3`
  - `https://datasets-server.huggingface.co/rows?dataset=allenai%2FDolci-Instruct-RL&config=default&split=train&offset=0&length=3`
