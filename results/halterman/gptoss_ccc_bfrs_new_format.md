# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-17 13:00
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
| CCC | 5 | 1009 |
| BFRS | 12 | 4495 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| BFRS | Ours (structured) | 0.64 | [0.62–0.65] | 99.82% |
| CCC | Ours (structured) | 0.64 | [0.62–0.67] | 99.50% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-oss-20b | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| BFRS | Structured | **0.64** | 0.57 | 0.53 |
| CCC | Structured | **0.64** | 0.61 | 0.65 |

## Per-Dataset Classification Reports

### BFRS — Structured codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.86      0.44      0.58      1434
                  ATTACK_ON_STATE       0.95      0.97      0.96       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.36      0.79      0.50       152
              DRONE_ASSASSINATION       1.00      0.65      0.79        43
          GOV_ATTACK_ON_CIVILIANS       0.40      0.60      0.48        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.70      0.75      0.73       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.63      0.60      0.61       200
                               NA       0.00      0.00      0.00         0
                            OTHER       0.14      0.59      0.23       291
                             RIOT       0.81      0.69      0.75       443
                        TERRORISM       0.81      0.55      0.65       872
               THREAT_OF_VIOLENCE       0.94      0.57      0.71        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.88      0.74      0.81       567

                         accuracy                           0.59      4495
                        macro avg       0.65      0.61      0.60      4495
                     weighted avg       0.77      0.59      0.64      4495

```

### CCC — Structured codebook

```
               precision    recall  f1-score   support

      CARAVAN       0.29      1.00      0.44         2
DEMONSTRATION       0.07      0.35      0.11        17
        MARCH       0.49      0.64      0.56       109
           NA       0.00      0.00      0.00         0
      PROTEST       0.82      0.64      0.72       649
        RALLY       0.52      0.50      0.51       232

     accuracy                           0.61      1009
    macro avg       0.36      0.52      0.39      1009
 weighted avg       0.70      0.61      0.64      1009

```

## Label Distribution Analysis

### BFRS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| ASSASSINATION | 1434 | 725 | -709 |
| ATTACK_ON_STATE | 192 | 195 | +3 |
| CONVENTIONAL_ATTACK_ON_GOV_FORCES | 152 | 331 | +179 |
| DRONE_ASSASSINATION | 43 | 28 | -15 |
| GOV_ATTACK_ON_CIVILIANS | 90 | 134 | +44 |
| GOV_ATTACK_ON_NONSTATE_COMBATANTS | 181 | 194 | +13 |
| GUERILLA_ATTACK_ON_GOV_FORCES | 200 | 191 | -9 |
| NA | 0 | 8 | +8 |
| OTHER | 291 | 1221 | +930 |
| RIOT | 443 | 381 | -62 |
| TERRORISM | 872 | 593 | -279 |
| THREAT_OF_VIOLENCE | 30 | 18 | -12 |
| VIOLENT_POLITICAL_DEMONSTRATION | 567 | 476 | -91 |

### CCC — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| CARAVAN | 2 | 7 | +5 |
| DEMONSTRATION | 17 | 89 | +72 |
| MARCH | 109 | 142 | +33 |
| NA | 0 | 41 | +41 |
| PROTEST | 649 | 509 | -140 |
| RALLY | 232 | 221 | -11 |

## Summary

### Key Findings

- **BFRS**: gpt-oss-20b achieves F1=0.64, which is 0.07 higher than the best paper result (0.57).
- **CCC**: gpt-oss-20b achieves F1=0.64, which is 0.01 lower than the best paper result (0.65).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-oss-20b`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
