# BFRS Full-Dev — Nemotron 3 Super 120B × v5 Guidance

- **Date**: 2026-04-14 10:43
- **Model**: nvidia/nemotron-3-super-120b-a12b (paid→free fallback)
- **Dataset**: BFRS dev, 4495 items scored
- **Temperature**: 0.6
- **Guidance**: v5 (balanced ASSN/TERR/OTHER)

## Results

| Metric | Value | 95% CI |
|--------|-------|--------|
| Cohen's kappa | 0.5687 | [0.5526, 0.5853] |
| Weighted F1 | 0.6488 | [0.6346, 0.6634] |
| Accuracy | 0.6412 | — |
| Legal label rate | 99.9% | — |

## Confusion (top 15)

| True | Predicted | Count |
|------|-----------|-------|
| ASSASSINATION | OTHER | 128 |
| TERRORISM | OTHER | 124 |
| OTHER | ASSASSINATION | 111 |
| TERRORISM | ASSASSINATION | 89 |
| ASSASSINATION | TERRORISM | 76 |
| VIOLENT_POLITICAL_DEMONSTRATION | RIOT | 64 |
| GUERILLA_ATTACK_ON_GOV_FORCES | CONVENTIONAL_ATTACK_ON_GOV_FORCES | 62 |
| TERRORISM | CONVENTIONAL_ATTACK_ON_GOV_FORCES | 55 |
| RIOT | VIOLENT_POLITICAL_DEMONSTRATION | 47 |
| VIOLENT_POLITICAL_DEMONSTRATION | ASSASSINATION | 45 |
| VIOLENT_POLITICAL_DEMONSTRATION | OTHER | 44 |
| RIOT | ASSASSINATION | 32 |
| TERRORISM | RIOT | 29 |
| OTHER | RIOT | 28 |
| OTHER | TERRORISM | 26 |

## Per-label

| Label | True | Pred | Correct | P | R |
|-------|------|------|---------|---|---|
| ASSASSINATION | 1434 | 1435 | 1120 | 0.78 | 0.78 |
| ATTACK_ON_STATE | 192 | 272 | 169 | 0.62 | 0.88 |
| CONVENTIONAL_ATTACK_ON_GOV_FORCES | 152 | 276 | 86 | 0.31 | 0.57 |
| DRONE_ASSASSINATION | 43 | 18 | 17 | 0.94 | 0.40 |
| GOV_ATTACK_ON_CIVILIANS | 90 | 100 | 38 | 0.38 | 0.42 |
| GOV_ATTACK_ON_NONSTATE_COMBATANTS | 181 | 251 | 124 | 0.49 | 0.69 |
| GUERILLA_ATTACK_ON_GOV_FORCES | 200 | 130 | 78 | 0.60 | 0.39 |
| OTHER | 291 | 408 | 74 | 0.18 | 0.25 |
| RIOT | 443 | 468 | 323 | 0.69 | 0.73 |
| TERRORISM | 872 | 656 | 487 | 0.74 | 0.56 |
| THREAT_OF_VIOLENCE | 30 | 17 | 13 | 0.76 | 0.43 |
| VIOLENT_POLITICAL_DEMONSTRATION | 567 | 461 | 353 | 0.77 | 0.62 |

## Classification Report

```
                                   precision    recall  f1-score   support

                    ASSASSINATION       0.78      0.78      0.78      1434
                  ATTACK_ON_STATE       0.62      0.88      0.73       192
CONVENTIONAL_ATTACK_ON_GOV_FORCES       0.31      0.57      0.40       152
              DRONE_ASSASSINATION       0.94      0.40      0.56        43
          GOV_ATTACK_ON_CIVILIANS       0.38      0.42      0.40        90
GOV_ATTACK_ON_NONSTATE_COMBATANTS       0.49      0.69      0.57       181
    GUERILLA_ATTACK_ON_GOV_FORCES       0.60      0.39      0.47       200
                               NA       0.00      0.00      0.00         0
                            OTHER       0.18      0.25      0.21       291
                             RIOT       0.69      0.73      0.71       443
                        TERRORISM       0.74      0.56      0.64       872
               THREAT_OF_VIOLENCE       0.76      0.43      0.55        30
  VIOLENT_POLITICAL_DEMONSTRATION       0.77      0.62      0.69       567

                         accuracy                           0.64      4495
                        macro avg       0.56      0.52      0.52      4495
                     weighted avg       0.67      0.64      0.65      4495

```

## Guidance (v5)

```
Use OTHER only when the event genuinely does not fit any specific category — e.g.,
unexploded ordnance injuries, or when the source and nature of violence is truly
unknowable. Never use OTHER for targeted killings, bombings, or attacks. When a
body is found dead — even with minimal details — classify as ASSASSINATION, since
the BFRS codebook uses this label for all cases where a body is found with marks
of violence or under suspicious circumstances. When a bomb, IED, or explosive
device targets civilians, public spaces, or infrastructure (including failed/defused
attacks), classify as TERRORISM — the intended target is key: attacks aimed at
noncombatants = TERRORISM, attacks aimed at specific individuals = ASSASSINATION.
When in doubt between two specific labels, pick the more specific one — not OTHER.
```
