# GPT-OSS 20B evaluation against Nemotron failure cases

## What I ran

I added a `gptoss` backend to `reproduce_halterman.py` that points at a local `llama-server` on `http://127.0.0.1:8013/v1/chat/completions`.

I also added:

- a `--only-wrongs-from-backend` mode, so the script can restrict evaluation to indices that a reference backend got wrong
- a `--max-tokens` override, so I could probe whether `gpt-oss` was failing because of short completion budgets or because the reasoning itself was bad

The main comparison run was:

- backend: `gptoss`
- codebook format: `new_format` only
- datasets: `CCC`, `BFRS`
- evaluation set: 15 sampled indices per dataset from the prompts Nemotron (`local` cache) got wrong
- sampling seed: `42`
- completion budget for the main run: `512`

This means the test is:

> "On prompts that Nemotron already failed, how often does GPT-OSS recover the correct label, and what do its reasoning traces look like?"

## Headline result

On this sampled Nemotron-failure subset, GPT-OSS 20B was weak.

- `CCC` structured failures: `5/15` corrected
- `BFRS` structured failures: `1/15` corrected
- combined: `6/30` corrected

That is not a clean "smarter than Nemotron on hard cases" result. It looks worse than Nemotron on this targeted slice.

## Important caveat: output-budget failure is real

The first 512-token run understated GPT-OSS a bit, because several failures were not ordinary misclassifications. They were output-contract failures:

- the model used all `512` completion tokens in `reasoning_content`
- it emitted **no final answer** in `message.content`
- the response came back with `finish_reason = "length"`

I manually verified that on:

- `CCC` idx `707`
- `BFRS` idx `202`

So one genuine issue is:

> GPT-OSS can spend its whole budget thinking and never emit the label.

That said, increasing the budget does **not** fix the core problem by itself.

## High-budget spot checks

I then reran representative failures with a very large budget (`32768` max tokens).

### Case 1: CCC idx 707

- 512-token run: no final answer (`finish_reason = length`)
- 32768-token run: final answer produced
- final answer: `RALLY`
- gold label: `PROTEST`

So extra thinking fixed the missing final channel, but **not** the classification.

### Case 2: BFRS idx 652

- 512-token run: no final answer
- 1024-token run: final answer produced
- 32768-token run: same final answer
- final answer: `CONVENTIONAL_ATTACK_ON_GOV_FORCES`
- gold label: `ASSASSINATION`

Again: more room fixed compliance, but not correctness.

### Case 3: BFRS idx 202

At `1024` tokens, the model still ended with `finish_reason = length`, blank final output, and a visibly degenerate repetitive loop:

> "The rocket is a rocket. The rocket is a rocket. ..."

This looks less like ordinary budget starvation and more like a reasoning-collapse / non-convergence failure.

## Failure pattern by dataset

## CCC

GPT-OSS is noticeably better than Nemotron on some CCC misses, but it still overpredicts `PROTEST`.

On the sampled CCC subset, its predicted labels were:

- `PROTEST`: 8
- `RALLY`: 2
- `MARCH`: 2
- no final label: 3

That suggests a strong tendency to collapse several protest subtypes into the generic target-facing category.

My read:

- GPT-OSS often understands the **political target** better than Nemotron
- but it still struggles with the finer action-form distinctions (`PROTEST` vs `RALLY` vs `MARCH`)
- when it gets more room to think, it often just lands on a more strongly argued wrong answer

## BFRS

BFRS is where GPT-OSS looked especially brittle.

On the sampled BFRS subset, its outputs were:

- no final label: 7
- `OTHER`: 4
- `CONVENTIONAL_ATTACK_ON_GOV_FORCES`: 2
- `GUERILLA_ATTACK_ON_GOV_FORCES`: 1
- `GOV_ATTACK_ON_NONSTATE_COMBATANTS`: 1

This points to two distinct problems:

1. **Compliance / convergence problem**
   - several traces never terminated in a final label
   - at least one trace degenerated into repetition
2. **Decision-boundary problem**
   - the model is conservative about calling something `ASSASSINATION`
   - it often backs off to `OTHER`
   - it over-maps violence involving police or checkpoints into attack-on-government-force categories

## Working hypothesis

My best current hypothesis is that GPT-OSS 20B is failing for **two separate reasons** in this setup.

### 1. The chat template and reasoning mode interact badly with "label only" tasks

`llama-server` is serving GPT-OSS with a channelized chat template (`analysis`, `commentary`, `final`-style structure). On difficult prompts, GPT-OSS often spends its completion budget entirely in reasoning and never emits the final label.

So part of the bad performance is not "bad political science judgment." It is:

> bad contract-following under a reasoning-first template

### 2. Even after compliance is fixed, the classifier is still not that good on these codebooks

The high-budget spot checks matter because they show that once GPT-OSS does finish, it often still chooses the wrong category.

So the deeper issue is:

- on `CCC`, it still collapses fine-grained protest forms
- on `BFRS`, it appears weak on tight operational distinctions and ambiguous short descriptions
- in the worst cases, its reasoning can become repetitive and unstable rather than converging on a label

## Bottom line

If the question is:

> "Does GPT-OSS 20B look like a better replacement for Nemotron on the specific prompts Nemotron failed?"

my answer is:

**No, not from this probe.**

More precisely:

- it can recover some `CCC` mistakes Nemotron made
- it is much less reliable on `BFRS`
- some of its apparent failures are really budget/compliance failures
- but fixing the budget does not rescue enough of them to change the overall picture

So my current take is:

> GPT-OSS 20B is interesting, but in this codebook-classification setup it currently looks more fragile than Nemotron, especially once the task demands strict output compliance and long-category reasoning.
