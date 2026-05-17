# Literature Review: Published Codebooks with Released Annotations

## Overview

This review identifies published political science papers and infrastructure projects
that have released **both** their codebook (coding instructions, category definitions,
examples) **and** their unit-level human-coded annotations (the actual labeled data).
These are replication targets for the validation protocol paper.

**Search conducted:** 2026-03-15

**Sources consulted:** Google Scholar, Harvard Dataverse, Zenodo, Code Ocean, GitHub,
Cambridge Core (PA, BJPS, APSR), SAGE Journals, PNAS, ACL Anthology, ESOC Princeton,
OPTED project, Comparative Agendas Project, Manifesto Project, Team Populism/BYU,
University of Bath Research Data Archive, CLARIN (ParlaMint), V-Dem, CHES.

**Result:** 14 qualifying datasets identified (exceeding the 5-10 expected). An
additional 4 papers from the original search list did not qualify or could not be
verified.

---

## Qualifying Datasets

### 1. Gilardi, Alizadeh & Kubli (2023) -- Content Moderation Tweets

| Field | Description |
|-------|-------------|
| Citation | Gilardi, F., Alizadeh, M., & Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *PNAS*, 120(30), e2305016120. |
| Task type | Multi-class (5 tasks: binary relevance x2, 3-class stance, 6-class topics, 3-class frames, 14-class frames) |
| Domain | Content moderation discourse: relevance, stance, topic coding, frame detection |
| Language(s) | English |
| N (coded units) | 6,183 tweets and news articles across 4 datasets |
| Unit of analysis | Tweet / news article |
| Number of categories | 2, 3, 6, 3, 14 across five tasks |
| Codebook location | SI Appendix S1 (prompts = codebooks): https://www.pnas.org/doi/10.1073/pnas.2305016120 |
| Annotations location | Harvard Dataverse: https://doi.org/10.7910/DVN/PQYF6M |
| Text availability | Partial -- tweet IDs only (Twitter ToS); news articles unclear |
| Reported ICR | Yes. Trained annotators ~78% (stance), ~50% (14-class frames). ChatGPT: ~91-97%. MTurk: ~56%. Metric: percent agreement. |
| Individual coder labels? | Yes -- MTurk, trained annotator, and ChatGPT labels all included |
| License | CC BY 4.0 |
| Notes | Most widely used LLM annotation benchmark. Five tasks on same corpus. Codebooks serve as both human and LLM instructions. Tweet rehydration increasingly difficult due to X/Twitter API changes. |

---

### 2. Muller & Proksch (2024) -- Nostalgia in European Party Manifestos

| Field | Description |
|-------|-------------|
| Citation | Muller, S. & Proksch, S.-O. (2024). Nostalgia in European party politics: A text-based measurement approach. *British Journal of Political Science*, 54(3), 993-1005. |
| Task type | Binary (nostalgic / not nostalgic) + secondary multi-class (cultural / economic / both / neither) |
| Domain | Nostalgia / framing / rhetorical strategy |
| Language(s) | 24 European languages (machine-translated to English for analysis) |
| N (coded units) | 4,715 hand-coded sentences (1,200 by 4 coders + 3,515 by 2 coders) |
| Unit of analysis | Sentence (from party manifestos) |
| Number of categories | 2 (main task); 4 (sub-classification) |
| Codebook location | SI Section C.1 "Instructions for Coding of Nostalgic Rhetoric": https://doi.org/10.1017/S0007123423000571 |
| Annotations location | Harvard Dataverse: https://doi.org/10.7910/DVN/W8VGJF |
| Text availability | Via Manifesto Project corpus (registration required) |
| Reported ICR | Krippendorff's alpha = 0.56; Fleiss' kappa = 0.56; % agreement = 77.3% (4 coders, 1,200 sentences) |
| Individual coder labels? | Yes -- 4 coders' independent labels available; aggregation rule documented |
| License | CC BY 4.0 (paper); Harvard Dataverse terms (data) |
| Notes | Exemplary case: full codebook with definitions/instructions/examples, individual coder labels, ICR statistics, dictionary terms, fine-tuned DistilBERT model, GPT-3.5 validation. Underlying manifesto texts require Manifesto Project access. |

---

### 3. Halterman & Keith (2025) -- Codebook LLMs Benchmark

