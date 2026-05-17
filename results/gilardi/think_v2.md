# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-20 11:13
**Model:** `allenai/olmo-3.1-32b-think`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-think | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (think_v2) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (think_v2) | 17 | **17.6%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (think_v2) | 17 | **47.1%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (think_v2) | 17 | **17.6%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (think_v2) | 17 | **11.8%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (think_v2) | 17 | **17.6%** | 76.8% | 78.7% | 71% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (think_v2)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution) (think_v2)

```
              precision    recall  f1-score   support

     neutral       0.18      1.00      0.30         3
     problem       0.00      0.00      0.00         5
    solution       0.00      0.00      0.00         9

    accuracy                           0.18        17
   macro avg       0.06      0.33      0.10        17
weighted avg       0.03      0.18      0.05        17

```

### Topics (6 classes) (think_v2)

```
                   precision    recall  f1-score   support

       COMPLAINTS       0.00      0.00      0.00         5
PLATFORM POLICIES       0.00      0.00      0.00         1
      SECTION 230       0.47      1.00      0.64         8
        TRUMP BAN       0.00      0.00      0.00         3

         accuracy                           0.47        17
        macro avg       0.12      0.25      0.16        17
     weighted avg       0.22      0.47      0.30        17

```

### Frames II (Content Mod., 14 classes) (think_v2)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.08      1.00      0.14         1
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         2
 POLICY PRESCRIPTION AND EVALUATION       0.50      0.15      0.24        13

                           accuracy                           0.18        17
                          macro avg       0.14      0.29      0.09        17
                       weighted avg       0.39      0.18      0.19        17

```

### Frames II (US Congress, 14 classes) (think_v2)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.09      1.00      0.17         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       0.00      0.00      0.00         4
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.25      0.25      0.25         4
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.12        17
                          macro avg       0.04      0.16      0.05        17
                       weighted avg       0.06      0.12      0.07        17

```

### Stance (Section 230) (think_v2)

```
              precision    recall  f1-score   support

    UNPARSED       0.00      0.00      0.00         0
    negative       0.00      0.00      0.00         8
     neutral       0.27      0.43      0.33         7
    positive       0.00      0.00      0.00         2

    accuracy                           0.18        17
   macro avg       0.07      0.11      0.08        17
weighted avg       0.11      0.18      0.14        17

```

## Label Distribution Analysis
