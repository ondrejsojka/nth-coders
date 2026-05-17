# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-20 10:56
**Model:** `allenai/olmo-3.1-32b-think`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-think | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (think_base) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (think_base) | 17 | **52.9%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (think_base) | 17 | **64.7%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (think_base) | 17 | **41.2%** | 37.9% | 38.2% | 94% |
| Frames II (US Congress, 14 classes) (think_base) | 17 | **41.2%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (think_base) | 17 | **76.5%** | 76.8% | 78.7% | 94% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (think_base)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution) (think_base)

```
              precision    recall  f1-score   support

     neutral       0.22      0.67      0.33         3
     problem       0.67      0.40      0.50         5
    solution       1.00      0.56      0.71         9

    accuracy                           0.53        17
   macro avg       0.63      0.54      0.52        17
weighted avg       0.76      0.53      0.58        17

```

### Topics (6 classes) (think_base)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.40      0.57         5
PLATFORM POLICIES       0.00      0.00      0.00         1
      SECTION 230       0.57      1.00      0.73         8
        TRUMP BAN       1.00      0.33      0.50         3

         accuracy                           0.65        17
        macro avg       0.64      0.43      0.45        17
     weighted avg       0.74      0.65      0.60        17

```

### Frames II (Content Mod., 14 classes) (think_base)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         0
 EXTERNAL REGULATION AND REPUTATION       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       1.00      0.50      0.67         2
                              OTHER       0.00      0.00      0.00         0
 POLICY PRESCRIPTION AND EVALUATION       0.86      0.46      0.60        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0
                           UNPARSED       0.00      0.00      0.00         0

                           accuracy                           0.41        17
                          macro avg       0.17      0.09      0.12        17
                       weighted avg       0.77      0.41      0.54        17

```

### Frames II (US Congress, 14 classes) (think_base)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       1.00      0.50      0.67         4
                              OTHER       0.50      0.33      0.40         3
 POLICY PRESCRIPTION AND EVALUATION       0.60      0.75      0.67         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.41        17
                          macro avg       0.31      0.26      0.27        17
                       weighted avg       0.52      0.41      0.44        17

```

### Stance (Section 230) (think_base)

```
              precision    recall  f1-score   support

    UNPARSED       0.00      0.00      0.00         0
    negative       0.83      0.62      0.71         8
     neutral       0.75      0.86      0.80         7
    positive       1.00      1.00      1.00         2

    accuracy                           0.76        17
   macro avg       0.65      0.62      0.63        17
weighted avg       0.82      0.76      0.78        17

```

## Label Distribution Analysis
