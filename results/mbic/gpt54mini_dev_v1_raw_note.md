# MBIC Codex Replication Research Note

Date: 2026-05-15

## Summary

- gpt54mini_dev_v1: N=100, κ=0.500 [0.335, 0.654], accuracy=75.0%, legal=100.0%.
- Recomputed MBIC sentence-level Fleiss κ: 0.205.

## Error Structure

### gpt54mini_dev_v1

Gold distribution: `{'Biased': 50, 'Non-biased': 50}`
Predicted distribution: `{'Biased': 65, 'Non-biased': 35}`

Dominant confusions:
- `Non-biased` -> `Biased`: 20
  - idx 80 (environment, fox-news): In Francis, Thunberg has found a kindered spirit. The Jesuit pope has made fighting climate change and caring for God's creation a pillar of his papacy.
  - idx 93 (student-debt, breitbart): The former administration presented itself as a protector of students against mistreatment by student loan companies that were seeking to collect debts owed and were accused of abusing student borrowers to pad their o...
- `Biased` -> `Non-biased`: 5
  - idx 200 (immigration, breitbart): In October, Breitbart London reported that French police are allegedly actively assisting migrants to avoid detection by UK Border Force, telling them when and when not to attempt to cross the channel, according to a ...
  - idx 367 (environment, reuters): The movement to ban or limit the use of natural gas in commercial and residential buildings opens a new front in the fight against climate change that could affect everything from heating systems in skyscrapers to sto...

## Artifacts

- Machine-readable scores: `mbic/gpt54mini_dev_v1_scores.json`
- gpt54mini_dev_v1 cache: `/home/agent/codebookss/mbic/cache_codex_chatgpt_mbic_gpt54mini_gpt54mini_dev_v1.jsonl`
- gpt54mini_dev_v1 addendum: `mbic/gpt54mini_addendum_v1.txt`
