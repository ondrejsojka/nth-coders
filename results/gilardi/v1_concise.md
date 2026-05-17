# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 12:43
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (v1_concise) | 17 | **88.2%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (v1_concise) | 17 | **41.2%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (v1_concise) | 17 | **82.4%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) (v1_concise) | 17 | **11.8%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) (v1_concise) | 17 | **17.6%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) (v1_concise) | 17 | **64.7%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (v1_concise)

```
              precision    recall  f1-score   support

  irrelevant       0.90      0.90      0.90        10
    relevant       0.86      0.86      0.86         7

    accuracy                           0.88        17
   macro avg       0.88      0.88      0.88        17
weighted avg       0.88      0.88      0.88        17

```

### Frames I (Problem/Solution) (v1_concise)

```
              precision    recall  f1-score   support

     neutral       0.25      0.67      0.36         3
     problem       0.43      0.60      0.50         5
    solution       1.00      0.22      0.36         9

    accuracy                           0.41        17
   macro avg       0.56      0.50      0.41        17
weighted avg       0.70      0.41      0.40        17

```

### Topics (6 classes) (v1_concise)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.80      0.89         5
            OTHER       0.00      0.00      0.00         0
PLATFORM POLICIES       0.00      0.00      0.00         1
      SECTION 230       1.00      1.00      1.00         8
        TRUMP BAN       1.00      0.67      0.80         3

         accuracy                           0.82        17
        macro avg       0.60      0.49      0.54        17
     weighted avg       0.94      0.82      0.87        17

```

### Frames II (Content Mod., 14 classes) (v1_concise)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         2
 POLICY PRESCRIPTION AND EVALUATION       0.50      0.15      0.24        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.12        17
                          macro avg       0.06      0.02      0.03        17
                       weighted avg       0.38      0.12      0.18        17

```

### Frames II (US Congress, 14 classes) (v1_concise)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       1.00      0.50      0.67         4
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         0
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.33      0.25      0.29         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.18        17
                          macro avg       0.13      0.07      0.10        17
                       weighted avg       0.31      0.18      0.22        17

```

### Stance (Section 230) (v1_concise)

```
              precision    recall  f1-score   support

    negative       0.67      0.75      0.71         8
     neutral       0.80      0.57      0.67         7
    positive       0.33      0.50      0.40         2

    accuracy                           0.65        17
   macro avg       0.60      0.61      0.59        17
weighted avg       0.68      0.65      0.65        17

```

## Label Distribution Analysis
