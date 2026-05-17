# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 13:00
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames I (Problem/Solution) (v5_taskguide) | 17 | **52.9%** | 56.5% | 57.0% | 100% |
| Frames II (US Congress, 14 classes) (v5_taskguide) | 17 | **35.3%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Frames I (Problem/Solution) (v5_taskguide)

```
              precision    recall  f1-score   support

     neutral       0.25      0.67      0.36         3
     problem       0.50      0.40      0.44         5
    solution       1.00      0.56      0.71         9

    accuracy                           0.53        17
   macro avg       0.58      0.54      0.51        17
weighted avg       0.72      0.53      0.57        17

```

### Frames II (US Congress, 14 classes) (v5_taskguide)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       1.00      0.75      0.86         4
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.67      0.50      0.57         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.35        17
                          macro avg       0.27      0.23      0.24        17
                       weighted avg       0.45      0.35      0.39        17

```

## Label Distribution Analysis
