# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-16 11:43
**Model:** `model`
**Backend:** local (`http://127.0.0.1:8000/v1/chat/completions`)
**Split:** dev (same as paper)

This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating
LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,
*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use
`model` to evaluate how a reasoning model performs on these codebook tasks.

## Dataset Descriptive Statistics (cf. Table 1)

| Dataset | Num. classes | Num. dev instances |
|---------|-------------:|-------------------:|
| BFRS | 12 | 4495 |
| CCC | 5 | 1009 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| BFRS | Ours (structured) | 0.71 | [0.70–0.72] | 99.96% |
| BFRS | Original | 0.67 | [0.65–0.68] | 98.89% |
| CCC | Ours (structured) | 0.62 | [0.59–0.65] | 99.90% |
| CCC | Original | 0.60 | [0.57–0.63] | 100.00% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | model | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| BFRS | Structured | **0.71** | 0.57 | 0.53 |
| BFRS | Original | **0.67** | 0.55 | 0.44 |
| CCC | Structured | **0.62** | 0.61 | 0.65 |
| CCC | Original | **0.60** | 0.48 | 0.51 |

## Per-Dataset Classification Reports

### BFRS — Structured codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.86      0.71      0.78      1434
                  ATTACK_ON_STATE       0.97      0.95      0.96       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.37      0.86      0.52       152
              DRONE_ASSASSINATION       1.00      0.98      0.99        43
          GOV_ATTACK_ON_CIVILIANS       0.55      0.57      0.56        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.72      0.80      0.76       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.62      0.61      0.61       200
                               NA       0.00      0.00      0.00         0
                            OTHER       0.18      0.45      0.26       291
                             RIOT       0.76      0.79      0.78       443
                        TERRORISM       0.86      0.49      0.63       872
               THREAT_OF_VIOLENCE       0.88      0.73      0.80        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.85      0.82      0.83       567

                         accuracy                           0.69      4495
                        macro avg       0.66      0.67      0.65      4495
                     weighted avg       0.77      0.69      0.71      4495

```

### BFRS — Original codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.84      0.74      0.79      1434
                  ATTACK_ON_STATE       0.98      0.82      0.89       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.39      0.67      0.50       152
              DRONE_ASSASSINATION       1.00      1.00      1.00        43
          GOV_ATTACK_ON_CIVILIANS       0.39      0.58      0.47        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.70      0.80      0.74       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.47      0.65      0.55       200
                               NA       0.00      0.00      0.00         0
                            OTHER       0.15      0.44      0.22       291
                             RIOT       0.78      0.56      0.65       443
                        TERRORISM       0.81      0.42      0.56       872
               THREAT_OF_VIOLENCE       1.00      0.03      0.06        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.86      0.71      0.78       567

                         accuracy                           0.63      4495
                        macro avg       0.64      0.57      0.55      4495
                     weighted avg       0.75      0.63      0.67      4495

```

### CCC — Structured codebook

```
               precision    recall  f1-score   support

      CARAVAN       0.17      0.50      0.25         2
DEMONSTRATION       0.04      0.24      0.07        17
        MARCH       0.43      0.69      0.53       109
           NA       0.00      0.00      0.00         0
      PROTEST       0.85      0.56      0.68       649
        RALLY       0.51      0.60      0.55       232

     accuracy                           0.58      1009
    macro avg       0.33      0.43      0.35      1009
 weighted avg       0.71      0.58      0.62      1009

```

### CCC — Original codebook

```
               precision    recall  f1-score   support

      CARAVAN       0.14      0.50      0.22         2
DEMONSTRATION       0.08      0.53      0.14        17
        MARCH       0.46      0.71      0.56       109
           NA       0.00      0.00      0.00         0
      PROTEST       0.83      0.53      0.65       649
        RALLY       0.47      0.55      0.51       232

     accuracy                           0.55      1009
    macro avg       0.33      0.47      0.35      1009
 weighted avg       0.70      0.55      0.60      1009

```

## Label Distribution Analysis

### BFRS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| ASSASSINATION | 1434 | 1192 | -242 |
| ATTACK_ON_STATE | 192 | 187 | -5 |
| CONVENTIONAL_ATTACK_ON_GOV_FORCES | 152 | 352 | +200 |
| DRONE_ASSASSINATION | 43 | 42 | -1 |
| GOV_ATTACK_ON_CIVILIANS | 90 | 92 | +2 |
| GOV_ATTACK_ON_NONSTATE_COMBATANTS | 181 | 200 | +19 |
| GUERILLA_ATTACK_ON_GOV_FORCES | 200 | 197 | -3 |
| NA | 0 | 2 | +2 |
| OTHER | 291 | 705 | +414 |
| RIOT | 443 | 461 | +18 |
| TERRORISM | 872 | 497 | -375 |
| THREAT_OF_VIOLENCE | 30 | 25 | -5 |
| VIOLENT_POLITICAL_DEMONSTRATION | 567 | 543 | -24 |

### CCC — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| CARAVAN | 2 | 6 | +4 |
| DEMONSTRATION | 17 | 94 | +77 |
| MARCH | 109 | 174 | +65 |
| NA | 0 | 33 | +33 |
| PROTEST | 649 | 430 | -219 |
| RALLY | 232 | 272 | +40 |

## Summary

### Key Findings

- **BFRS**: model achieves F1=0.71, which is 0.14 higher than the best paper result (0.57).
- **CCC**: model achieves F1=0.62, which is 0.03 lower than the best paper result (0.65).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `model`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
