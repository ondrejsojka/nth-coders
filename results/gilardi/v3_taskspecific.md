# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 12:53
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (v3_taskspecific) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (v3_taskspecific) | 17 | **29.4%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (v3_taskspecific) | 17 | **88.2%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (v3_taskspecific) | 17 | **17.6%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (v3_taskspecific) | 17 | **29.4%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (v3_taskspecific) | 17 | **94.1%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (v3_taskspecific)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution) (v3_taskspecific)

```
              precision    recall  f1-score   support

     neutral       0.17      0.67      0.27         3
     problem       0.33      0.20      0.25         5
    solution       1.00      0.22      0.36         9

    accuracy                           0.29        17
   macro avg       0.50      0.36      0.29        17
weighted avg       0.66      0.29      0.31        17

```

### Topics (6 classes) (v3_taskspecific)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.60      0.75         5
            OTHER       0.00      0.00      0.00         0
PLATFORM POLICIES       0.50      1.00      0.67         1
      SECTION 230       1.00      1.00      1.00         8
        TRUMP BAN       1.00      1.00      1.00         3

         accuracy                           0.88        17
        macro avg       0.70      0.72      0.68        17
     weighted avg       0.97      0.88      0.91        17

```

### Frames II (Content Mod., 14 classes) (v3_taskspecific)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         0
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         2
 POLICY PRESCRIPTION AND EVALUATION       0.75      0.23      0.35        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.18        17
                          macro avg       0.08      0.03      0.04        17
                       weighted avg       0.57      0.18      0.27        17

```

### Frames II (US Congress, 14 classes) (v3_taskspecific)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       0.75      0.75      0.75         4
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.50      0.25      0.33         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.29        17
                          macro avg       0.23      0.20      0.21        17
                       weighted avg       0.35      0.29      0.31        17

```

### Stance (Section 230) (v3_taskspecific)

```
              precision    recall  f1-score   support

    negative       0.89      1.00      0.94         8
     neutral       1.00      1.00      1.00         7
    positive       1.00      0.50      0.67         2

    accuracy                           0.94        17
   macro avg       0.96      0.83      0.87        17
weighted avg       0.95      0.94      0.93        17

```

## Label Distribution Analysis
