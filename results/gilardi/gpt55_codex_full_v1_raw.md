# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-05-14 17:02
**Model:** `gpt-5.5`
**Backend:** codex_chatgpt (`https://chatgpt.com/backend-api/codex/responses`)
**Temperature:** 0.6, **top_p:** N/A

## Accuracy Comparison (cf. Figure 1)

| Task | N | gpt-5.5 | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames II (Content Mod., 14 classes) (gpt55_codex_full_v1) | 311 | **51.4%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (gpt55_codex_full_v1) | 1405 | **48.8%** | 58.4% | 58.5% | 100% |

## Per-Task Classification Reports

### Frames II (Content Mod., 14 classes) (gpt55_codex_full_v1)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.19      1.00      0.31        19
                  CULTURAL IDENTITY       0.00      0.00      0.00         0
                            ECONOMY       0.29      1.00      0.44         2
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.68      0.43      0.53        35
                  HEALTH AND SAFETY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.14      0.08      0.11        12
                           MORALITY       0.25      0.33      0.29         6
                              OTHER       0.00      0.00      0.00         4
 POLICY PRESCRIPTION AND EVALUATION       0.92      0.53      0.67       208
                          POLITICAL       0.64      0.45      0.53        20
                     PUBLIC OPINION       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.14      0.50      0.22         4

                           accuracy                           0.51       311
                          macro avg       0.22      0.29      0.21       311
                       weighted avg       0.76      0.51      0.58       311

```

### Frames II (US Congress, 14 classes) (gpt55_codex_full_v1)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.14      0.70      0.23        20
CONSTITUTIONALITY AND JURISPRUDENCE       0.31      0.78      0.44        23
                  CULTURAL IDENTITY       0.25      0.40      0.31        10
                            ECONOMY       0.62      0.72      0.67       160
 EXTERNAL REGULATION AND REPUTATION       0.66      0.37      0.47        68
              FAIRNESS AND EQUALITY       0.31      0.78      0.44        50
                  HEALTH AND SAFETY       0.66      0.67      0.66       217
   LAW AND ORDER, CRIME AND JUSTICE       0.32      0.73      0.45        33
                           MORALITY       0.29      0.29      0.29        92
                              OTHER       0.77      0.23      0.35       175
 POLICY PRESCRIPTION AND EVALUATION       0.61      0.42      0.50       330
                          POLITICAL       0.50      0.42      0.46        92
                     PUBLIC OPINION       0.31      0.57      0.40         7
                    QUALITY OF LIFE       0.14      0.09      0.11        33
               SECURITY AND DEFENSE       0.50      0.53      0.51        95

                           accuracy                           0.49      1405
                          macro avg       0.42      0.51      0.42      1405
                       weighted avg       0.56      0.49      0.49      1405

```

## Label Distribution Analysis
