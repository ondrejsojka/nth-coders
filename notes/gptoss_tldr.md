# GPT-OSS 20B TL;DR

## Pure reproduction results

Structured codebook, zero-shot, same dev splits as the paper.

| Dataset | gpt-oss-20b F1 | 95% CI | Legal label rate | Llama-8B (paper) | Mistral-7B (paper) | Take |
|---|---:|---:|---:|---:|---:|---|
| BFRS | 0.638 | [0.624, 0.651] | 99.82% | 0.57 | 0.53 | clearly better than both paper baselines |
| CCC | 0.644 | [0.616, 0.674] | 99.50% | 0.61 | 0.65 | essentially tied with best paper baseline, slightly below Mistral |
| Manifestos | 0.439 | [0.409, 0.464] | 99.20% | 0.19 | 0.15 | much better than untuned paper baselines |

## Interpretation

- `gpt-oss-20b` is strong enough to beat the paper baselines on BFRS and Manifestos without any instruction tuning.
- On CCC it does not open a gap; it lands basically at the existing frontier.
- Manifestos remains the most conceptually messy dataset, but not because the model is simply too weak.

## Manifestos-specific finding

The main issue in Manifestos is real label-granularity mismatch, not just bad prompting.

Using the full 1,247-item Manifestos cache, a strict five-pair parent remap raises weighted F1:

| Condition | Weighted F1 | `NA` predictions |
|---|---:|---:|
| Base scoring | 0.439 | 230 |
| Base + strict parent remap | 0.485 | 136 |

Paired bootstrap delta in weighted F1: `+0.046` with 95% CI `[+0.034, +0.060]`.

See [260317.md](/Users/o/codebooks/260317.md) for the expanded analysis.

## Caveat

The Manifestos cache key does not currently encode prompt-guidance variants, so treat any claim that a specific guidance note caused the full-dataset Manifestos score with caution. The parent-remap result is still informative because it rescales the same underlying outputs.