| Field | Description |
|-------|-------------|
| Citation | Halterman, A. & Keith, K. (2025). Codebook LLMs: Evaluating LLMs as measurement tools for political science concepts. *Political Analysis*. |
| Task type | Multi-class (three separate tasks) |
| Domain | Protest event classification (CCC), political violence (BFRS), manifesto topic coding |
| Language(s) | English |
| N (coded units) | 7,236 total (CCC: 1,009; BFRS: 4,495; Manifesto: 1,732) |
| Unit of analysis | Event description / news summary (CCC, BFRS); quasi-sentence (Manifesto) |
| Number of categories | CCC: 8; BFRS: 12; Manifesto: 142 |
| Codebook location | Restructured codebooks included in replication package |
| Annotations location | Harvard Dataverse: https://doi.org/10.7910/DVN/NUWHQP (encrypted) |
| Text availability | Included in encrypted replication package |
| Reported ICR | Not reported (uses existing ground-truth labels) |
| Individual coder labels? | No (single ground-truth label per unit) |
| License | Harvard Dataverse terms; encrypted access |
| Notes | Key LLM benchmark with three diverse coding tasks (8 to 142 categories). Datasets encrypted to prevent LLM training contamination -- replication requires decryption key from authors. |

---

### 4. Comparative Agendas Project (CAP)

| Field | Description |
|-------|-------------|
| Citation | Baumgartner, F.R., Breunig, C., & Grossman, E. (Eds.). (2019). *Comparative Policy Agendas: Theory, Tools, Data*. Oxford University Press. |
| Task type | Multi-class (single-label topic classification) |
| Domain | Policy topic coding |
| Language(s) | 20+ languages (20+ countries) |
| N (coded units) | Hundreds of thousands across all country datasets (e.g., NYT: 31,034; Congressional Bills: 463,929) |
| Unit of analysis | Bill / law / newspaper article / parliamentary question / executive order / speech (varies) |
| Number of categories | 21 major topics; ~220 subtopics |
| Codebook location | https://www.comparativeagendas.net/pages/master-codebook |
| Annotations location | https://www.comparativeagendas.net/datasets_codebooks |
| Text availability | Partial -- coded metadata (titles, descriptions) typically included; full text varies |
| Reported ICR | ~85% agreement (major topics); training threshold 95% major / 75% subtopic |
| Individual coder labels? | No (resolved/final codes only) |
| License | Open-data; free download; citation required |
| Notes | De facto standard for policy topic classification. Massive cross-national infrastructure. Main limitation: full source texts not always included (some datasets have only titles/metadata). Best sub-dataset for validation: NYT Front Page (31,034 articles with codebook). |

---

### 5. Manifesto Project (CMP/MARPOR)

| Field | Description |
|-------|-------------|
| Citation | Volkens, A. et al. (2023). *The Manifesto Data Collection*. Version 2023a. WZB Berlin Social Science Center. |
| Task type | Multi-class (single-label: 56 categories) |
| Domain | Policy position / topic coding of party manifestos |
| Language(s) | 40+ languages (67+ countries) |
| N (coded units) | ~3.3 million quasi-sentences; 5,285+ coded manifestos |
| Unit of analysis | Quasi-sentence (sub-sentence text segment containing one political statement) |
| Number of categories | 56 standard categories in 7 domains; up to 142 in extended scheme |
| Codebook location | https://manifestoproject.wzb.eu/down/papers/handbook_2021_version_5.pdf |
| Annotations location | https://manifesto-project.wzb.eu/datasets (registration + API key required) |
| Text availability | Included via Manifesto Corpus (registration required); English translations available since 2024 |
| Reported ICR | Problematic: single-coder design; reliability studies report below-threshold agreement |
| Individual coder labels? | No (single coder per document) |
| License | Custom restrictive license; redistribution prohibited; academic use with registration |
| Notes | Largest hand-annotated political text corpus. Quasi-sentence-level coding with full text. Key limitations: (1) restrictive license prevents redistribution, (2) single-coder design -- no consensus labels, (3) API-key access required. The `manifestoR` R package provides programmatic access. |

---

### 6. Media Frames Corpus (Card et al., 2015)

