# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 12:40
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) | 17 | **94.1%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) | 17 | **47.1%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) | 17 | **70.6%** | 60.9% | 61.8% | 100% |
| Frames II (Content Mod., 14 classes) | 17 | **29.4%** | 37.9% | 38.2% | 100% |
| Frames II (US Congress, 14 classes) | 17 | **17.6%** | 58.4% | 58.5% | 100% |
| Stance (Section 230) | 17 | **82.4%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Relevance (Content Mod.)

```
              precision    recall  f1-score   support

  irrelevant       0.91      1.00      0.95        10
    relevant       1.00      0.86      0.92         7

    accuracy                           0.94        17
   macro avg       0.95      0.93      0.94        17
weighted avg       0.95      0.94      0.94        17

```

### Frames I (Problem/Solution)

```
              precision    recall  f1-score   support

     neutral       0.25      0.67      0.36         3
     problem       0.50      0.60      0.55         5
    solution       1.00      0.33      0.50         9

    accuracy                           0.47        17
   macro avg       0.58      0.53      0.47        17
weighted avg       0.72      0.47      0.49        17

```

### Topics (6 classes)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.40      0.57         5
            OTHER       0.00      0.00      0.00         0
PLATFORM POLICIES       0.00      0.00      0.00         1
      SECTION 230       0.80      1.00      0.89         8
        TRUMP BAN       1.00      0.67      0.80         3

         accuracy                           0.71        17
        macro avg       0.56      0.41      0.45        17
     weighted avg       0.85      0.71      0.73        17

```

### Frames II (Content Mod., 14 classes)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         1
                           MORALITY       0.00      0.00      0.00         2
 POLICY PRESCRIPTION AND EVALUATION       0.71      0.38      0.50        13
                          POLITICAL       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         0

                           accuracy                           0.29        17
                          macro avg       0.10      0.05      0.07        17
                       weighted avg       0.55      0.29      0.38        17

```

### Frames II (US Congress, 14 classes)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00         1
                            ECONOMY       0.00      0.00      0.00         2
              FAIRNESS AND EQUALITY       0.00      0.00      0.00         1
                  HEALTH AND SAFETY       1.00      0.75      0.86         4
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00         0
                              OTHER       0.00      0.00      0.00         3
 POLICY PRESCRIPTION AND EVALUATION       0.00      0.00      0.00         4
                          POLITICAL       0.00      0.00      0.00         0
                    QUALITY OF LIFE       0.00      0.00      0.00         0
               SECURITY AND DEFENSE       0.00      0.00      0.00         2

                           accuracy                           0.18        17
                          macro avg       0.10      0.07      0.09        17
                       weighted avg       0.24      0.18      0.20        17

```

### Stance (Section 230)

```
              precision    recall  f1-score   support

    negative       0.73      1.00      0.84         8
     neutral       1.00      0.71      0.83         7
    positive       1.00      0.50      0.67         2

    accuracy                           0.82        17
   macro avg       0.91      0.74      0.78        17
weighted avg       0.87      0.82      0.82        17

```

## Label Distribution Analysis

### Relevance (Content Mod.)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| irrelevant | 10 | 11 | +1 |
| relevant | 7 | 6 | -1 |

### Frames I (Problem/Solution)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| neutral | 3 | 8 | +5 |
| problem | 5 | 6 | +1 |
| solution | 9 | 3 | -6 |

### Topics (6 classes)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| COMPLAINTS | 5 | 2 | -3 |
| OTHER | 0 | 2 | +2 |
| PLATFORM POLICIES | 1 | 1 | +0 |
| SECTION 230 | 8 | 10 | +2 |
| TRUMP BAN | 3 | 2 | -1 |

### Frames II (Content Mod., 14 classes)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| CONSTITUTIONALITY AND JURISPRUDENCE | 1 | 1 | +0 |
| ECONOMY | 0 | 1 | +1 |
| LAW AND ORDER, CRIME AND JUSTICE | 1 | 1 | +0 |
| MORALITY | 2 | 0 | -2 |
| POLICY PRESCRIPTION AND EVALUATION | 13 | 7 | -6 |
| POLITICAL | 0 | 6 | +6 |
| SECURITY AND DEFENSE | 0 | 1 | +1 |

### Frames II (US Congress, 14 classes)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| CONSTITUTIONALITY AND JURISPRUDENCE | 1 | 1 | +0 |
| ECONOMY | 2 | 0 | -2 |
| FAIRNESS AND EQUALITY | 1 | 0 | -1 |
| HEALTH AND SAFETY | 4 | 3 | -1 |
| LAW AND ORDER, CRIME AND JUSTICE | 0 | 1 | +1 |
| OTHER | 3 | 0 | -3 |
| POLICY PRESCRIPTION AND EVALUATION | 4 | 3 | -1 |
| POLITICAL | 0 | 8 | +8 |
| QUALITY OF LIFE | 0 | 1 | +1 |
| SECURITY AND DEFENSE | 2 | 0 | -2 |

### Stance (Section 230)

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| negative | 8 | 11 | +3 |
| neutral | 7 | 5 | -2 |
| positive | 2 | 1 | -1 |
