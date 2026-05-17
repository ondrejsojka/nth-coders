# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-16 22:54
**Model:** `gpt-oss-20b`
**Backend:** gptoss (`http://127.0.0.1:8013/v1/chat/completions`)
**Split:** dev (same as paper)

This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating
LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,
*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use
`gpt-oss-20b` to evaluate how a reasoning model performs on these codebook tasks.

## Dataset Descriptive Statistics (cf. Table 1)

| Dataset | Num. classes | Num. dev instances |
|---------|-------------:|-------------------:|
| CCC | 2 | 15 |
| BFRS | 6 | 15 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| BFRS | Ours (structured) | 0.04 | [0.00–0.20] | 53.33% |
| CCC | Ours (structured) | 0.38 | [0.12–0.65] | 80.00% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-oss-20b | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| BFRS | Structured | **0.04** | 0.57 | 0.53 |
| CCC | Structured | **0.38** | 0.61 | 0.65 |

## Per-Dataset Classification Reports

### BFRS — Structured codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.00      0.00      0.00         7
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.50      1.00      0.67         1
          GOV_ATTACK_ON_CIVILIANS       0.00      0.00      0.00         1
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.00      0.00      0.00         0
    GUERILLA_ATTACK_ON_GOV_FORCES       0.00      0.00      0.00         1
                               NA       0.00      0.00      0.00         0
                            OTHER       0.00      0.00      0.00         0
                        TERRORISM       0.00      0.00      0.00         4
  VIOLENT_POLITICAL_DEMONSTRATION       0.00      0.00      0.00         1

                         accuracy                           0.07        15
                        macro avg       0.06      0.11      0.07        15
                     weighted avg       0.03      0.07      0.04        15

```

### CCC — Structured codebook

```
              precision    recall  f1-score   support

       MARCH       0.00      0.00      0.00         0
          NA       0.00      0.00      0.00         0
     PROTEST       0.50      0.44      0.47         9
       RALLY       0.50      0.17      0.25         6

    accuracy                           0.33        15
   macro avg       0.25      0.15      0.18        15
weighted avg       0.50      0.33      0.38        15

```

## Label Distribution Analysis

### BFRS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| ASSASSINATION | 7 | 0 | -7 |
| CONVENTIONAL_ATTACK_ON_GOV_FORCES | 1 | 2 | +1 |
| GOV_ATTACK_ON_CIVILIANS | 1 | 0 | -1 |
| GOV_ATTACK_ON_NONSTATE_COMBATANTS | 0 | 1 | +1 |
| GUERILLA_ATTACK_ON_GOV_FORCES | 1 | 1 | +0 |
| NA | 0 | 7 | +7 |
| OTHER | 0 | 4 | +4 |
| TERRORISM | 4 | 0 | -4 |
| VIOLENT_POLITICAL_DEMONSTRATION | 1 | 0 | -1 |

### CCC — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| MARCH | 0 | 2 | +2 |
| NA | 0 | 3 | +3 |
| PROTEST | 9 | 8 | -1 |
| RALLY | 6 | 2 | -4 |

## Summary

### Key Findings

- **BFRS**: gpt-oss-20b achieves F1=0.04, which is 0.53 lower than the best paper result (0.57).
- **CCC**: gpt-oss-20b achieves F1=0.38, which is 0.27 lower than the best paper result (0.65).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-oss-20b`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
