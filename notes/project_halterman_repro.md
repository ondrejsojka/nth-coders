---
name: halterman_repro_status
description: Status of Halterman & Keith (2025) zero-shot reproduction - script ready, needs GPU to run
type: project
---

Reproducing zero-shot evaluation from Halterman & Keith (2025) "Codebook LLMs" paper.

**Why:** Part of broader computational political science project (see CORE.md) evaluating LLM-based codebook measurement. Testing whether a stronger reasoning model (Qwen3.5-35B-A3B) improves on the paper's 7-12B results.

**Current status (2026-03-16):**
- Script `reproduce_halterman.py` is complete and tested, supports both local llama.cpp and OpenRouter backends
- Local run (Qwen3.5-35B-A3B-Q4_K_M via llama.cpp on CPU/Mac) was too slow (~17 items/hr with thinking)
- OpenRouter tested and works (~3s/call, ~$0.0005/call, ~$7.25 total for all experiments)
- 62 CCC items were classified locally (cache at `repro_results/cache_local_ccc_new_format_none.jsonl`) -- not usable since cache key changed to include backend tag
- User is getting an A100 GPU for proper throughput
- No finetuning -- zero-shot only

**How to apply:**
- Script: `/Users/o/codebooks/reproduce_halterman.py`
- Backends: `--backend local` (llama.cpp at :8080) or `--backend openrouter` (needs OPENROUTER_API_KEY in .env)
- Cache files: `repro_results/cache_{backend}_{dataset}_{codebook_type}_{excluded_tag}.jsonl`
- Output: `reproduction_results.md` (updated incrementally after each experiment)
- Original dataverse files: `/Users/o/codebooks/dataverse_files/`
- Dev set sizes: CCC 1009, Manifestos 1732, BFRS 4495
- Datasets: BFRS (Pakistan violence, 12 classes), CCC (US protests, 8 classes), Manifestos (party policy, 142 classes)
- Experiments: 3 datasets × 2 codebook formats + 6 BFRS ablation configs = 12 runs total
- With A100 + llama.cpp, the local model should be dramatically faster (full KV cache in VRAM, fast decode)