| Field | Description |
|-------|-------------|
| Citation | Card, D., Boydstun, A.E., Gross, J.H., Resnik, P. & Smith, N.A. (2015). The Media Frames Corpus: Annotations of frames across issues. *ACL 2015*. |
| Task type | Multi-label (framing dimensions per span + primary frame per article) |
| Domain | Media framing |
| Language(s) | English |
| N (coded units) | ~45,000 articles with ~347,000 annotated spans |
| Unit of analysis | Span within news article + article-level primary frame |
| Number of categories | 15 framing dimensions + 3 tone labels |
| Codebook location | Policy Frames Codebook (Boydstun et al., 2014): https://minio.la.utexas.edu/compagendas/codebookfiles/Policy_Frames_Codebook.pdf |
| Annotations location | https://github.com/dallascard/media_frames_corpus |
| Text availability | Requires LexisNexis Academic access (retrieval scripts provided but deprecated) |
| Reported ICR | Krippendorff's alpha reported; annotators resolved conflicts on primary frame |
| Individual coder labels? | Yes (coder name included per span annotation) |
| License | GPL-3.0 |
| Notes | Foundational framing corpus. Covers immigration, smoking, same-sex marriage. Repository marked as deprecated due to LexisNexis interface changes. Individual coder labels at span level. Text retrieval now difficult. |

---

### 7. Mendelsohn, Budak & Jurgens (2021) -- Immigration Framing on Social Media

| Field | Description |
|-------|-------------|
| Citation | Mendelsohn, J., Budak, C. & Jurgens, D. (2021). Modeling framing in immigration discourse on social media. *NAACL 2021*. |
| Task type | Multi-label |
| Domain | Framing (immigration discourse) |
| Language(s) | English |
| N (coded units) | 4,500 tweets (3,600 train + 450 dev + 450 test) |
| Unit of analysis | Tweet |
| Number of categories | 3 typologies: 14 issue-generic policy frames + ~11 immigration-specific frames + 2 narrative frames |
| Codebook location | Included in repository with detailed descriptions of all frame typologies |
| Annotations location | https://github.com/juliamendelsohn/framing |
| Text availability | Tweet IDs (rehydration required; subject to X/Twitter API availability) |
| Reported ICR | Krippendorff's alpha = 0.45 |
| Individual coder labels? | Not clear from documentation |
| License | Not explicitly stated |
| Notes | Four trained annotators. Three complementary framing typologies enable multi-faceted analysis. Text retrieval depends on X/Twitter API access. |

---

### 8. POLIANNA: Policy Design Annotations (Sewerin et al., 2023)

| Field | Description |
|-------|-------------|
| Citation | Sewerin, S., Kaack, L.H., Kuttel, J. et al. (2023). Towards understanding policy design through text-as-data approaches: The policy design annotations (POLIANNA) dataset. *Scientific Data* 10, 896. |
| Task type | Multi-label span annotation |
| Domain | Policy design element classification |
| Language(s) | English (EU legislation) |
| N (coded units) | 20,577 annotated spans from 412 articles in 18 EU laws |
| Unit of analysis | Text span |
| Number of categories | Multiple policy design element categories |
| Codebook location | Coding scheme at `01_policy_info/Coding_Scheme.json` in GitHub repo |
| Annotations location | Zenodo: https://doi.org/10.5281/zenodo.8284380; GitHub: https://github.com/kueddelmaier/POLIANNA |
| Text availability | Included (EU legislative texts are public domain) |
| Reported ICR | Inter-annotator agreement analysis included (notebook in repo) |
| Individual coder labels? | Yes (inter-annotator agreement analysis implies multiple coder labels) |
| License | Not explicitly stated in repo |
| Notes | Novel annotation of policy design elements in EU climate/energy legislation. Span-level annotation. Texts are publicly available EU legislation. Code and data fully open. |

---

### 9. Global Populism Database v2 (Hawkins et al., 2022)

| Field | Description |
|-------|-------------|
| Citation | Hawkins, K.A. et al. (2022). Measuring populist discourse: The Global Populism Database. Team Populism / BYU. |
| Task type | Ordinal (0-2 scale) |
| Domain | Populism measurement |
| Language(s) | Multiple (~40+ languages from 74 countries) |
| N (coded units) | 1,240 speeches from 241 chief executives, 324 government terms |
| Unit of analysis | Full speech |
| Number of categories | Ordinal scale 0-2 (not populist to strongly populist) |
| Codebook location | https://populism.byu.edu (holistic grading rubric with anchor texts) |
| Annotations location | Harvard Dataverse: https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/LFTQEZ |
| Text availability | Speeches available through Team Populism data portal |
| Reported ICR | High inter-coder reliability reported |
| Individual coder labels? | Each speech coded by 1-2 coders; individual scores likely available |
| License | Harvard Dataverse terms |
| Notes | Holistic grading method adapted from AP exam grading. Massive cross-national coverage. Ordinal rather than categorical coding. Unit of analysis is full speech (coarser than sentence-level). |

