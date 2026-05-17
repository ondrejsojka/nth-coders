# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 12:58
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (v4_lowtemp) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (v4_lowtemp) | 17 | **35.3%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (v4_lowtemp) | 17 | **88.2%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (v4_lowtemp) | 17 | **47.1%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (v4_lowtemp) | 17 | **47.1%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (v4_lowtemp) | 17 | **76.5%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (v4_lowtemp)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution) (v4_lowtemp)

```
              precision    recall  f1-score   support

     neutral       0.17      0.67      0.27         3
     problem       0.67      0.40      0.50         5
    solution       1.00      0.22      0.36         9

    accuracy                           0.35        17
   macro avg       0.61      0.43      0.38        17
weighted avg       0.75      0.35      0.39        17

```

### Topics (6 classes) (v4_lowtemp)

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

### Frames II (Content Mod., 14 classes) (v4_lowtemp)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
   LAW AND ORDER, CRIME AND JUSTICE       0.33      1.00      0.50         1
                           MORALITY       1.00      0.50      0.67         2
                              OTHER       0.00      0.00      0.00         0
 POLICY PRESCRIPTION AND EVALUATION       1.00      0.46      0.63        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.47        17
                          macro avg       0.33      0.28      0.26        17
                       weighted avg       0.90      0.47      0.59        17

```

### Frames II (US Congress, 14 classes) (v4_lowtemp)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       1.00      1.00      1.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       0.75      0.75      0.75         4
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.80      1.00      0.89         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.47        17
                          macro avg       0.26      0.28      0.26        17
                       weighted avg       0.42      0.47      0.44        17

```

### Stance (Section 230) (v4_lowtemp)

```
              precision    recall  f1-score   support

    negative       0.70      0.88      0.78         8
     neutral       0.83      0.71      0.77         7
    positive       1.00      0.50      0.67         2

    accuracy                           0.76        17
   macro avg       0.84      0.70      0.74        17
weighted avg       0.79      0.76      0.76        17

```

## Label Distribution Analysis
