# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-16 22:50
**Model:** `gpt-oss-20b`
**Backend:** gptoss (`http://127.0.0.1:8013/v1/chat/completions`)
**Split:** dev (same as paper)

This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating
LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,
*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use
`gpt-oss-20b` to evaluate how a reasoning model performs on these codebook tasks.

## Dataset Descriptive Statistics (cf. Table 1)

| Dataset | Num. classes | Num. dev instances |
|---------|-------------:|-------------------:|
| CCC | 1 | 1 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| CCC | Ours (structured) | 0.00 | [0.00–0.00] | 100.00% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-oss-20b | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| CCC | Structured | **0.00** | 0.61 | 0.65 |

## Per-Dataset Classification Reports

### CCC — Structured codebook

```
              precision    recall  f1-score   support

     PROTEST       0.00      0.00      0.00       0.0
       RALLY       0.00      0.00      0.00       1.0

    accuracy                           0.00       1.0
   macro avg       0.00      0.00      0.00       1.0
weighted avg       0.00      0.00      0.00       1.0

```

## Label Distribution Analysis

### CCC — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| PROTEST | 0 | 1 | +1 |
| RALLY | 1 | 0 | -1 |

## Summary

### Key Findings

- **CCC**: gpt-oss-20b achieves F1=0.00, which is 0.65 lower than the best paper result (0.65).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-oss-20b`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
