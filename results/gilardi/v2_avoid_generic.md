# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 12:48
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (v2_avoid_generic) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (v2_avoid_generic) | 17 | **29.4%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (v2_avoid_generic) | 17 | **88.2%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (v2_avoid_generic) | 17 | **41.2%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (v2_avoid_generic) | 17 | **29.4%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (v2_avoid_generic) | 17 | **70.6%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (v2_avoid_generic)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution) (v2_avoid_generic)

```
              precision    recall  f1-score   support

     neutral       0.09      0.33      0.14         3
     problem       0.50      0.40      0.44         5
    solution       1.00      0.22      0.36         9

    accuracy                           0.29        17
   macro avg       0.53      0.32      0.32        17
weighted avg       0.69      0.29      0.35        17

```

### Topics (6 classes) (v2_avoid_generic)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.60      0.75         5
PLATFORM POLICIES       0.33      1.00      0.50         1
      SECTION 230       1.00      1.00      1.00         8
        TRUMP BAN       1.00      1.00      1.00         3

         accuracy                           0.88        17
        macro avg       0.83      0.90      0.81        17
     weighted avg       0.96      0.88      0.90        17

```

### Frames II (Content Mod., 14 classes) (v2_avoid_generic)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.25      1.00      0.40         1
                           MORALITY       1.00      0.50      0.67         2
                              OTHER       0.00      0.00      0.00         0
 POLICY PRESCRIPTION AND EVALUATION       1.00      0.38      0.56        13
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.41        17
                          macro avg       0.28      0.24      0.20        17
                       weighted avg       0.90      0.41      0.53        17

```

### Frames II (US Congress, 14 classes) (v2_avoid_generic)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.50      1.00      0.67         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       1.00      0.75      0.86         4
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         0
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.25      0.25      0.25         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.29        17
                          macro avg       0.16      0.18      0.16        17
                       weighted avg       0.32      0.29      0.30        17

```

### Stance (Section 230) (v2_avoid_generic)

```
              precision    recall  f1-score   support

    negative       0.64      0.88      0.74         8
     neutral       0.80      0.57      0.67         7
    positive       1.00      0.50      0.67         2

    accuracy                           0.71        17
   macro avg       0.81      0.65      0.69        17
weighted avg       0.75      0.71      0.70        17

```

## Label Distribution Analysis
