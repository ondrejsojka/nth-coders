# Nth Coders

This repository is the working replication package for a methods paper on validating LLMs as coders for political-text codebooks.

The paper's contribution is the validation protocol: obtain the original codebook and labels, score zero-shot LLM coders with Cohen's kappa against gold, compare against the best available human intercoder-reliability benchmark, diagnose the dominant failure mode, add only short targeted guidance, and report enough detail for another researcher to audit or rerun the coding setup.

## Repository Layout

- `paper.tex`: current main manuscript. This is the freshest paper source found across the root, `attic/codebookss`, and the MacBook zip.
- `overleaf.tex`: retained exactly as found, but it appears to be BibTeX-style bibliography content rather than a manuscript source.
- `scripts/`: reproduction and scoring scripts for Halterman/Keith, Gilardi, Muller/Proksch, MBIC, CAP, and related prompt-sensitivity runs.
- `guidance/`: short task guidance/addenda used by the experiments.
- `results/`: committed score files, research notes, logs, and summary reports. Large raw cache JSONL files are treated as generated rerun artifacts.
- `external/`: ignored local placement for third-party datasets and replication archives. See `external/README.md`.
- `notes/`: literature notes, result ledgers, status reports, and protocol drafts preserved from the attic.
- `JOURNAL.md`: consolidated dated research journal created from the old daily markdown files.
- `references/`: source index and small helper files from original replication packages.

## Setup

Create an environment with Python 3.11+ and install the Python dependencies:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

For API-backed reruns, create `.env` from `.env.example` and set the relevant keys. Some scripts use OpenRouter/OpenAI-compatible chat-completions APIs; the Codex ChatGPT backend scripts expect an existing `~/.codex/auth.json`.

## Reproduction Inputs

Download the original third-party replication packages into `external/` before rerunning experiments. The committed scripts now resolve paths through `external/` rather than expecting raw Dataverse folders in the repository root.

The current mapping is documented in `external/README.md`. In short:

- Halterman and Keith Codebook LLMs package -> `external/dataverse_files/`
- Gilardi, Alizadeh, and Kubli ChatGPT annotation package -> `external/gilardi2023_dataverse/`
- Muller and Proksch nostalgia package -> `external/mullerproksch2024_dataverse/`
- MBIC Zenodo zip -> `external/mbic/10547907.zip`
- CAP front-page data -> `external/cap_data/`

## Main Scripts

- `python scripts/reproduce_halterman.py --help`
- `python scripts/reproduce_gilardi.py --help`
- `python scripts/reproduce_mullerproksch.py --help`
- `python scripts/mbic/reproduce_mbic.py --help`
- `python scripts/score_gilardi_protocol.py --help`
- `python scripts/score_mullerproksch_protocol.py`
- `python scripts/score_prompt_sensitivity.py`

Raw model-output caches are generated under `results/` and ignored by git. The committed score JSONs and notes capture the current paper-relevant results without forcing large generated files into GitHub.

## Current Caveats

The old `attic/codebooks` directory appears older and much thinner than `attic/codebookss`; I did not promote its contents except where newer or unique materials were found elsewhere.

The MacBook zip contained the freshest `paper.tex` and the only `overleaf.tex`, so the root manuscript files match that zip. The `overleaf.tex` filename is misleading based on its contents.
