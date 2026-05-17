# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-18 07:09
**Model:** `gpt-5.4-nano`
**Backend:** openai (`https://api.openai.com/v1/chat/completions`)
**Split:** dev (same as paper)

This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating
LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,
*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use
`gpt-5.4-nano` to evaluate how a reasoning model performs on these codebook tasks.

## Dataset Descriptive Statistics (cf. Table 1)

| Dataset | Num. classes | Num. dev instances |
|---------|-------------:|-------------------:|
| BFRS | 12 | 4495 |
| MANIFESTOS | 51 | 1247 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| BFRS | Ours (structured) | 0.67 | [0.66–0.68] | 100.00% |
| BFRS | Original | 0.68 | [0.67–0.70] | 100.00% |
| MANIFESTOS | Ours (structured) | 0.44 | [0.41–0.47] | 100.00% |
| MANIFESTOS | Original | 0.47 | [0.44–0.50] | 99.92% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-5.4-nano | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| BFRS | Structured | **0.67** | 0.57 | 0.53 |
| BFRS | Original | **0.68** | 0.55 | 0.44 |
| MANIFESTOS | Structured | **0.44** | 0.19 | 0.15 |
| MANIFESTOS | Original | **0.47** | 0.21 | 0.14 |

## Per-Dataset Classification Reports

### BFRS — Structured codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.88      0.63      0.74      1434
                  ATTACK_ON_STATE       0.94      0.96      0.95       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.37      0.86      0.52       152
              DRONE_ASSASSINATION       1.00      0.86      0.93        43
          GOV_ATTACK_ON_CIVILIANS       0.55      0.56      0.55        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.76      0.59      0.67       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.71      0.54      0.61       200
                            OTHER       0.16      0.56      0.25       291
                             RIOT       0.70      0.76      0.73       443
                        TERRORISM       0.85      0.45      0.59       872
               THREAT_OF_VIOLENCE       0.85      0.73      0.79        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.81      0.72      0.76       567

                         accuracy                           0.63      4495
                        macro avg       0.71      0.68      0.67      4495
                     weighted avg       0.77      0.63      0.67      4495

```

### BFRS — Original codebook

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.89      0.75      0.82      1434
                  ATTACK_ON_STATE       0.94      0.96      0.95       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.42      0.62      0.51       152
              DRONE_ASSASSINATION       1.00      0.95      0.98        43
          GOV_ATTACK_ON_CIVILIANS       0.55      0.58      0.57        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.76      0.69      0.72       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.50      0.58      0.54       200
                            OTHER       0.16      0.46      0.23       291
                             RIOT       0.75      0.64      0.69       443
                        TERRORISM       0.74      0.45      0.56       872
               THREAT_OF_VIOLENCE       0.00      0.00      0.00        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.80      0.78      0.79       567

                         accuracy                           0.66      4495
                        macro avg       0.63      0.62      0.61      4495
                     weighted avg       0.74      0.66      0.68      4495

```

### MANIFESTOS — Structured codebook

