# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-05-14 21:28
**Model:** `gpt-5.5`
**Backend:** codex_chatgpt (`https://chatgpt.com/backend-api/codex/responses`)
**Temperature:** 0.6, **top_p:** N/A

## Accuracy Comparison (cf. Figure 1)

| Task | N | gpt-5.5 | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames II (Content Mod., 14 classes) (gpt55_addfinal_v4) | 311 | **73.0%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (gpt55_addfinal_v4) | 1405 | **50.5%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Frames II (Content Mod., 14 classes) (gpt55_addfinal_v4)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.55      0.63      0.59        19
                            ECONOMY       0.20      0.50      0.29         2
 EXTERNAL REGULATION AND REPUTATION       0.50      1.00      0.67         1
              FAIRNESS AND EQUALITY       0.72      0.37      0.49        35
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00        12
                           MORALITY       0.07      0.17      0.10         6
                              OTHER       0.25      0.25      0.25         4
 POLICY PRESCRIPTION AND EVALUATION       0.85      0.90      0.87       208
                          POLITICAL       0.56      0.50      0.53        20
                     PUBLIC OPINION       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.33      0.25      0.29         4

                           accuracy                           0.73       311
                          macro avg       0.31      0.35      0.31       311
                       weighted avg       0.73      0.73      0.72       311

```

### Frames II (US Congress, 14 classes) (gpt55_addfinal_v4)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.17      0.50      0.26        20
CONSTITUTIONALITY AND JURISPRUDENCE       0.33      0.74      0.45        23
                  CULTURAL IDENTITY       0.38      0.30      0.33        10
                            ECONOMY       0.62      0.76      0.68       160
 EXTERNAL REGULATION AND REPUTATION       0.70      0.47      0.56        68
              FAIRNESS AND EQUALITY       0.36      0.70      0.48        50
                  HEALTH AND SAFETY       0.65      0.70      0.67       217
   LAW AND ORDER, CRIME AND JUSTICE       0.40      0.55      0.46        33
                           MORALITY       0.31      0.36      0.33        92
                              OTHER       0.44      0.49      0.46       175
 POLICY PRESCRIPTION AND EVALUATION       0.66      0.41      0.50       330
                          POLITICAL       0.47      0.39      0.43        92
                     PUBLIC OPINION       0.25      0.57      0.35         7
                    QUALITY OF LIFE       0.12      0.06      0.08        33
               SECURITY AND DEFENSE       0.46      0.29      0.36        95

                           accuracy                           0.51      1405
                          macro avg       0.42      0.49      0.43      1405
                       weighted avg       0.53      0.51      0.50      1405

```

## Label Distribution Analysis
