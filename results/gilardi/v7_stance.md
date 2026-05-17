# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 13:09
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Stance (Section 230) (v7_stance_t06) | 50 | **72.0%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Stance (Section 230) (v7_stance_t06)

```
              precision    recall  f1-score   support

    negative       0.62      0.95      0.75        21
     neutral       0.93      0.54      0.68        26
    positive       0.67      0.67      0.67         3

    accuracy                           0.72        50
   macro avg       0.74      0.72      0.70        50
weighted avg       0.79      0.72      0.71        50

```

## Label Distribution Analysis
