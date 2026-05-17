# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 14:55
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (full_v6) | 2383 | **80.4%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (full_v6) | 1091 | **58.8%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (full_v6) | 611 | **82.7%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (full_v6) | 311 | **44.4%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (full_v6) | 1405 | **42.1%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (full_v6) | 790 | **73.2%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (full_v6)

```
              precision    recall  f1-score   support

    UNPARSED       0.00      0.00      0.00         0
  irrelevant       0.76      0.94      0.84      1292
    relevant       0.91      0.64      0.75      1091

    accuracy                           0.80      2383
   macro avg       0.56      0.53      0.53      2383
weighted avg       0.83      0.80      0.80      2383

```

### Frames I (Problem/Solution) (full_v6)

```
              precision    recall  f1-score   support

     neutral       0.43      0.68      0.53       334
     problem       0.60      0.56      0.58       378
    solution       0.96      0.54      0.69       379

    accuracy                           0.59      1091
   macro avg       0.66      0.59      0.60      1091
weighted avg       0.67      0.59      0.60      1091

```

### Topics (6 classes) (full_v6)

```
                   precision    recall  f1-score   support

       COMPLAINTS       0.76      0.38      0.51       103
            OTHER       0.00      0.00      0.00         0
PLATFORM POLICIES       0.65      0.62      0.63        50
      SECTION 230       0.98      0.98      0.98       293
        TRUMP BAN       0.95      0.92      0.94       159
  TWITTER SUPPORT       0.67      0.33      0.44         6

         accuracy                           0.83       611
        macro avg       0.67      0.54      0.58       611
     weighted avg       0.90      0.83      0.85       611

```

### Frames II (Content Mod., 14 classes) (full_v6)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.37      0.58      0.45        19
                  CULTURAL IDENTITY       0.00      0.00      0.00         0
                            ECONOMY       0.00      0.00      0.00         2
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         1
              FAIRNESS AND EQUALITY       0.80      0.34      0.48        35
                  HEALTH AND SAFETY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.11      0.58      0.19        12
                           MORALITY       0.33      0.33      0.33         6
                              OTHER       0.00      0.00      0.00         4
 POLICY PRESCRIPTION AND EVALUATION       0.88      0.44      0.58       208
                          POLITICAL       0.21      0.75      0.33        20
                     PUBLIC OPINION       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         4

                           accuracy                           0.44       311
                          macro avg       0.18      0.20      0.16       311
                       weighted avg       0.72      0.44      0.51       311

```

### Frames II (US Congress, 14 classes) (full_v6)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.11      0.45      0.17        20
CONSTITUTIONALITY AND JURISPRUDENCE       0.41      0.61      0.49        23
                  CULTURAL IDENTITY       0.15      0.50      0.23        10
                            ECONOMY       0.63      0.61      0.62       160
 EXTERNAL REGULATION AND REPUTATION       0.84      0.31      0.45        68
              FAIRNESS AND EQUALITY       0.33      0.58      0.42        50
                  HEALTH AND SAFETY       0.68      0.54      0.60       217
   LAW AND ORDER, CRIME AND JUSTICE       0.29      0.55      0.38        33
                           MORALITY       0.35      0.26      0.30        92
                              OTHER       0.66      0.14      0.23       175
 POLICY PRESCRIPTION AND EVALUATION       0.54      0.39      0.46       330
                          POLITICAL       0.22      0.70      0.33        92
                     PUBLIC OPINION       0.00      0.00      0.00         7
                    QUALITY OF LIFE       0.12      0.21      0.15        33
               SECURITY AND DEFENSE       0.55      0.33      0.41        95

                           accuracy                           0.42      1405
                          macro avg       0.39      0.41      0.35      1405
                       weighted avg       0.53      0.42      0.43      1405

```

### Stance (Section 230) (full_v6)

```
              precision    recall  f1-score   support

    negative       0.72      0.73      0.72       332
     neutral       0.77      0.76      0.77       421
    positive       0.38      0.43      0.41        37

    accuracy                           0.73       790
   macro avg       0.63      0.64      0.63       790
weighted avg       0.73      0.73      0.73       790

```

## Label Distribution Analysis
