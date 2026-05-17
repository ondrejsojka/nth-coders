# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-05-14 19:16
**Model:** `gpt-5.5`
**Backend:** codex_chatgpt (`https://chatgpt.com/backend-api/codex/responses`)
**Temperature:** 0.6, **top_p:** N/A

## Accuracy Comparison (cf. Figure 1)

| Task | N | gpt-5.5 | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames II (Content Mod., 14 classes) (gpt55_adddev_v0) | 50 | **46.0%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (gpt55_adddev_v0) | 50 | **42.0%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Frames II (Content Mod., 14 classes) (gpt55_adddev_v0)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.14      1.00      0.25         2
                            ECONOMY       1.00      1.00      1.00         1
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.50      0.50      0.50         2
                  HEALTH AND SAFETY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         1
                              OTHER       0.00      0.00      0.00         1
 POLICY PRESCRIPTION AND EVALUATION       0.89      0.46      0.61        37
                          POLITICAL       0.20      0.33      0.25         3
                     PUBLIC OPINION       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.50      1.00      0.67         1

                           accuracy                           0.46        50
                          macro avg       0.25      0.33      0.25        50
                       weighted avg       0.73      0.46      0.53        50

```

### Frames II (US Congress, 14 classes) (gpt55_adddev_v0)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.33      1.00      0.50         1
CONSTITUTIONALITY AND JURISPRUDENCE       0.40      1.00      0.57         2
                  CULTURAL IDENTITY       1.00      1.00      1.00         1
                            ECONOMY       0.62      0.71      0.67         7
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.25      1.00      0.40         1
                  HEALTH AND SAFETY       0.75      0.38      0.50         8
   LAW AND ORDER, CRIME AND JUSTICE       0.67      0.67      0.67         3
                           MORALITY       0.25      0.25      0.25         4
                              OTHER       0.00      0.00      0.00         6
 POLICY PRESCRIPTION AND EVALUATION       0.29      0.25      0.27         8
                          POLITICAL       0.14      0.33      0.20         3
                     PUBLIC OPINION       1.00      0.50      0.67         2
                    QUALITY OF LIFE       0.00      0.00      0.00         2
               SECURITY AND DEFENSE       0.50      1.00      0.67         1

                           accuracy                           0.42        50
                          macro avg       0.41      0.54      0.42        50
                       weighted avg       0.42      0.42      0.39        50

```

## Label Distribution Analysis
