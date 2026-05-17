# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement

**Date:** 2026-03-18 04:58
**Model:** `gpt-5.4-mini`
**Backend:** openai (`https://api.openai.com/v1/chat/completions`)
**Split:** dev (same as paper)

This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating
LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,
*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use
`gpt-5.4-mini` to evaluate how a reasoning model performs on these codebook tasks.

## Dataset Descriptive Statistics (cf. Table 1)

| Dataset | Num. classes | Num. dev instances |
|---------|-------------:|-------------------:|
| CCC | 5 | 1009 |

## Zero-Shot Weighted F1 Scores (cf. Table 3)

The paper reports weighted F1 on the dev set for each dataset × codebook format.
Square brackets show 95% bootstrap CIs (500 resamples).

| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |
|---------|-----------------|------------:|-------:|----------------:|
| CCC | Ours (structured) | 0.55 | [0.52–0.58] | 100.00% |
| CCC | Original | 0.55 | [0.52–0.58] | 100.00% |

### Comparison with Paper Results (Table 3)

| Dataset | Codebook | gpt-5.4-mini | Llama-8B (paper) | Mistral-7B (paper) |
|---------|----------|------------:|-----------------:|-------------------:|
| CCC | Structured | **0.55** | 0.61 | 0.65 |
| CCC | Original | **0.55** | 0.48 | 0.51 |

## Per-Dataset Classification Reports

### CCC — Structured codebook

```
               precision    recall  f1-score   support

      CARAVAN       0.17      0.50      0.25         2
DEMONSTRATION       0.04      0.47      0.08        17
        MARCH       0.43      0.81      0.56       109
           NA       0.00      0.00      0.00         0
      PROTEST       0.87      0.42      0.57       649
        RALLY       0.51      0.56      0.53       232

     accuracy                           0.50      1009
    macro avg       0.34      0.46      0.33      1009
 weighted avg       0.72      0.50      0.55      1009

```

### CCC — Original codebook

```
               precision    recall  f1-score   support

      CARAVAN       0.11      0.50      0.18         2
DEMONSTRATION       0.04      0.35      0.07        17
        MARCH       0.42      0.82      0.56       109
           NA       0.00      0.00      0.00         0
      PROTEST       0.87      0.42      0.57       649
        RALLY       0.51      0.60      0.55       232

     accuracy                           0.50      1009
    macro avg       0.33      0.45      0.32      1009
 weighted avg       0.73      0.50      0.55      1009

```

## Label Distribution Analysis

### CCC — Predicted vs True Distribution

| Label | True | Predicted | Diff |
|-------|-----:|----------:|-----:|
| CARAVAN | 2 | 6 | +4 |
| DEMONSTRATION | 17 | 178 | +161 |
| MARCH | 109 | 207 | +98 |
| NA | 0 | 48 | +48 |
| PROTEST | 649 | 315 | -334 |
| RALLY | 232 | 255 | +23 |

## Summary

### Key Findings

- **CCC**: gpt-5.4-mini achieves F1=0.55, which is 0.10 lower than the best paper result (0.65).

### Methodological Notes

- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.
- This reproduction uses `gpt-5.4-mini`, a reasoning model.
- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.
- The paper finds that structured codebook format ('ours') generally outperforms original;
  we can verify whether this holds with a more capable model.
- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)
  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.