---

### 10. BFRS Political Violence in Pakistan (Bueno de Mesquita et al., 2015)

| Field | Description |
|-------|-------------|
| Citation | Bueno de Mesquita, E., Fair, C.C., Jordan, J., Rais, R.B. & Shapiro, J.N. (2015). Measuring political violence in Pakistan: Insights from the BFRS dataset. *Conflict Management and Peace Science*, 32(5), 536-558. |
| Task type | Multi-class (multiple coded variables per incident) |
| Domain | Political violence event coding |
| Language(s) | English (coded from English-language newspapers) |
| N (coded units) | 28,731 incidents (1988-2011) |
| Unit of analysis | Violent incident |
| Number of categories | Multiple variables: location, consequences, cause, type of violence, party responsible |
| Codebook location | Included in download package |
| Annotations location | https://esoc.princeton.edu/data/bfrs-political-violence-pakistan-dataset |
| Text availability | Source texts (Dawn newspaper) not included; retrievable from archives |
| Reported ICR | Reliability sample from Karachi edition included |
| Individual coder labels? | Reliability sample included |
| License | ESOC/Princeton terms |
| Notes | Systematic event coding of all political violence types (23-year span). Source newspaper articles not directly included but retrievable. Reliability sample enables ICR computation. |

---

### 11. MBIC: Media Bias Including Characteristics (Spinde et al., 2021)

| Field | Description |
|-------|-------------|
| Citation | Spinde, T. et al. (2021). MBIC -- A media bias annotation dataset including annotator characteristics. |
| Task type | Multi-class + word-level |
| Domain | Media bias detection |
| Language(s) | English |
| N (coded units) | 1,700 sentences from 1,000 news articles |
| Unit of analysis | Sentence + word-level bias spans |
| Number of categories | Sentence bias (biased/non-biased); opinionated/factual/mixed; word-level bias marking |
| Codebook location | Annotation guidelines in paper |
| Annotations location | Zenodo: https://zenodo.org/records/4474336 |
| Text availability | Included |
| Reported ICR | Fleiss' kappa = 0.21 (reflects genuine disagreement about bias perception) |
| Individual coder labels? | Yes (10 annotators per statement; annotator demographics including political affiliation recorded) |
| License | Open access (Zenodo) |
| Notes | Uniquely includes annotator characteristics (age, political affiliation, education). Low agreement reflects subjectivity of bias perception. 14 political news topics covered. Sentence + word level annotations. |

---

### 12. SemEval-2023 Task 3: News Framing Detection (Piskorski et al., 2023)

| Field | Description |
|-------|-------------|
| Citation | Piskorski, J. et al. (2023). SemEval-2023 Task 3: Detecting the category, the framing, and the persuasion techniques in online news in a multi-lingual setup. *SemEval 2023*. |
| Task type | Multi-label (framing); multi-class (genre, persuasion) |
| Domain | News framing, genre classification, persuasion technique detection |
| Language(s) | 9 languages: English, French, German, Italian, Polish, Russian, Spanish, Greek, Georgian |
| N (coded units) | Articles from 2020-2022 across 9 languages |
| Unit of analysis | Article (framing, genre) + span (persuasion techniques) |
| Number of categories | 14 framing categories; 3 genre categories; multiple persuasion techniques |
| Codebook location | Annotation guidelines PDF on task website |
| Annotations location | https://propaganda.math.unipd.it/semeval2023task3/ (registration required) |
| Text availability | Included in download |
| Reported ICR | Not retrieved |
| Individual coder labels? | Not clear |
| License | Research use only; no redistribution |
| Notes | Multilingual benchmark covering COVID-19, climate change, abortion, migration, Russo-Ukrainian war. Registration required. Restrictive license (shared task use, no redistribution). |

---

### 13. US Immigration Speeches (Card et al., 2022)

| Field | Description |
|-------|-------------|
| Citation | Card, D. et al. (2022). Computational analysis of 140 years of US political speeches reveals more positive but increasingly polarized framing of immigration. *PNAS* 119(31). |
| Task type | Multi-class (tone/framing) |
| Domain | Immigration framing in political speeches |
| Language(s) | English |
| N (coded units) | ~200,000 congressional speeches + 5,000 presidential communications; tone annotations from Media Frames Corpus subset |
| Unit of analysis | Speech |
| Number of categories | Tone (pro/neutral/anti immigration) + predicted frame labels |
| Codebook location | In repository; builds on Media Frames Corpus coding scheme |
| Annotations location | https://github.com/dallascard/us-immigration-speeches |
| Text availability | Congressional Record texts downloadable (public domain) |
| Reported ICR | Not specifically reported |
| Individual coder labels? | Raw annotations included in repo |
| License | Not explicitly stated |
| Notes | Massive historical corpus (1880-present). Congressional texts are public domain. Combines hand-coded tone annotations with model predictions. Good for validating tone/framing classifiers on political speech. |

