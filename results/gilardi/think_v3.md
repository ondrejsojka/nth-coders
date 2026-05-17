# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-20 11:32
**Model:** `allenai/olmo-3.1-32b-think`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-think | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Relevance (Content Mod.) (think_v3) | 50 | **84.0%** | 72.8% | 70.2% | 100% |
| Frames I (Problem/Solution) (think_v3) | 50 | **48.0%** | 56.5% | 57.0% | 100% |
| Topics (6 classes) (think_v3) | 50 | **48.0%** | 60.9% | 61.8% | 84% |
| Frames II (Content Mod., 14 classes) (think_v3) | 50 | **0.0%** | 37.9% | 38.2% | 0% |
| Frames II (US Congress, 14 classes) (think_v3) | 50 | **0.0%** | 58.4% | 58.5% | 0% |
| Stance (Section 230) (think_v3) | 50 | **0.0%** | 76.8% | 78.7% | 0% |

## Per-Task Classification Reports

### Relevance (Content Mod.) (think_v3)

```
              precision    recall  f1-score   support

  irrelevant       0.79      0.96      0.87        28
    relevant       0.94      0.68      0.79        22

    accuracy                           0.84        50
   macro avg       0.87      0.82      0.83        50
weighted avg       0.86      0.84      0.84        50

```

### Frames I (Problem/Solution) (think_v3)

```
              precision    recall  f1-score   support

     neutral       0.36      0.56      0.43        18
     problem       0.42      0.33      0.37        15
    solution       0.90      0.53      0.67        17

    accuracy                           0.48        50
   macro avg       0.56      0.47      0.49        50
weighted avg       0.56      0.48      0.49        50

```

### Topics (6 classes) (think_v3)

```
                   precision    recall  f1-score   support

       COMPLAINTS       1.00      0.25      0.40         8
PLATFORM POLICIES       1.00      0.33      0.50         3
      SECTION 230       0.53      0.80      0.63        25
        TRUMP BAN       1.00      0.08      0.15        12
  TWITTER SUPPORT       0.00      0.00      0.00         2
         UNPARSED       0.00      0.00      0.00         0

         accuracy                           0.48        50
        macro avg       0.59      0.24      0.28        50
     weighted avg       0.72      0.48      0.45        50

```

### Frames II (Content Mod., 14 classes) (think_v3)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00       3.0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00       5.0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00       1.0
                           MORALITY       0.00      0.00      0.00       3.0
 POLICY PRESCRIPTION AND EVALUATION       0.00      0.00      0.00      34.0
                          POLITICAL       0.00      0.00      0.00       3.0
               SECURITY AND DEFENSE       0.00      0.00      0.00       1.0
                           UNPARSED       0.00      0.00      0.00       0.0

                           accuracy                           0.00      50.0
                          macro avg       0.00      0.00      0.00      50.0
                       weighted avg       0.00      0.00      0.00      50.0

```

### Frames II (US Congress, 14 classes) (think_v3)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00       1.0
                  CULTURAL IDENTITY       0.00      0.00      0.00       1.0
                            ECONOMY       0.00      0.00      0.00       4.0
              FAIRNESS AND EQUALITY       0.00      0.00      0.00       4.0
                  HEALTH AND SAFETY       0.00      0.00      0.00       7.0
   LAW AND ORDER, CRIME AND JUSTICE       0.00      0.00      0.00       2.0
                           MORALITY       0.00      0.00      0.00       3.0
                              OTHER       0.00      0.00      0.00       8.0
 POLICY PRESCRIPTION AND EVALUATION       0.00      0.00      0.00      13.0
                          POLITICAL       0.00      0.00      0.00       2.0
                    QUALITY OF LIFE       0.00      0.00      0.00       1.0
               SECURITY AND DEFENSE       0.00      0.00      0.00       4.0
                           UNPARSED       0.00      0.00      0.00       0.0

                           accuracy                           0.00      50.0
                          macro avg       0.00      0.00      0.00      50.0
                       weighted avg       0.00      0.00      0.00      50.0

```

### Stance (Section 230) (think_v3)

```
              precision    recall  f1-score   support

    UNPARSED       0.00      0.00      0.00       0.0
    negative       0.00      0.00      0.00      21.0
     neutral       0.00      0.00      0.00      26.0
    positive       0.00      0.00      0.00       3.0

    accuracy                           0.00      50.0
   macro avg       0.00      0.00      0.00      50.0
weighted avg       0.00      0.00      0.00      50.0

```

## Label Distribution Analysis
