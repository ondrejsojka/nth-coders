# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-20 11:04
**Model:** `allenai/olmo-3.1-32b-think`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-think | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (think_v1) | 17 | **76.5%** | 72.8% | 70.2% | 82% |
| Frames I (Problem/Solution) (think_v1) | 17 | **52.9%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (think_v1) | 17 | **88.2%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (think_v1) | 17 | **47.1%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (think_v1) | 17 | **47.1%** | 58.4% | 58.5% | 94% |
| Stance (Section 230) (think_v1) | 17 | **82.4%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (think_v1)

```
              precision    recall  f1-score   support

    UNPARSED       0.00      0.00      0.00         0
  irrelevant       0.90      0.90      0.90        10
    relevant       1.00      0.57      0.73         7

    accuracy                           0.76        17
   macro avg       0.63      0.49      0.54        17
weighted avg       0.94      0.76      0.83        17

```

### Frames I (Problem/Solution) (think_v1)

```
              precision    recall  f1-score   support

     neutral       0.14      0.33      0.20         3
     problem       0.60      0.60      0.60         5
    solution       1.00      0.56      0.71         9

    accuracy                           0.53        17
   macro avg       0.58      0.50      0.50        17
weighted avg       0.73      0.53      0.59        17

```

### Topics (6 classes) (think_v1)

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

### Frames II (Content Mod., 14 classes) (think_v1)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                  CULTURAL IDENTITY       0.00      0.00      0.00         0
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.33      1.00      0.50         1
                           MORALITY       0.00      0.00      0.00         2
 POLICY PRESCRIPTION AND EVALUATION       0.88      0.54      0.67        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.47        17
                          macro avg       0.13      0.17      0.13        17
                       weighted avg       0.69      0.47      0.54        17

```

### Frames II (US Congress, 14 classes) (think_v1)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       0.67      0.50      0.57         4
                              OTHER       0.75      1.00      0.86         3
 POLICY PRESCRIPTION AND EVALUATION       1.00      0.50      0.67         4
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2
                           UNPARSED       0.00      0.00      0.00         0

                           accuracy                           0.47        17
                          macro avg       0.38      0.33      0.34        17
                       weighted avg       0.58      0.47      0.50        17

```

### Stance (Section 230) (think_v1)

```
              precision    recall  f1-score   support

    negative       1.00      0.62      0.77         8
     neutral       0.70      1.00      0.82         7
    positive       1.00      1.00      1.00         2

    accuracy                           0.82        17
   macro avg       0.90      0.88      0.86        17
weighted avg       0.88      0.82      0.82        17

```

## Label Distribution Analysis
