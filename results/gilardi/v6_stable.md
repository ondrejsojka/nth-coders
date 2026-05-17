# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 13:07
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.2, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (v6_stable) | 50 | **78.0%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (v6_stable) | 50 | **58.0%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (v6_stable) | 50 | **86.0%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (v6_stable) | 50 | **46.0%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (v6_stable) | 50 | **50.0%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (v6_stable) | 50 | **62.0%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (v6_stable)

```
              precision    recall  f1-score   support

  irrelevant       0.76      0.89      0.82        28
    relevant       0.82      0.64      0.72        22

    accuracy                           0.78        50
   macro avg       0.79      0.76      0.77        50
weighted avg       0.79      0.78      0.77        50

```

### Frames I (Problem/Solution) (v6_stable)

```
              precision    recall  f1-score   support

     neutral       0.46      0.67      0.55        18
     problem       0.54      0.47      0.50        15
    solution       0.91      0.59      0.71        17

    accuracy                           0.58        50
   macro avg       0.64      0.57      0.59        50
weighted avg       0.64      0.58      0.59        50

```

### Topics (6 classes) (v6_stable)

```
                   precision    recall  f1-score   support

       COMPLAINTS       0.75      0.38      0.50         8
            OTHER       0.00      0.00      0.00         0
PLATFORM POLICIES       0.50      1.00      0.67         3
      SECTION 230       1.00      1.00      1.00        25
        TRUMP BAN       1.00      1.00      1.00        12
  TWITTER SUPPORT       0.00      0.00      0.00         2

         accuracy                           0.86        50
        macro avg       0.54      0.56      0.53        50
     weighted avg       0.89      0.86      0.86        50

```

### Frames II (Content Mod., 14 classes) (v6_stable)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.33      0.33      0.33         3
                            ECONOMY       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.50      0.20      0.29         5
   LAW AND ORDER, CRIME AND JUSTICE       0.11      1.00      0.20         1
                           MORALITY       1.00      0.33      0.50         3
                              OTHER       0.00      0.00      0.00         0
 POLICY PRESCRIPTION AND EVALUATION       0.88      0.44      0.59        34
                          POLITICAL       0.23      1.00      0.38         3
               SECURITY AND DEFENSE       0.50      1.00      0.67         1

                           accuracy                           0.46        50
                          macro avg       0.40      0.48      0.33        50
                       weighted avg       0.76      0.46      0.52        50

```

### Frames II (US Congress, 14 classes) (v6_stable)

```
                                     precision    recall  f1-score   support

             CAPACITY AND RESOURCES       0.00      0.00      0.00         0
CONSTITUTIONALITY AND JURISPRUDENCE       0.50      1.00      0.67         1
                  CULTURAL IDENTITY       0.25      1.00      0.40         1
                            ECONOMY       0.43      0.75      0.55         4
              FAIRNESS AND EQUALITY       0.50      0.25      0.33         4
                  HEALTH AND SAFETY       0.70      1.00      0.82         7
   LAW AND ORDER, CRIME AND JUSTICE       1.00      0.50      0.67         2
                           MORALITY       1.00      1.00      1.00         3
                              OTHER       1.00      0.38      0.55         8
 POLICY PRESCRIPTION AND EVALUATION       1.00      0.31      0.47        13
                          POLITICAL       0.11      0.50      0.18         2
                    QUALITY OF LIFE       0.00      0.00      0.00         1
               SECURITY AND DEFENSE       0.00      0.00      0.00         4

                           accuracy                           0.50        50
                          macro avg       0.50      0.51      0.43        50
                       weighted avg       0.71      0.50      0.51        50

```

### Stance (Section 230) (v6_stable)

```
              precision    recall  f1-score   support

    negative       0.60      0.86      0.71        21
     neutral       0.79      0.42      0.55        26
    positive       0.33      0.67      0.44         3

    accuracy                           0.62        50
   macro avg       0.57      0.65      0.57        50
weighted avg       0.68      0.62      0.61        50

```

## Label Distribution Analysis
