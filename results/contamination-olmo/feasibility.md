# OLMo 3 contamination lookup feasibility

## Bottom line

Yes: for OLMo 3, it is genuinely possible to test whether evaluation text is present in the released training data without downloading tens of gigabytes locally.

Two public routes exist:

1. **Index route, practical now**: the public infini-gram / OLMoTrace stack exposes OLMo 3 indexes (`v4_olmo-3-32b-think_olmo2`, etc.) that support exact span counting plus document retrieval.
2. **Raw-data route, slower but deterministic**: the Hugging Face release exposes the actual training records as `jsonl.zst` shards, with metadata that includes things like `WARC-Target-URI` for Common Crawl pages. Those shards can be streamed without saving them to disk.

## What I checked

### Official release structure

- The OLMo 3 blog and report both state that the full model flow is open: data, code, weights, and checkpoints.
- The `allenai/dolma3_mix-6T` dataset card exposes raw shard files and the record schema.
- The public infini-gram UI includes OLMo 3 indexes, not just older OLMo 2 indexes.

### Local eval datasets

- `CCC`: every dev item maps exactly to the raw dataset text, and every one has at least one source URL in `raw_data/CCC/ccc_text_merged.jsonl`.
- `Manifestos`: the dev split maps back to local raw manifesto files; exact quasi-sentences can be probed directly.
- `BFRS`: the raw XLS has publication/title/description metadata, but not stable URLs, so lookup is possible but less direct.

## Pilot results

Artifacts:

- `manifestos_probe.json`
- `ccc_probe.json`
- `olmo_ingram_probe.py`

### Manifestos

The probe found exact matches for at least two sampled dev items.

Examples:

- Dev row 1 (`Society should be guided by self-reliance and co-operation at all levels`) matched with count `5`.
  - Retrieved source metadata points to a Common Crawl document:
    - `WARC-Target-URI = http://liveatthewitchtrials.blogspot.com/2007_06_01_archive.html`
  - This is not necessarily the original manifesto file; it is still contamination in the relevant sense because the eval sentence appears verbatim in training data.

- Dev row 2 (`As the economy improves, Plaid Cymru believes that everyone should benefit.`) matched with count `1`.
  - Retrieved document text contains the exact sentence.
  - The backing training record is in an open politics shard from the released corpus.

### CCC

The first three sampled dev rows were mixed:

- Rows 0 and 1: no exact-span hits from the selected probe windows.
- Row 2: exact-span hits were found.
  - Example matched span:
    - `a median wage of $43,280 in 2017 and high school teachers $46,470,`
  - Retrieved source metadata points to:
    - `WARC-Target-URI = https://www.sfgate.com/nation/article/Arizona-teachers-demanding-raise-protesting-at-12826083.php`
  - The local raw CCC source URL for this item is an AP archive URL, so this looks like a syndicated republication of the same article text in the training corpus.

## What this means

### Strong claim we can already support

It is absolutely possible to determine training-set presence for at least some of the evaluated texts using public OLMo 3 artifacts alone, under a tiny local disk footprint.

### Important limitation

`No hit` from a small set of exact windows is **not** proof of absence.

Reasons:

- the same article can appear with minor normalization changes,
- a sentence may be present only in a syndicated copy,
- the chosen window may be too specific or too generic,
- infini-gram only searches document text, not metadata fields like URL.

So the method is best for:

- proving **presence** quickly,
- not proving **absence** unless you do a more exhaustive pass.

## Practical next step for a fuller study

### CCC

Best path:

1. Use the raw CCC source URLs.
2. Stream-search released Dolma 3 Common Crawl shards for `WARC-Target-URI`.
3. Confirm exact article text when a URL match is found.

This is slower than infini-gram but gives a much more exhaustive answer for CCC because CCC already ships stable URLs.

### Manifestos

Best path:

1. Use infini-gram first on sentence-level and context+sentence windows.
2. Retrieve matching training docs for every positive.
3. Record whether the match is:
   - direct manifesto text,
   - a quoted/republished fragment,
   - some other secondary appearance.

### BFRS

Feasible, but hardest:

1. map dev rows to raw XLS rows,
2. use publication/title/description,
3. search via exact text spans first,
4. only then consider shard-level streaming on likely politics / crime-law slices.

## Disk budget

This workflow stayed far below the 50 GB limit.

- The index-based probe uses effectively no dataset downloads.
- The raw-shard route can also stay below the limit if done as streaming reads rather than saved local copies.