---

### 14. Securitization of Ideologies in US Presidential Speech (Kivimaki, 2022)

| Field | Description |
|-------|-------------|
| Citation | Kivimaki, T. (2022). Data on the securitization of ideologies in US presidential speech. University of Bath Research Data Archive. |
| Task type | Multi-class |
| Domain | Securitization discourse |
| Language(s) | English |
| N (coded units) | Sentences containing "ideology" in US Presidential Papers 1989-2014 (detailed coding: Jan 2003 - end 2005) |
| Unit of analysis | Sentence / clause |
| Number of categories | Multiple variables: issue area, geographic context, methods of resisting ideologies, reasons for declaring ideology dangerous |
| Codebook location | "Codebook for data 20220406.pdf" in dataset |
| Annotations location | https://doi.org/10.15125/BATH-01127 |
| Text availability | Public (US Presidential Papers) |
| Reported ICR | Not reported |
| Individual coder labels? | Not reported |
| License | CC BY 4.0 |
| Notes | NVivo-based qualitative coding of presidential discourse. Niche securitization topic. Detailed coding covers 2003-2005 only. Includes both Stata datasets and NVivo project file. |

---

## Non-Qualifying Papers from Original Search List

### Törnberg (2025, SSCR)

**Status: Does not qualify.**

- Citation: Törnberg, P. (2025). Large language models outperform expert coders and supervised classifiers at annotating political social media messages. *Social Science Computer Review*.
- Codebook: Partial (prompts in supplemental material at SAGE).
- Annotations: No dedicated data repository found (no Dataverse/OSF/GitHub).
- Ground truth: Party registration from Twitter Parliamentarian Database, not human coding of text content.
- Texts: Tweet IDs only; Twitter API required.

### Di Leo et al. (2025, PA)

**Status: Could not locate or verify.**

- No paper by "Di Leo et al." in *Political Analysis* (2025) on LLM annotation was locatable through extensive searching. May be very recent, in press, or a different author name rendering. The described infrastructure (Code Ocean + Dataverse) is consistent with PA journal norms.

### Heseltine & Clemm von Hohenberg (2024, R&P)

**Status: Does not qualify (replication package not confirmed).**

- Citation: Heseltine, M. & Clemm von Hohenberg, B. (2024). Large language models as a substitute for human experts in annotating political text. *Research & Politics* 11.
- Codebook: Partial (GPT-4 prompts serve as codebook; no traditional codebook).
- Annotations: Not confirmed as publicly available.
- Texts: Restricted (tweets, news articles).

### Le Mens & Gallego (2025, PA)

**Status: Does not qualify (continuous scaling, not categorical coding).**

