# MBIC Codex Replication Research Note

Date: 2026-05-15

## Summary

- gpt54mini_dev_v0: N=100, κ=0.440 [0.286, 0.603], accuracy=72.0%, legal=100.0%.
- Recomputed MBIC sentence-level Fleiss κ: 0.205.

## Error Structure

### gpt54mini_dev_v0

Gold distribution: `{'Biased': 50, 'Non-biased': 50}`
Predicted distribution: `{'Biased': 72, 'Non-biased': 28}`

Dominant confusions:
- `Non-biased` -> `Biased`: 25
  - idx 42 (environment, breitbart): Members of the German Green Party have proposed that so-called “climate refugees” should be allowed to move to the country and receive a German passport upon their arrival.
  - idx 62 (sport, msnbc): The player vote ending Thursday at midnight—a simple majority vote will determine the outcome of the NFL CBA—is a monumental referendum for the next decade of the NFL.
- `Biased` -> `Non-biased`: 3
  - idx 81 (vaccines, alternet): Vaccine critics, for example, have long championed the false claim that vaccines cause autism, and that the Centers for Disease Control and Prevention has tried to cover up that information, Gorski said. 
  - idx 694 (environment, alternet): From wildfires in Australia and California to hurricanes and flooding in Florida, a variety of extreme events will become more severe and more common as climate change accelerates.

## Artifacts

- Machine-readable scores: `mbic/gpt54mini_dev_v0_scores.json`
- gpt54mini_dev_v0 cache: `/home/agent/codebookss/mbic/cache_codex_chatgpt_mbic_gpt54mini_gpt54mini_dev_v0.jsonl`
