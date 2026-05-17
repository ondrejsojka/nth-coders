# OLMo Train-Set Leakage

Internal note. 2026-03-20.

## Question

Given OLMo 3's open-data release, can we say anything concrete about contamination of the evaluation datasets we have been using?

Short answer:

- **Yes for text leakage.** We can directly test exact span presence in the released training corpus, and we found real positives.
- **Not yet for gold leakage.** In a broader exact-match pass, we found no direct evidence that labeled benchmark rows or benchmark export files are in training.

## What we checked

### 1. Text leakage

Using the public OLMo 3 infini-gram index, we queried exact evaluation text spans and retrieved matching training documents.

Positive examples:

- **Manifestos**
  - `Society should be guided by self-reliance and co-operation at all levels`
  - exact match count: `5`
  - retrieved from Common Crawl content quoting Green party principles

- **Manifestos**
  - `As the economy improves, Plaid Cymru believes that everyone should benefit.`
  - exact match count: `1`
  - retrieved from an open politics shard in the released training corpus

- **CCC**
  - a salary-statistics span from the Arizona teachers article
  - exact match count: `4`
  - retrieved from an SFGate republication of the AP story

Interpretation:

- some evaluation text is definitely present in OLMo training data
- presence can come from the original source, syndication, quotation, or secondary republication

### 2. Gold leakage

We extended the probe to search for plausible benchmark artifacts:

- exact `(text,label,...)` row serializations
- JSON and CSV forms
- simple `text ... label ...` layouts
- benchmark file names and archive identifiers
- benchmark URLs

Files:

- `contamination-olmo/olmo_ingram_probe.py`
- `contamination-olmo/ccc_labeled_sweep25.json`
- `contamination-olmo/bfrs_labeled_sweep25.json`
- `contamination-olmo/manifestos_labeled_sweep25.json`
- `contamination-olmo/gold_identifier_hits.json`
- `contamination-olmo/gold_url_hits.json`

## Main results

### Row-level labeled leakage

Broader exact-match sweep:

- **CCC**: 25 labeled rows, 0 labeled-row hits
- **BFRS**: 25 labeled rows, 0 labeled-row hits
- **Manifestos**: 25 labeled rows, 0 labeled-row hits

These were exact-match probes over a capped set of plausible serializations per row. On this evidence, we currently have **no direct sign of gold-row leakage**.

### Dataset identifiers and URLs

The following benchmark-related identifiers do appear in training:

- `ChatGPT outperforms crowd workers for text-annotation tasks`
  - hit count: `46`
  - appears in later papers / references to the PNAS article

- `https://doi.org/10.7910/DVN/W8VGJF`
  - hit count: `2`
  - appears in reference sections, not obviously as a benchmark export

- `https://manifesto-project.wzb.eu/datasets`
  - hit count: `20`
  - appears in pages discussing or instructing access to Manifesto Project data

Important negative:

- we did **not** find obvious exact hits for the benchmark dump filenames / labeled-row probes we care about
- we did **not** find evidence that the Halterman benchmark gold files themselves are present as exact benchmark artifacts

## What we can say

### Strong claim

Some evaluation text used in our work is present in OLMo training data.

This is now directly demonstrated for sampled items from:

- Manifestos
- CCC

### Also defensible

Benchmark metadata and discussion about some datasets or papers are present in training.

That includes:

- the Gilardi paper title
- at least one relevant Dataverse DOI
- Manifesto Project dataset URLs

### Not supported yet

We do **not** currently have evidence that OLMo saw the exact gold labels for sampled evaluation rows.

That is, we have:

- evidence for **text leakage**
- no current evidence for **explicit gold leakage**

## Caveats

This is still an exact-match methodology.

So:

- a positive is decisive
- a negative is only negative for the exact form we searched

Possible misses:

- alternate serializations
- OCR / PDF normalization differences
- benchmark rows embedded in notebooks or prose rather than neat CSV/JSON
- rows outside the sampled 25-item sweep

## Practical interpretation for the project

For the Halterman-style benchmark work, contamination should now be discussed in two layers:

1. **Input-text contamination is real.**
   - at least some evaluation passages are in the training set

2. **Gold-label leakage is not established.**
   - our current broader pass did not recover labeled benchmark rows

So the right framing is not:

- "the benchmark is clean"
- nor "the model memorized the answers"

It is:

- "some benchmark text is definitely in training, but we do not currently see evidence that the gold annotations themselves were ingested as exact benchmark artifacts"

## Next useful step

If we want to push harder on gold leakage, the next pass should target:

- benchmark repo / Dataverse landing pages more exhaustively
- more row-serialization variants
- larger random row samples, not just head-of-split samples
- the Gilardi tweet datasets directly, if we add the actual tweet text files to the workspace