- Citation: Le Mens, G. & Gallego, A. (2025). Positioning political texts with large language models by asking and averaging. *Political Analysis*, 33(3), 274-282.
- Method: "Ask and average" -- LLM rates text on continuous scale. No categorical codebook.
- Replication data: Harvard Dataverse (https://doi.org/10.7910/DVN/YFM0BW) + Code Ocean.
- Not applicable: Task is continuous scaling, not text classification with a codebook.

### Hulme (2025, APSR)

**Status: Does not qualify (replication package not located).**

- Citation: Hulme, M.P. (2025). War and responsibility. *American Political Science Review*.
- Paper is primarily game-theoretic IR, not text-coding methods. LLM (GPT-3.5) used only as robustness check.
- Replication package should exist per APSR policy but was not located.

### ParlaCAP (Sebok et al., 2025)

**Status: Does not qualify (human-coded test set not publicly released).**

- 8M speeches are entirely machine-coded (GPT-4o + fine-tuned model).
- Human-validated test set (~3,500 speeches in 4 languages) exists but is withheld "to preserve integrity for future LLM evaluations."
- Available on request only.

### CHES (Chapel Hill Expert Survey)

**Status: Not applicable (expert survey, not text coding).**

- Useful as external validation benchmark for text-based ideology estimates, but not a replication target for text-coding protocols.

---

## Summary Assessment

### Cross-Cutting Themes

1. **Task variety achieved.** The 14 qualifying datasets cover binary, multi-class, multi-label, ordinal, and span-level extraction tasks across topic coding, framing, sentiment, ideology, populism, securitization, policy design, violence event coding, and media bias.

2. **Text accessibility is the main bottleneck.** Many datasets rely on tweet IDs (X/Twitter API increasingly restricted), LexisNexis (deprecated access scripts), or registration-gated corpora (Manifesto Project). Datasets with fully included public-domain texts (POLIANNA, US Immigration Speeches, Kivimaki securitization, MBIC) are most immediately usable.

3. **Individual coder labels are rare but available.** Muller & Proksch (4 coders), Media Frames Corpus, MBIC (10 annotators with demographics), and Gilardi et al. provide per-coder labels, enabling LLM-as-Nth-coder reliability designs.

4. **Multilingual coverage is limited but growing.** Muller & Proksch (24 languages via translation), Manifesto Project (40+), SemEval-2023 (9 languages), Global Populism Database (40+), and CAP (20+) offer cross-language potential.

5. **Copyright and licensing constrain redistribution.** The Manifesto Project explicitly prohibits redistribution. SemEval-2023 is research-use only. Halterman & Keith encrypt their data to prevent training contamination. Most others are open or use standard Dataverse terms.

### Replication Feasibility Ranking

| Rank | Dataset | Feasibility | Key Advantage | Key Limitation |
|------|---------|-------------|---------------|----------------|
| 1 | Gilardi et al. (2023) | **High** | Gold-standard LLM benchmark; 5 tasks; individual coder labels | Tweet text rehydration |
| 2 | Muller & Proksch (2024) | **High** | Full codebook + 4 coders + ICR + GPT validation | Manifesto text access |
| 3 | POLIANNA (2023) | **High** | Full texts included (EU public domain); span annotations; open | Niche domain (policy design) |
| 4 | MBIC (2021) | **High** | Texts included; 10 annotators with demographics | Low ICR (kappa=0.21); borderline political |
| 5 | US Immigration Speeches (2022) | **High** | Public domain texts; 140-year span; open | ICR not reported |
| 6 | CAP | **High** | Massive scale; standard coding scheme; open | Full texts not always included |
| 7 | Halterman & Keith (2025) | **Medium-High** | 3 diverse tasks; purpose-built for LLM evaluation | Encrypted; decryption key needed |
| 8 | Global Populism Database | **Medium-High** | Cross-national; 74 countries | Coarse unit (full speech); ordinal |
| 9 | Manifesto Project | **Medium** | Largest corpus (3.3M quasi-sentences) | Restrictive license; single coder |
| 10 | Media Frames Corpus (2015) | **Medium** | Individual coder labels; span annotations | LexisNexis text retrieval deprecated |
| 11 | Mendelsohn et al. (2021) | **Medium** | 3 framing typologies; multi-label | Tweet rehydration; low ICR (alpha=0.45) |
| 12 | BFRS Pakistan (2015) | **Medium** | 28K incidents; 23-year span | Source texts not included |
| 13 | SemEval-2023 Task 3 | **Medium** | 9 languages; texts included | Restrictive license; registration |
| 14 | Kivimaki (2022) | **Medium-Low** | Public texts; CC BY 4.0 | Niche topic; small N; no ICR |

### Coverage of Task Types

| Task Type | Datasets |
|-----------|----------|
| Binary | Muller & Proksch, Gilardi (relevance tasks) |
| Multi-class | CAP, Manifesto, Halterman & Keith, Gilardi (topics/frames), BFRS, Card (immigration tone), Kivimaki |
| Multi-label | Media Frames Corpus, Mendelsohn, SemEval-2023, POLIANNA |
| Ordinal | Global Populism Database |
| Span extraction | Media Frames Corpus, POLIANNA, MBIC (word-level) |

### Recommendation

The validation protocol paper has sufficient replication targets. The top-priority datasets for worked examples are:

1. **Gilardi et al.** -- most cited LLM benchmark; multiple task types
2. **Muller & Proksch** -- exemplary multi-coder setup with full codebook
3. **POLIANNA** -- fully self-contained (texts + annotations + codebook, all open)
4. **CAP (NYT subset)** -- large-scale infrastructure; topic classification standard

These four cover binary, multi-class, multi-label, and span-level tasks across different domains, providing broad coverage for the appendices.
