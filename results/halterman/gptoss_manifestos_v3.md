# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-17 03:57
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
| MANIFESTOS | 51 | 1247 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| MANIFESTOS | Ours (structured) | 0.44 | [0.41–0.46] | 99.20% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-oss-20b | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| MANIFESTOS | Structured | **0.44** | 0.19 | 0.15 |

## Per-Dataset Classification Reports

### MANIFESTOS — Structured codebook

```
                                 precision    recall  f1-score   support

           AGRICULTURE_POSITIVE       1.00      0.24      0.38        42
   ANTI-GROWTH_ECONOMY_POSITIVE       0.00      0.00      0.00         8
                ANTI-IMPERALISM       1.00      1.00      1.00         1
      CIVIC_MINDEDNESS_POSITIVE       0.50      0.11      0.18         9
          CONSTITUTION_NEGATIVE       1.00      0.14      0.25         7
          CONSTITUTION_POSITIVE       0.17      1.00      0.29         1
             CONTROLLED_ECONOMY       0.00      0.00      0.00         4
      CORPORATISM/MIXED_ECONOMY       0.00      0.00      0.00         1
               CULTURE_POSITIVE       0.79      0.81      0.80        32
               DECENTRALISATION       0.56      0.58      0.57        31
                      DEMOCRACY       0.00      0.00      0.00        55
                 ECONOMIC_GOALS       0.06      0.08      0.07        13
       ECONOMIC_GROWTH_POSITIVE       0.35      0.47      0.40        36
             ECONOMIC_ORTHODOXY       0.75      0.47      0.58        19
              ECONOMIC_PLANNING       0.00      0.00      0.00         1
             EDUCATION_NEGATIVE       0.00      0.00      0.00         1
             EDUCATION_POSITIVE       0.60      0.92      0.73        62
      ENVIRONMENTALISM_POSITIVE       0.73      0.71      0.72        94
              EQUALITY_POSITIVE       0.62      0.26      0.37        92
                EUROPE_NEGATIVE       1.00      0.40      0.57         5
                EUROPE_POSITIVE       0.71      0.77      0.74        13
       FOREIGN_SPECIAL_POSITIVE       0.71      0.38      0.50        13
       FREEDOM_AND_HUMAN_RIGHTS       0.25      0.03      0.05        40
            FREE_MARKET_ECONOMY       0.17      0.40      0.24         5
           GOV-ADMIN_EFFICIENCY       0.29      0.31      0.30        39
                     INCENTIVES       0.28      0.54      0.37        24
      INTERNATIONALISM_NEGATIVE       0.50      0.50      0.50         2
      INTERNATIONALISM_POSITIVE       0.53      0.41      0.46        44
         LABOUR_GROUPS_POSITIVE       0.58      0.38      0.46        29
         LAW_AND_ORDER_POSITIVE       0.77      0.65      0.70        57
              MARKET_REGULATION       0.63      0.41      0.49        54
  MIDDLE_CLASS_AND_PROF._GROUPS       0.67      1.00      0.80         2
              MILITARY_NEGATIVE       0.00      0.00      0.00         3
              MILITARY_POSITIVE       0.74      0.89      0.81        19
                MINORITY_GROUPS       0.14      0.07      0.09        15
      MULTICULTURALISM_NEGATIVE       0.00      0.00      0.00         3
      MULTICULTURALISM_POSITIVE       0.00      0.00      0.00        14
                             NA       0.00      0.00      0.00         0
                NATIONALISATION       0.33      0.14      0.20         7
  NATIONAL_WAY_OF_LIFE_NEGATIVE       0.00      0.00      0.00         4
  NATIONAL_WAY_OF_LIFE_POSITIVE       0.57      0.22      0.32        18
NON-ECONOMIC_DEMOGRAPHIC_GROUPS       0.00      0.00      0.00        33
                          PEACE       0.43      0.38      0.40         8
            POLITICAL_AUTHORITY       0.00      0.00      0.00        44
           POLITICAL_CORRUPTION       0.40      1.00      0.57         6
         PROTECTIONISM_NEGATIVE       1.00      0.33      0.50         9
         PROTECTIONISM_POSITIVE       0.27      0.50      0.35         6
  TECHNOLOGY_AND_INFRASTRUCTURE       0.60      0.53      0.57        73
  TRADITIONAL_MORALITY_NEGATIVE       0.00      0.00      0.00         4
  TRADITIONAL_MORALITY_POSITIVE       0.00      0.00      0.00         7
               WELFARE_NEGATIVE       0.00      0.00      0.00         2
               WELFARE_POSITIVE       0.55      0.75      0.64       136

                       accuracy                           0.44      1247
                      macro avg       0.39      0.34      0.33      1247
                   weighted avg       0.50      0.44      0.44      1247

```

