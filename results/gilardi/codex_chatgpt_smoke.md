# Reproduction: Gilardi, Alizadeh & Kubli (2023) — ChatGPT vs Crowd-Workers

**Date:** 2026-05-14 14:16
**Model:** `gpt-5.5`
**Backend:** codex_chatgpt (`https://chatgpt.com/backend-api/codex/responses`)
**Temperature:** 0.6, **top_p:** N/A

## Accuracy Comparison (cf. Figure 1)

| Task | N | gpt-5.5 | ChatGPT (t=1) | ChatGPT (t=0.2) | Legal rate |
|------|--:|------------:|-------------:|----------------:|----------:|
| Frames II (Content Mod., 14 classes) (smoke_gpt55) | 1 | **0.0%** | 37.9% | 38.2% | 0% |

## Per-Task Classification Reports

### Frames II (Content Mod., 14 classes) (smoke_gpt55)

```
                                     precision    recall  f1-score   support

CONSTITUTIONALITY AND JURISPRUDENCE       0.00      0.00      0.00       1.0
                           UNPARSED       0.00      0.00      0.00       0.0

                           accuracy                           0.00       1.0
                          macro avg       0.00      0.00      0.00       1.0
                       weighted avg       0.00      0.00      0.00       1.0

```

## Label Distribution Analysis