```
                                 precision    recall  f1-score   support

           AGRICULTURE_POSITIVE       0.00      0.00      0.00        42
   ANTI-GROWTH_ECONOMY_POSITIVE       0.00      0.00      0.00         8
                ANTI-IMPERALISM       1.00      1.00      1.00         1
      CIVIC_MINDEDNESS_POSITIVE       0.00      0.00      0.00         9
          CONSTITUTION_NEGATIVE       0.50      0.29      0.36         7
          CONSTITUTION_POSITIVE       0.50      1.00      0.67         1
             CONTROLLED_ECONOMY       0.00      0.00      0.00         4
      CORPORATISM/MIXED_ECONOMY       0.00      0.00      0.00         1
               CULTURE_POSITIVE       0.76      0.78      0.77        32
               DECENTRALISATION       0.51      0.87      0.64        31
                      DEMOCRACY       0.00      0.00      0.00        55
                 ECONOMIC_GOALS       0.12      0.38      0.18        13
       ECONOMIC_GROWTH_POSITIVE       0.42      0.28      0.33        36
             ECONOMIC_ORTHODOXY       0.54      0.68      0.60        19
              ECONOMIC_PLANNING       0.25      1.00      0.40         1
             EDUCATION_NEGATIVE       0.00      0.00      0.00         1
             EDUCATION_POSITIVE       0.55      0.74      0.63        62
      ENVIRONMENTALISM_POSITIVE       0.75      0.66      0.70        94
              EQUALITY_POSITIVE       0.60      0.33      0.42        92
                EUROPE_NEGATIVE       1.00      0.60      0.75         5
                EUROPE_POSITIVE       0.67      0.77      0.71        13
       FOREIGN_SPECIAL_POSITIVE       0.67      0.15      0.25        13
       FREEDOM_AND_HUMAN_RIGHTS       0.56      0.45      0.50        40
            FREE_MARKET_ECONOMY       0.29      0.40      0.33         5
           GOV-ADMIN_EFFICIENCY       0.29      0.64      0.40        39
                     INCENTIVES       0.23      0.33      0.27        24
      INTERNATIONALISM_NEGATIVE       0.00      0.00      0.00         2
      INTERNATIONALISM_POSITIVE       0.58      0.50      0.54        44
         LABOUR_GROUPS_POSITIVE       0.77      0.34      0.48        29
         LAW_AND_ORDER_POSITIVE       0.68      0.68      0.68        57
              MARKET_REGULATION       0.58      0.35      0.44        54
  MIDDLE_CLASS_AND_PROF._GROUPS       0.00      0.00      0.00         2
              MILITARY_NEGATIVE       0.75      1.00      0.86         3
              MILITARY_POSITIVE       0.64      0.84      0.73        19
                MINORITY_GROUPS       0.00      0.00      0.00        15
      MULTICULTURALISM_NEGATIVE       0.00      0.00      0.00         3
      MULTICULTURALISM_POSITIVE       0.75      0.21      0.33        14
                             NA       0.00      0.00      0.00         0
                NATIONALISATION       0.50      0.14      0.22         7
  NATIONAL_WAY_OF_LIFE_NEGATIVE       0.00      0.00      0.00         4
  NATIONAL_WAY_OF_LIFE_POSITIVE       0.00      0.00      0.00        18
NON-ECONOMIC_DEMOGRAPHIC_GROUPS       0.00      0.00      0.00        33
                          PEACE       0.67      0.50      0.57         8
            POLITICAL_AUTHORITY       0.50      0.02      0.04        44
           POLITICAL_CORRUPTION       0.25      0.83      0.38         6
         PROTECTIONISM_NEGATIVE       1.00      0.44      0.62         9
         PROTECTIONISM_POSITIVE       0.40      0.33      0.36         6
  TECHNOLOGY_AND_INFRASTRUCTURE       0.55      0.63      0.59        73
  TRADITIONAL_MORALITY_NEGATIVE       0.00      0.00      0.00         4
  TRADITIONAL_MORALITY_POSITIVE       0.00      0.00      0.00         7
               WELFARE_NEGATIVE       0.00      0.00      0.00         2
               WELFARE_POSITIVE       0.62      0.74      0.67       136

                       accuracy                           0.45      1247
                      macro avg       0.37      0.36      0.34      1247
                   weighted avg       0.49      0.45      0.44      1247

```

### MANIFESTOS — Original codebook