## Label Distribution Analysis

### MANIFESTOS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| AGRICULTURE_POSITIVE | 42 | 10 | -32 |
| ANTI-GROWTH_ECONOMY_POSITIVE | 8 | 0 | -8 |
| ANTI-IMPERALISM | 1 | 1 | +0 |
| CIVIC_MINDEDNESS_POSITIVE | 9 | 2 | -7 |
| CONSTITUTION_NEGATIVE | 7 | 1 | -6 |
| CONSTITUTION_POSITIVE | 1 | 6 | +5 |
| CONTROLLED_ECONOMY | 4 | 7 | +3 |
| CORPORATISM/MIXED_ECONOMY | 1 | 0 | -1 |
| CULTURE_POSITIVE | 32 | 33 | +1 |
| DECENTRALISATION | 31 | 32 | +1 |
| DEMOCRACY | 55 | 0 | -55 |
| ECONOMIC_GOALS | 13 | 17 | +4 |
| ECONOMIC_GROWTH_POSITIVE | 36 | 48 | +12 |
| ECONOMIC_ORTHODOXY | 19 | 12 | -7 |
| ECONOMIC_PLANNING | 1 | 16 | +15 |
| EDUCATION_NEGATIVE | 1 | 0 | -1 |
| EDUCATION_POSITIVE | 62 | 95 | +33 |
| ENVIRONMENTALISM_POSITIVE | 94 | 92 | -2 |
| EQUALITY_POSITIVE | 92 | 39 | -53 |
| EUROPE_NEGATIVE | 5 | 2 | -3 |
| EUROPE_POSITIVE | 13 | 14 | +1 |
| FOREIGN_SPECIAL_POSITIVE | 13 | 7 | -6 |
| FREEDOM_AND_HUMAN_RIGHTS | 40 | 4 | -36 |
| FREE_MARKET_ECONOMY | 5 | 12 | +7 |
| GOV-ADMIN_EFFICIENCY | 39 | 42 | +3 |
| INCENTIVES | 24 | 47 | +23 |
| INTERNATIONALISM_NEGATIVE | 2 | 2 | +0 |
| INTERNATIONALISM_POSITIVE | 44 | 34 | -10 |
| LABOUR_GROUPS_POSITIVE | 29 | 19 | -10 |
| LAW_AND_ORDER_POSITIVE | 57 | 48 | -9 |
| MARKET_REGULATION | 54 | 35 | -19 |
| MIDDLE_CLASS_AND_PROF._GROUPS | 2 | 3 | +1 |
| MILITARY_NEGATIVE | 3 | 2 | -1 |
| MILITARY_POSITIVE | 19 | 23 | +4 |
| MINORITY_GROUPS | 15 | 7 | -8 |
| MULTICULTURALISM_NEGATIVE | 3 | 0 | -3 |
| MULTICULTURALISM_POSITIVE | 14 | 0 | -14 |
| NA | 0 | 230 | +230 |
| NATIONALISATION | 7 | 3 | -4 |
| NATIONAL_WAY_OF_LIFE_NEGATIVE | 4 | 0 | -4 |
| NATIONAL_WAY_OF_LIFE_POSITIVE | 18 | 7 | -11 |
| NON-ECONOMIC_DEMOGRAPHIC_GROUPS | 33 | 1 | -32 |
| PEACE | 8 | 7 | -1 |
| POLITICAL_AUTHORITY | 44 | 3 | -41 |
| POLITICAL_CORRUPTION | 6 | 15 | +9 |
| PROTECTIONISM_NEGATIVE | 9 | 3 | -6 |
| PROTECTIONISM_POSITIVE | 6 | 11 | +5 |
| TECHNOLOGY_AND_INFRASTRUCTURE | 73 | 65 | -8 |
| TRADITIONAL_MORALITY_NEGATIVE | 4 | 0 | -4 |
| TRADITIONAL_MORALITY_POSITIVE | 7 | 0 | -7 |
| WELFARE_NEGATIVE | 2 | 6 | +4 |
| WELFARE_POSITIVE | 136 | 184 | +48 |

## Summary

### Key Findings

- **MANIFESTOS**: gpt-oss-20b achieves F1=0.44, which is 0.25 higher than the best paper result (0.19).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-oss-20b`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
