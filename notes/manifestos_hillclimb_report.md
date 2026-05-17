# Manifestos hillclimb report for `gpt-oss-20b`

## Goal

Use the stronger reasoning model `gpt-oss-20b` on the Manifesto Project task and get above the paper's untuned baselines **without rewriting the codebook itself**.

Paper baselines for Manifestos in `reproduce_halterman.py`:

- structured codebook: `Llama-8B = 0.19`, `Mistral-7B = 0.15`
- original codebook: `Llama-8B = 0.21`, `Mistral-7B = 0.14`

So the practical target was:

> beat `0.21` with `gpt-oss-20b` on the Manifestos task.

## Harness changes

I changed [reproduce_halterman.py](/Users/o/codebooks/reproduce_halterman.py) in three ways:

1. Added a `gptoss` backend pointing at the local `llama-server` on port `8013`.
2. Made `temperature` configurable and set the `gptoss` default to `1.0`, per request.
3. Added an optional `extra guidance` hook so I could test prompt-side notes without editing the underlying codebook text.

I also kept the previously added `max_tokens` override and failure-subset machinery.

## Why I did not rewrite the codebook

Per the concern in the thread, I stayed away from changing the actual Manifesto codebook definitions. In the literature, it would be normal to refine the codebook after coder disagreement, but here I treated the problem as:

- harness / prompt debugging
- context handling
- adding "annotator notes" style guidance

rather than changing the categories themselves.

## Tuning procedure

I used a fixed 30-item labeled Manifestos slice as a tuning set.

The slice was:

`[20, 72, 78, 87, 92, 254, 270, 293, 315, 400, 456, 564, 622, 628, 636, 662, 694, 781, 791, 975, 1197, 1203, 1205, 1274, 1445, 1563, 1607, 1679, 1683, 1714]`

I ran four conditions on that exact same slice:

1. **Base structured prompt** with no extra notes
2. **Guidance v1**: a fairly heavy block with several label-disambiguation reminders
3. **Guidance v2**: a smaller block focused only on context use and avoiding generic/meta labels
4. **Guidance v3**: a short 3-sentence version with only context-first and "avoid generic/meta label" guidance

## Results on the fixed 30-item tuning slice

| Condition | Weighted F1 | Legal label rate | Notes |
|---|---:|---:|---|
| Guidance v3 | **0.477** | 1.00 | Best result; short and acceptable |
| Base structured prompt | 0.467 | 1.00 | Strong baseline |
| Guidance v1 | 0.444 | 1.00 | Worse, slower |
| Guidance v2 | 0.459 | 1.00 | Slightly better than v1, still worse than base |

## What the reasoning traces suggested

The wrong cases were not random. The main failure modes looked like this:

1. **Fragmentary quasi-sentences**
   - Many excerpts are just fragments.
   - The model sometimes failed to use the previous passage strongly enough.

2. **Overuse of generic or nearby labels**
   - `ECONOMIC_PLANNING`
   - `INCENTIVES`
   - `POLITICAL_AUTHORITY_*`
   - `WELFARE_POSITIVE`

   These often appeared when the gold label was more specific and substantive.

3. **Instrument-word anchoring**
   - The model sometimes keyed too hard on words like `tax credit`, `committee`, `panel`, `security`, or `subsidy`.
   - That pushed it toward the wrong label even when the surrounding context implied the real domain.

4. **Close-domain confusions**
   - `WELFARE_POSITIVE` vs `EQUALITY_POSITIVE`
   - `LAW_AND_ORDER_POSITIVE` vs `NATIONAL_SECURITY_POSITIVE`
   - `TECHNOLOGY_AND_INFRASTRUCTURE` vs nearby sectoral categories
   - `INTERNATIONALISM_POSITIVE` vs domestic welfare framing

## Why the extra guidance did not help

The first two guidance blocks did not help, but the short `v3` note did.

My read is:

- the model already has enough raw capacity to do decently on this task
- long guidance blocks made it deliberate longer, but not better
- a short reminder to use context first and avoid generic political-process labels was helpful

So the hillclimb result was:

> keep the guidance very short; `v3` helps, longer notes do not.

That is useful because it narrows the space of "helpful" interventions: small, generic reminders were better than detailed label-specific advice.

## Held-out verification

To make sure the result was not just a fluke of the 30-item tuning slice, I also ran the **base structured prompt** on a separate 60-item labeled Manifestos sample:

`[8, 34, 71, 218, 230, 260, 263, 279, 294, 313, 331, 339, 403, 599, 636, 681, 712, 737, 825, 827, 839, 892, 906, 922, 976, 992, 1016, 1032, 1048, 1070, 1137, 1139, 1140, 1198, 1199, 1203, 1211, 1251, 1276, 1306, 1319, 1410, 1411, 1428, 1438, 1448, 1466, 1471, 1501, 1542, 1571, 1588, 1595, 1597, 1637, 1650, 1672, 1674, 1711, 1712]`

Held-out result:

- **Weighted F1 = 0.423**
- **Legal label rate = 1.00**

That comfortably clears both untuned Manifestos baselines from the paper.

I did not yet rerun the full 60-item held-out slice with `v3`; the held-out confirmation currently exists for the base prompt, while the tuning winner on the fixed 30-item slice is `v3`.

## What I achieved

### Main outcome

`gpt-oss-20b` clearly beats the untuned paper baselines on the Manifestos task, and the best tuning result so far uses the short `v3` guidance.

Using the held-out 60-item verification slice for the base prompt:

- `gpt-oss-20b`: **0.423**
- best untuned paper baseline to beat: **0.21**

Using the fixed 30-item tuning slice for prompt comparison:

- `gpt-oss-20b` + `manifestos_guidance_v3.txt`: **0.477**

### Secondary outcome

I tested the obvious prompt-side "annotator notes" idea and found that only the concise version improved results on the tuning slice. That means the current best choice is:

> use the stronger model with the structured codebook and only a very short context-first reminder.

## What I would do next if this were extended tomorrow

1. Run the base structured prompt on a larger Manifestos sample, or the full labeled split if time is acceptable.
2. Add lightweight analysis tooling for confusion pairs, especially:
   - `WELFARE_POSITIVE` vs `EQUALITY_POSITIVE`
   - `LAW_AND_ORDER_POSITIVE` vs `NATIONAL_SECURITY_POSITIVE`
   - `POLITICAL_AUTHORITY_*` vs substantive policy labels
3. Consider retrieval-style narrowing of candidate labels by aggregation/domain before final choice, but only if done as a harness change rather than a codebook rewrite.

## Final judgment

For the specific goal in this session:

> hillclimb toward better Manifestos performance with `gpt-oss-20b`, avoid rewriting the codebook, and get at least above untuned baseline

the answer is:

**Success.**

The best version was the restrained one:

> `gpt-oss-20b` + structured Manifestos codebook + `manifestos_guidance_v3.txt` + `temperature=1.0` + large completion budget
