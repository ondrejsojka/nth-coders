# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-05-14 19:24
**Model:** `gpt-5.5`
**Backend:** codex_chatgpt (`https://chatgpt.com/backend-api/codex/responses`)
**Temperature:** 0.6, **top_p:** N/A

## Accuracy Comparison (cf. Figure 1)

| Task | N | gpt-5.5 | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames II (Content Mod., 14 classes) (gpt55_adddev_v1) | 50 | **76.0%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (gpt55_adddev_v1) | 50 | **48.0%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Frames II (Content Mod., 14 classes) (gpt55_adddev_v1)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         2
                            ECONOMY       0.00      0.00      0.00         1
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.50      0.50      0.50         2
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         1
                              OTHER       0.50      1.00      0.67         1
 POLICY PRESCRIPTION AND EVALUATION       0.81      0.92      0.86        37
                          POLITICAL       0.00      0.00      0.00         3
                     PUBLIC OPINION       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         1

                           accuracy                           0.76        50
                          macro avg       0.26      0.31      0.28        50
                       weighted avg       0.67      0.76      0.71        50

```

### Frames II (US Congress, 14 classes) (gpt55_adddev_v1)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.33      1.00      0.50         1
CONSTITUTIONALITY AND JURISPRUDENCE       0.50      0.50      0.50         2
                  CULTURAL IDENTITY       0.00      0.00      0.00         1
                            ECONOMY       1.00      0.43      0.60         7
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.33      1.00      0.50         1
                  HEALTH AND SAFETY       0.80      0.50      0.62         8
   LAW AND ORDER, CRIME AND JUSTICE       1.00      0.33      0.50         3
                           MORALITY       0.00      0.00      0.00         4
                              OTHER       0.57      0.67      0.62         6
 POLICY PRESCRIPTION AND EVALUATION       0.33      0.88      0.48         8
                          POLITICAL       0.50      0.33      0.40         3
                     PUBLIC OPINION       1.00      0.50      0.67         2
                    QUALITY OF LIFE       0.00      0.00      0.00         2
               SECURITY AND DEFENSE       0.00      0.00      0.00         1

                           accuracy                           0.48        50
                          macro avg       0.42      0.41      0.36        50
                       weighted avg       0.55      0.48      0.45        50

```

## Label Distribution Analysis
