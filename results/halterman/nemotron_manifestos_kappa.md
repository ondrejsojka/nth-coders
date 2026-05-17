# Nemotron Manifestos: Cohen's kappa

**Model:** NVIDIA Nemotron-3-Nano-30B-A3B-BF16 (zero-shot, structured codebook, T=0)
**Codebook format:** Structured (`manifesto_codebook_new_hand.txt`, 142 sub-labels)
**Evaluation granularity:** 51 parent labels (sub-label → parent remap applied post-hoc)
**Source cache:** `repro_results/cache_local_manifestos_new_format_none.jsonl`

## Result

| Metric | Value |
|--------|------:|
| Cohen's κ | **0.482** |
| 95% bootstrap CI (1000 resamples, item-level) | [0.453, 0.509] |
| Weighted F1 | 0.505 |
| N items scored | 1,247 |
| Legal label rate (post-remap) | 98.2% |
| Predictions remapped | 167 / 1,247 |

## Remap sensitivity

| Condition | κ | wF1 | NA preds |
|-----------|--:|----:|--------:|
| No remap | 0.431 | 0.464 | 190 |
| Strict 5-pair remap (cf. gpt-oss-20b 0.485 wF1 reference) | 0.455 | 0.489 | 142 |
| **Full parent remap (reported above)** | **0.482** | **0.505** | **23** |

The full remap uses the 80+ pair `SUBLABEL_TO_PARENT` map from `experiment_manifestos.py`,
which covers all known sub-label → parent mappings in the CMP codebook. The strict 5-pair
remap is the minimal subset used in the gpt-oss-20b analysis (260317.md, wF1 = 0.485).

## Cross-reference: gpt-oss-20b with same full remap

| Metric | gpt-oss-20b | Nemotron |
|--------|----------:|--------:|
| κ | 0.489 | 0.482 |
| wF1 | 0.499 | 0.505 |

## Human-parity context

Mikhaylov et al. (2012) report median trained-human κ = 0.43–0.54 against CMP gold.

| Model | κ | In human range? |
|-------|--:|:---:|
| GPT-5.4-mini | 0.564 | above |
| OLMo 3.1 32B | 0.509 | upper end |
| **Nemotron-3-Nano-30B** | **0.482** | **yes (mid-range)** |
| Mikhaylov et al. median human | 0.43–0.54 | — |

## Notes

- Remap is a pure scoring-side change; no model outputs were re-generated.
- The previously reported wF1 = 0.285 (260316.md) was computed without any parent remap
  and with a different parsing path, explaining the discrepancy.
- 23 items remain NA after full remap (1.8%): parse failures or labels not covered by the map.
- Bootstrap uses item-level resampling with seed 42.
