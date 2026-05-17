# Structured codebooks and one Nemotron miss

## What the paper means by "structured codebooks"

In this project, a "structured codebook" is not a learned vector codebook or anything model-internal. It is a manually rewritten, semi-structured text version of the original human coding instructions.

In this repo, the structured codebooks are the `*_new_format*.txt` files:

- `dataverse_files/data/codebooks/bfrs_codebook_new_format.txt`
- `dataverse_files/data/codebooks/ccc_codebook_new_format.txt`
- `dataverse_files/data/codebooks/manifesto_codebook_new_hand.txt`

`reproduce_halterman.py` parses those files into:

1. Top-level instruction fields:
   - `Instruction`
   - `Task`
   - `Output Reminder`
2. Per-label fields:
   - `Label`
   - `Definition`
   - `Clarification`
   - `Negative Clarification`
   - `Positive Example`
   - `Negative Example`
   - plus dataset-specific fields like `Aggregation1` in Manifestos

So the "structured" part is really a standardized prompt schema. The script splits the file at `### Instructions ###` and `### Categories ###`, turns each category into a dict, and then rebuilds the prompt from those fields.

That matters for two reasons:

- It makes the codebook easier for an LLM to read consistently.
- It lets the paper do ablations by dropping specific components like examples, clarifications, or the output reminder.

In other words: the paper's structured codebooks are just the original codebooks rewritten into a regular fielded format that both humans and the model can consume.

## A readable Nemotron failure

This one comes from the **structured CCC run**, so it is a failure under the paper's new format, not the original codebook.

- Dataset: `CCC`
- Dev row: `31`
- Gold label: `PROTEST`
- Nemotron prediction: `RALLY`
- Cache file: `repro_results/cache_local_ccc_new_format_none.jsonl`

### The event

A crowd gathered at a **Famous Dave's restaurant** after the church alleged racially offensive labeling on its catering order. The demonstration was directed at that **specific organization, at that location**.

Under the CCC structured codebook, that is why `PROTEST` is the better label:

- `PROTEST` is for a crowd expressing disagreement toward a **specific individual or organization** that is **at or near the gathering point**.
- `RALLY` is for a crowd mainly reinforcing **mutual support for a cause**, typically through speeches directed at each other.

### Why Nemotron missed it

Nemotron seems to have anchored on the article's surface wording: the story literally says it was a "rally against racial insensitivity." From there it more or less pattern-matched the label word `RALLY` instead of applying the tighter operational rule in the codebook.

So the failure mode is:

> article uses the word "rally" -> model predicts `RALLY`

instead of:

> crowd is targeting a specific organization at its location -> predict `PROTEST`

That is a good example of the exact problem Halterman is worried about: the model is not fully following the codebook's operational boundary even when the structured format is provided.

### Source text

> "A Famous Dave's restaurant in Denver became the site of a rally against racial insensitivity on Sunday."

The rest of the article makes clear that the grievance is specifically about Famous Dave's handling of the church's catering order and the restaurant's response.

### Full Nemotron reasoning trace

<details>
<summary>Open the cached reasoning trace</summary>

```text
We need to classify the news story. It's about a rally against racial insensitivity at a restaurant. The story says "A Famous Dave’s restaurant in Denver became the site of a rally against racial insensitivity on Sunday." So it's a rally. It's a crowd gathering to demonstrate and reinforce mutual support for a set of political demands or claims, typically by making speeches directed at each other. That matches RALLY. It's not a protest (which is about expressing disagreement toward a target). It's a rally supporting the church's cause. So label: RALLY. Output just "RALLY".
```

</details>

## Why this example is useful

This miss is easy to read because the model's mistake is legible:

- it noticed the event form named in the article (`rally`)
- it did **not** give enough weight to the codebook's target-specific rule for `PROTEST`
- the reasoning trace is short enough that you can see the shortcut directly

If you want a next pass, the natural follow-up would be to pull 5-10 more CCC misses like this and group them by failure mode: label-word anchoring, action-form anchoring (`march`/`rally`), and target-location mistakes.
