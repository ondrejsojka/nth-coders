# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 13:13
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Stance (Section 230) (v9_stanceguide) | 50 | **70.0%** | 76.8% | 78.7% | 100% |
| Frames II (US Congress, 14 classes) (v9_stanceguide) | 50 | **42.0%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Stance (Section 230) (v9_stanceguide)

```
              precision    recall  f1-score   support

    negative       0.72      0.62      0.67        21
     neutral       0.69      0.77      0.73        26
    positive       0.67      0.67      0.67         3

    accuracy                           0.70        50
   macro avg       0.69      0.68      0.69        50
weighted avg       0.70      0.70      0.70        50

```

### Frames II (US Congress, 14 classes) (v9_stanceguide)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.50      1.00      0.67         1
                  CULTURAL IDENTITY       1.00      1.00      1.00         1
                            ECONOMY       0.50      0.50      0.50         4
              FAIRNESS AND EQUALITY       0.67      0.50      0.57         4
                  HEALTH AND SAFETY       0.67      0.86      0.75         7
   LAW AND ORDER, CRIME AND JUSTICE       1.00      0.50      0.67         2
                           MORALITY       1.00      1.00      1.00         3
                              OTHER       1.00      0.12      0.22         8
 POLICY PRESCRIPTION AND EVALUATION       0.75      0.23      0.35        13
                          POLITICAL       0.08      0.50      0.14         2
                     PUBLIC OPINION       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         1
               SECURITY AND DEFENSE       0.00      0.00      0.00         4

                           accuracy                           0.42        50
                          macro avg       0.51      0.44      0.42        50
                       weighted avg       0.67      0.42      0.44        50

```

## Label Distribution Analysis