```
                                 precision    recall  f1-score   support

           AGRICULTURE_POSITIVE       0.92      0.29      0.44        42
   ANTI-GROWTH_ECONOMY_POSITIVE       0.00      0.00      0.00         8
                ANTI-IMPERALISM       0.50      1.00      0.67         1
      CIVIC_MINDEDNESS_POSITIVE       0.29      0.22      0.25         9
          CONSTITUTION_NEGATIVE       0.67      0.29      0.40         7
          CONSTITUTION_POSITIVE       0.20      1.00      0.33         1
             CONTROLLED_ECONOMY       0.00      0.00      0.00         4
      CORPORATISM/MIXED_ECONOMY       0.50      1.00      0.67         1
               CULTURE_POSITIVE       0.82      0.72      0.77        32
               DECENTRALISATION       0.49      0.77      0.60        31
                      DEMOCRACY       1.00      0.05      0.10        55
                 ECONOMIC_GOALS       0.12      0.31      0.18        13
       ECONOMIC_GROWTH_POSITIVE       0.50      0.39      0.44        36
             ECONOMIC_ORTHODOXY       0.68      0.68      0.68        19
              ECONOMIC_PLANNING       0.11      1.00      0.20         1
             EDUCATION_NEGATIVE       0.00      0.00      0.00         1
             EDUCATION_POSITIVE       0.59      0.68      0.63        62
      ENVIRONMENTALISM_POSITIVE       0.77      0.62      0.69        94
              EQUALITY_POSITIVE       0.66      0.32      0.43        92
                EUROPE_NEGATIVE       0.67      0.40      0.50         5
                EUROPE_POSITIVE       0.58      0.85      0.69        13
       FOREIGN_SPECIAL_POSITIVE       0.56      0.38      0.45        13
       FREEDOM_AND_HUMAN_RIGHTS       0.58      0.35      0.44        40
            FREE_MARKET_ECONOMY       0.40      0.40      0.40         5
           GOV-ADMIN_EFFICIENCY       0.31      0.67      0.42        39
                     INCENTIVES       0.17      0.29      0.21        24
      INTERNATIONALISM_NEGATIVE       0.00      0.00      0.00         2
      INTERNATIONALISM_POSITIVE       0.48      0.57      0.52        44
         LABOUR_GROUPS_POSITIVE       0.62      0.52      0.57        29
         LAW_AND_ORDER_POSITIVE       0.73      0.61      0.67        57
              MARKET_REGULATION       0.63      0.31      0.42        54
  MIDDLE_CLASS_AND_PROF._GROUPS       0.50      1.00      0.67         2
              MILITARY_NEGATIVE       0.50      0.33      0.40         3
              MILITARY_POSITIVE       0.71      0.89      0.79        19
                MINORITY_GROUPS       0.00      0.00      0.00        15
      MULTICULTURALISM_NEGATIVE       0.00      0.00      0.00         3
      MULTICULTURALISM_POSITIVE       0.40      0.29      0.33        14
                             NA       0.00      0.00      0.00         0
                NATIONALISATION       1.00      0.43      0.60         7
  NATIONAL_WAY_OF_LIFE_NEGATIVE       0.00      0.00      0.00         4
  NATIONAL_WAY_OF_LIFE_POSITIVE       0.00      0.00      0.00        18
NON-ECONOMIC_DEMOGRAPHIC_GROUPS       0.25      0.03      0.05        33
                          PEACE       0.45      0.62      0.53         8
            POLITICAL_AUTHORITY       0.50      0.07      0.12        44
           POLITICAL_CORRUPTION       0.19      0.83      0.31         6
         PROTECTIONISM_NEGATIVE       1.00      0.33      0.50         9
         PROTECTIONISM_POSITIVE       0.14      0.17      0.15         6
  TECHNOLOGY_AND_INFRASTRUCTURE       0.61      0.62      0.61        73
  TRADITIONAL_MORALITY_NEGATIVE       0.00      0.00      0.00         4
  TRADITIONAL_MORALITY_POSITIVE       1.00      0.14      0.25         7
               WELFARE_NEGATIVE       0.00      0.00      0.00         2
               WELFARE_POSITIVE       0.65      0.65      0.65       136

                       accuracy                           0.46      1247
                      macro avg       0.43      0.41      0.36      1247
                   weighted avg       0.59      0.46      0.47      1247

```

## Label Distribution Analysis

### BFRS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| ASSASSINATION | 1434 | 1027 | -407 |
| ATTACK_ON_STATE | 192 | 196 | +4 |
| CONVENTIONAL_ATTACK_ON_GOV_FORCES | 152 | 352 | +200 |
| DRONE_ASSASSINATION | 43 | 37 | -6 |
| GOV_ATTACK_ON_CIVILIANS | 90 | 91 | +1 |
| GOV_ATTACK_ON_NONSTATE_COMBATANTS | 181 | 140 | -41 |
| GUERILLA_ATTACK_ON_GOV_FORCES | 200 | 153 | -47 |
| OTHER | 291 | 1028 | +737 |
| RIOT | 443 | 478 | +35 |
| TERRORISM | 872 | 465 | -407 |
| THREAT_OF_VIOLENCE | 30 | 26 | -4 |
| VIOLENT_POLITICAL_DEMONSTRATION | 567 | 502 | -65 |

