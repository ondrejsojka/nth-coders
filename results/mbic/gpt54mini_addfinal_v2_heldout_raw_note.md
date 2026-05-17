# MBIC Codex Replication Research Note

Date: 2026-05-15

## Summary

- gpt54mini_addfinal_v2: N=1451, κ=0.591 [0.545, 0.636], accuracy=82.2%, legal=100.0%.
- Recomputed MBIC sentence-level Fleiss κ: 0.205.

## Error Structure

### gpt54mini_addfinal_v2

Gold distribution: `{'Biased': 968, 'Non-biased': 483}`
Predicted distribution: `{'Biased': 1003, 'Non-biased': 448}`

Dominant confusions:
- `Non-biased` -> `Biased`: 147
  - idx 3 (environment, breitbart): A professor who teaches climate change classes — a subject some would question as a legitimate area of study — said she has seen students who suffer fear, grief, stress, and anxiety about the future.
  - idx 13 (abortion, breitbart): Planned Parenthood, the abortion industry giant says the “white supremacy” and “systemic bias in policing” that “took George Floyd’s life” are the same factors involved in “attacks” on women’s abortion rights.
- `Biased` -> `Non-biased`: 112
  - idx 8 (vaccines, usa-today): The anti-vaccine movement made headlines last spring, when widespread distrust of the pharmaceutical industry and the belief that vaccines can lead to autism in children led to a measles outbreak. 
  - idx 11 (elections-2020, alternet): Voting in quasi-militarized settings was not confined to the nation’s capital. In Philadelphia, on election eve, the mayor announced a curfew that was slated to take effect an hour before its polls closed, but subsequ...

## Artifacts

- Machine-readable scores: `mbic/gpt54mini_addfinal_v2_heldout_scores.json`
- gpt54mini_addfinal_v2 cache: `/home/agent/codebookss/mbic/cache_codex_chatgpt_mbic_gpt54mini_gpt54mini_addfinal_v2.jsonl`
- gpt54mini_addfinal_v2 addendum: `mbic/gpt54mini_addendum_v2.txt`
