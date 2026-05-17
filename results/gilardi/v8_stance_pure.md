# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-03-19 13:10
**Model:** `allenai/olmo-3.1-32b-instruct`
**Backend:** openrouter (`https://openrouter.ai/api/v1/chat/completions`)
**Temperature:** 0.6, **top_p:** 0.95

## Accuracy Comparison (cf. Figure 1)

| Task | N | allenai/olmo-3.1-32b-instruct | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Stance (Section 230) (v8_stance_pure) | 50 | **58.0%** | 76.8% | 78.7% | 100% |

## Per-Task Classification Reports

### Stance (Section 230) (v8_stance_pure)

```
              precision    recall  f1-score   support

    negative       0.54      0.95      0.69        21
     neutral       0.90      0.35      0.50        26
    positive       0.00      0.00      0.00         3

    accuracy                           0.58        50
   macro avg       0.48      0.43      0.40        50
weighted avg       0.70      0.58      0.55        50

```

## Label Distribution Analysis