### MANIFESTOS — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| AGRICULTURE_POSITIVE | 42 | 0 | -42 |
| ANTI-GROWTH_ECONOMY_POSITIVE | 8 | 1 | -7 |
| ANTI-IMPERALISM | 1 | 1 | +0 |
| CIVIC_MINDEDNESS_POSITIVE | 9 | 2 | -7 |
| CONSTITUTION_NEGATIVE | 7 | 4 | -3 |
| CONSTITUTION_POSITIVE | 1 | 2 | +1 |
| CONTROLLED_ECONOMY | 4 | 3 | -1 |
| CORPORATISM/MIXED_ECONOMY | 1 | 1 | +0 |
| CULTURE_POSITIVE | 32 | 33 | +1 |
| DECENTRALISATION | 31 | 53 | +22 |
| DEMOCRACY | 55 | 0 | -55 |
| ECONOMIC_GOALS | 13 | 42 | +29 |
| ECONOMIC_GROWTH_POSITIVE | 36 | 24 | -12 |
| ECONOMIC_ORTHODOXY | 19 | 24 | +5 |
| ECONOMIC_PLANNING | 1 | 4 | +3 |
| EDUCATION_NEGATIVE | 1 | 3 | +2 |
| EDUCATION_POSITIVE | 62 | 83 | +21 |
| ENVIRONMENTALISM_POSITIVE | 94 | 83 | -11 |
| EQUALITY_POSITIVE | 92 | 50 | -42 |
| EUROPE_NEGATIVE | 5 | 3 | -2 |
| EUROPE_POSITIVE | 13 | 15 | +2 |
| FOREIGN_SPECIAL_POSITIVE | 13 | 3 | -10 |
| FREEDOM_AND_HUMAN_RIGHTS | 40 | 32 | -8 |
| FREE_MARKET_ECONOMY | 5 | 7 | +2 |
| GOV-ADMIN_EFFICIENCY | 39 | 87 | +48 |
| INCENTIVES | 24 | 35 | +11 |
| INTERNATIONALISM_NEGATIVE | 2 | 4 | +2 |
| INTERNATIONALISM_POSITIVE | 44 | 38 | -6 |
| LABOUR_GROUPS_POSITIVE | 29 | 13 | -16 |
| LAW_AND_ORDER_POSITIVE | 57 | 57 | +0 |
| MARKET_REGULATION | 54 | 33 | -21 |
| MIDDLE_CLASS_AND_PROF._GROUPS | 2 | 0 | -2 |
| MILITARY_NEGATIVE | 3 | 4 | +1 |
| MILITARY_POSITIVE | 19 | 25 | +6 |
| MINORITY_GROUPS | 15 | 3 | -12 |
| MULTICULTURALISM_NEGATIVE | 3 | 0 | -3 |
| MULTICULTURALISM_POSITIVE | 14 | 4 | -10 |
| NA | 0 | 178 | +178 |
| NATIONALISATION | 7 | 2 | -5 |
| NATIONAL_WAY_OF_LIFE_NEGATIVE | 4 | 0 | -4 |
| NATIONAL_WAY_OF_LIFE_POSITIVE | 18 | 0 | -18 |
| NON-ECONOMIC_DEMOGRAPHIC_GROUPS | 33 | 1 | -32 |
| PEACE | 8 | 6 | -2 |
| POLITICAL_AUTHORITY | 44 | 2 | -42 |
| POLITICAL_CORRUPTION | 6 | 20 | +14 |
| PROTECTIONISM_NEGATIVE | 9 | 4 | -5 |
| PROTECTIONISM_POSITIVE | 6 | 5 | -1 |
| TECHNOLOGY_AND_INFRASTRUCTURE | 73 | 83 | +10 |
| TRADITIONAL_MORALITY_NEGATIVE | 4 | 0 | -4 |
| TRADITIONAL_MORALITY_POSITIVE | 7 | 1 | -6 |
| WELFARE_NEGATIVE | 2 | 8 | +6 |
| WELFARE_POSITIVE | 136 | 161 | +25 |

## Summary

### Key Findings

- **BFRS**: gpt-5.4-nano achieves F1=0.67, which is 0.10 higher than the best paper result (0.57).
- **MANIFESTOS**: gpt-5.4-nano achieves F1=0.44, which is 0.25 higher than the best paper result (0.19).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-5.4-nano`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
