# MBIC Codex Replication Research Note

Date: 2026-05-15

## Summary

- gpt54mini_dev_v2: N=100, κ=0.580 [0.420, 0.737], accuracy=79.0%, legal=100.0%.
- Recomputed MBIC sentence-level Fleiss κ: 0.205.

## Error Structure

### gpt54mini_dev_v2

Gold distribution: `{'Biased': 50, 'Non-biased': 50}`
Predicted distribution: `{'Biased': 55, 'Non-biased': 45}`

Dominant confusions:
- `Non-biased` -> `Biased`: 13
  - idx 62 (sport, msnbc): The player vote ending Thursday at midnight—a simple majority vote will determine the outcome of the NFL CBA—is a monumental referendum for the next decade of the NFL.
  - idx 153 (vaccines, msnbc): Opposition to immunizations was once largely limited to online bullying, but now opponents are increasingly taking their harassment tactics into the real world: aggressively following legislators and doctors and, in s...
- `Biased` -> `Non-biased`: 8
  - idx 200 (immigration, breitbart): In October, Breitbart London reported that French police are allegedly actively assisting migrants to avoid detection by UK Border Force, telling them when and when not to attempt to cross the channel, according to a ...
  - idx 367 (environment, reuters): The movement to ban or limit the use of natural gas in commercial and residential buildings opens a new front in the fight against climate change that could affect everything from heating systems in skyscrapers to sto...

## Artifacts

- Machine-readable scores: `mbic/gpt54mini_dev_v2_scores.json`
- gpt54mini_dev_v2 cache: `/home/agent/codebookss/mbic/cache_codex_chatgpt_mbic_gpt54mini_gpt54mini_dev_v2.jsonl`
- gpt54mini_dev_v2 addendum: `mbic/gpt54mini_addendum_v2.txt`
