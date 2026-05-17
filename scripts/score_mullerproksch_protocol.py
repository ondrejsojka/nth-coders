#!/usr/bin/env python3
"""
Protocol-compliant scoring of the Müller & Proksch replication.

Produces:
  - Cohen's kappa vs gold on the held-out eval set (full 1,200 minus the
    40-item tuning sample, plus whatever sub-class items are in scope)
  - 10k-resample percentile bootstrap 95% CIs
  - Per-category recall, worst 5
  - Tier A placement: LLM kappa plotted against the distribution of
    (each-coder-vs-gold) kappa and (coder-vs-coder) pairwise kappa
  - Prompt sensitivity (optional, if second variant cache is present)

Two models: openrouter_olmo (allenai/olmo-3.1-32b-instruct) and
openai_gpt54mini (gpt-5.4-mini-2026-01-15).
"""

import json
from pathlib import Path
from collections import Counter
from itertools import combinations

import pandas as pd
import numpy as np
from sklearn.metrics import cohen_kappa_score, f1_score, accuracy_score, recall_score

import reproduce_mullerproksch as rm

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "results" / "mullerproksch"
BOOT_N = 10_000
BOOT_SEED = 1

MODELS = {
    "openrouter_olmo": "OLMo 3.1 32B Instruct",
    "openai_gpt54mini": "GPT-5.4-mini",
    "codex_chatgpt": "GPT-5.5 (codex)",
}

TASKS = ["nostalgia_binary", "nostalgia_subclass"]


def load_cache(path: Path):
    records = {}
    if not path.exists():
        return records
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            records[rec["idx"]] = rec["raw_answer"]
    return records


def bootstrap_kappa(gold, pred, n_boot=BOOT_N, seed=BOOT_SEED):
    rng = np.random.default_rng(seed)
    gold = np.asarray(gold)
    pred = np.asarray(pred)
    n = len(gold)
    kappas = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            kappas[i] = cohen_kappa_score(gold[idx], pred[idx])
        except Exception:
            kappas[i] = np.nan
    kappas = kappas[~np.isnan(kappas)]
    lo, hi = np.percentile(kappas, [2.5, 97.5])
    return float(lo), float(hi)


# ── Tier A: human-coder distributions on the binary task ─────────────────────

def per_coder_vs_gold_kappa(eval_items_df):
    """Each of the 4 coders' labels vs the `gold_binary` label, on the eval
    subset. Returns list of kappas."""
    ks = []
    for c in ["nostalgic_coder01", "nostalgic_coder02", "nostalgic_coder03", "nostalgic_coder04"]:
        g = eval_items_df["gold_binary"].astype(int).values
        p = eval_items_df[c].astype(int).values
        ks.append((c, cohen_kappa_score(g, p)))
    return ks


def pairwise_coder_kappa(eval_items_df):
    cols = ["nostalgic_coder01", "nostalgic_coder02", "nostalgic_coder03", "nostalgic_coder04"]
    ks = []
    for a, b in combinations(cols, 2):
        ks.append(((a, b), cohen_kappa_score(eval_items_df[a].astype(int), eval_items_df[b].astype(int))))
    return ks


def binary_loo_distribution(df):
    """Apples-to-apples Tier A LOO comparator on the binary task, MBIC-style.

    For each of the 4 coders, the LOO target on item i is the majority of
    the OTHER 3 coders (>=2 of 3). Compute:
      - per-coder Cohen's κ vs their LOO target (4 values)
      - pooled κ across all 4 × N (coder_vote, loo_majority) pairs
      - median and 75th-percentile of the per-coder values
    """
    cols = ["nostalgic_coder01", "nostalgic_coder02",
            "nostalgic_coder03", "nostalgic_coder04"]
    M = df[cols].astype(int).values  # (N, 4)
    n_items = M.shape[0]

    per_coder = []
    pooled_gold = []
    pooled_pred = []
    for j, c in enumerate(cols):
        others = np.delete(M, j, axis=1)               # (N, 3)
        loo_majority = (others.sum(axis=1) >= 2).astype(int)
        coder_vote = M[:, j]
        per_coder.append((c, float(cohen_kappa_score(loo_majority, coder_vote)), int(n_items)))
        pooled_gold.extend(loo_majority.tolist())
        pooled_pred.extend(coder_vote.tolist())

    pooled_kappa = float(cohen_kappa_score(pooled_gold, pooled_pred))
    pooled_lo, pooled_hi = bootstrap_kappa(pooled_gold, pooled_pred)
    ks = np.array([k for _, k, _ in per_coder])
    return {
        "n_items": n_items,
        "n_pooled_pairs": len(pooled_gold),
        "per_coder_vs_loo": per_coder,
        "pooled_kappa": pooled_kappa,
        "pooled_kappa_ci": [pooled_lo, pooled_hi],
        "median_per_coder_kappa": float(np.median(ks)),
        "p75_per_coder_kappa": float(np.percentile(ks, 75)),
        "min_per_coder_kappa": float(ks.min()),
        "max_per_coder_kappa": float(ks.max()),
    }


# ── Scoring a task for a given model ─────────────────────────────────────────

def score_task(task: str, backend_tag: str, tag: str = "base"):
    items = rm.load_task_data(task)
    tuning_idx = set(rm.freeze_tuning_indices(task, n_per_class=20))
    eval_items = [it for it in items if it["orig_index"] not in tuning_idx]

    cache_path = OUT_DIR / f"cache_{backend_tag}_{task}_{tag}.jsonl"
    cache = load_cache(cache_path)

    gold = []
    pred = []
    eval_idx = []
    missing = 0
    unparsed = 0
    for it in eval_items:
        raw = cache.get(it["orig_index"])
        if raw is None:
            missing += 1
            continue
        p = rm.parse_answer(raw, task)
        if p is None:
            unparsed += 1
            p = "UNPARSED"
        gold.append(it["gold_label"])
        pred.append(p)
        eval_idx.append(it["orig_index"])

    if not gold:
        return None

    kappa = cohen_kappa_score(gold, pred)
    lo, hi = bootstrap_kappa(gold, pred)
    acc = accuracy_score(gold, pred)
    macro_f1 = f1_score(gold, pred, average="macro", zero_division=0)
    w_f1 = f1_score(gold, pred, average="weighted", zero_division=0)

    # Per-label recall, worst 5
    labels = sorted(set(gold))
    rec = {}
    sup = Counter(gold)
    for lbl in labels:
        g_arr = [1 if g == lbl else 0 for g in gold]
        p_arr = [1 if p == lbl else 0 for p in pred]
        rec[lbl] = recall_score(g_arr, p_arr, zero_division=0) if sum(g_arr) > 0 else float("nan")
    worst5 = sorted([(l, rec[l], sup[l]) for l in labels], key=lambda t: (t[1], -t[2]))[:5]

    # Top confusions
    cm = Counter()
    for g, p in zip(gold, pred):
        if g != p:
            cm[(g, p)] += 1
    top_conf = cm.most_common(5)

    return {
        "backend_tag": backend_tag,
        "task": task,
        "tag": tag,
        "n_eval": len(gold),
        "n_missing": missing,
        "n_unparsed": unparsed,
        "kappa": kappa,
        "kappa_ci": (lo, hi),
        "accuracy": acc,
        "macro_f1": macro_f1,
        "weighted_f1": w_f1,
        "worst5_recall": worst5,
        "top_confusions": top_conf,
        "support": dict(sup),
        "eval_orig_indices": eval_idx,
        "pred": pred,
        "gold": gold,
    }


def tier_a_binary(eval_orig_indices):
    df = rm.load_round3()
    sub = df.loc[eval_orig_indices].copy()
    per_coder = per_coder_vs_gold_kappa(sub)
    pairwise = pairwise_coder_kappa(sub)
    return per_coder, pairwise


# ── Prompt sensitivity ───────────────────────────────────────────────────────

def prompt_sensitivity(task: str, backend_tag: str, tag_a: str, tag_b: str):
    cache_a = load_cache(OUT_DIR / f"cache_{backend_tag}_{task}_{tag_a}.jsonl")
    cache_b = load_cache(OUT_DIR / f"cache_{backend_tag}_{task}_{tag_b}.jsonl")
    overlap = sorted(set(cache_a) & set(cache_b))
    if not overlap:
        return None

    items = {it["orig_index"]: it for it in rm.load_task_data(task)}
    tuning_idx = set(rm.freeze_tuning_indices(task, n_per_class=20))
    overlap = [i for i in overlap if i in items and i not in tuning_idx]
    if not overlap:
        return None

    gold = [items[i]["gold_label"] for i in overlap]
    pa = [rm.parse_answer(cache_a[i], task) or "UNPARSED" for i in overlap]
    pb = [rm.parse_answer(cache_b[i], task) or "UNPARSED" for i in overlap]
    kappa_a = cohen_kappa_score(gold, pa)
    kappa_b = cohen_kappa_score(gold, pb)
    kappa_ab = cohen_kappa_score(pa, pb)
    return {
        "task": task,
        "backend_tag": backend_tag,
        "tag_a": tag_a,
        "tag_b": tag_b,
        "n": len(overlap),
        "kappa_a": kappa_a,
        "kappa_b": kappa_b,
        "kappa_ab": kappa_ab,
    }


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    rows = {}
    for backend_tag in MODELS:
        for task in TASKS:
            r = score_task(task, backend_tag, "base")
            if r is None:
                continue
            key = (backend_tag, task)
            rows[key] = r
            lo, hi = r["kappa_ci"]
            print(f"{MODELS[backend_tag]:22s}  {task:22s}  "
                  f"N={r['n_eval']:4d}  κ={r['kappa']:.3f} [{lo:.3f}, {hi:.3f}]  "
                  f"acc={r['accuracy']*100:5.1f}%  legal={(1-r['n_unparsed']/max(1,r['n_eval']))*100:5.1f}%")

    # Tier A placement for binary (using the union of eval indices from any run,
    # conservative: intersection is safer)
    bin_runs = [rows[(b, "nostalgia_binary")] for b in MODELS if (b, "nostalgia_binary") in rows]
    if bin_runs:
        common_idx = set(bin_runs[0]["eval_orig_indices"])
        for r in bin_runs[1:]:
            common_idx &= set(r["eval_orig_indices"])
        common_idx = sorted(common_idx)
        per_coder, pairwise = tier_a_binary(common_idx)
        print("\n── Tier A (binary), per-coder vs gold κ (N_eval={}) ──".format(len(common_idx)))
        for c, k in per_coder:
            print(f"  {c}: κ = {k:.3f}")
        print("── pairwise (coder vs coder) κ ──")
        for (a, b), k in pairwise:
            print(f"  {a} vs {b}: κ = {k:.3f}")

    # Serialize
    out = {
        "config": {
            "models": MODELS,
            "tasks": TASKS,
            "tuning_seed": rm.TUNING_SEED,
            "tuning_n_per_class": 20,
            "bootstrap_resamples": BOOT_N,
            "codebook_path": str(rm.CODEBOOK_PATH),
            "gold_rule_binary": "nostalgic_at_least_3 (>=3 of 4 coders)",
            "gold_rule_subclass": "majority vote over coders' sub-labels on gold-nostalgic items; ties excluded",
        },
        "per_model_task": {
            f"{b}|{t}": {
                "n_eval": r["n_eval"],
                "kappa": r["kappa"],
                "kappa_ci": list(r["kappa_ci"]),
                "accuracy": r["accuracy"],
                "macro_f1": r["macro_f1"],
                "weighted_f1": r["weighted_f1"],
                "worst5_recall": [[lbl, float(rv), int(s)] for lbl, rv, s in r["worst5_recall"]],
                "top_confusions": [[list(pair), int(n)] for pair, n in r["top_confusions"]],
                "support": {k: int(v) for k, v in r["support"].items()},
                "n_unparsed": r["n_unparsed"],
            }
            for (b, t), r in rows.items()
        },
    }
    if bin_runs:
        out["tier_a_binary"] = {
            "n_eval": len(common_idx),
            "per_coder_vs_gold_kappa": [[c, float(k)] for c, k in per_coder],
            "pairwise_coder_kappa": [[list(p), float(k)] for p, k in pairwise],
        }

    # Tier A apples-to-apples: per-coder vs LOO-majority of the other 3 (MBIC-style)
    full_df = rm.load_round3()
    loo = binary_loo_distribution(full_df)
    print("\n── Tier A (binary), per-coder vs leave-one-out majority of the other 3 ──")
    print(f"  N items = {loo['n_items']}, pooled pairs = {loo['n_pooled_pairs']}")
    for c, k, n in loo["per_coder_vs_loo"]:
        print(f"  {c}: κ = {k:.3f}  (N={n})")
    plo, phi = loo["pooled_kappa_ci"]
    print(f"  pooled κ = {loo['pooled_kappa']:.3f}  [95% CI {plo:.3f}, {phi:.3f}]")
    print(f"  median per-coder κ = {loo['median_per_coder_kappa']:.3f}")
    print(f"  75th-pct per-coder κ = {loo['p75_per_coder_kappa']:.3f}")
    out["tier_a_binary_loo"] = loo

    # Prompt sensitivity (if 'rewrite_v1' caches exist)
    ps_rows = []
    for b in MODELS:
        for t in TASKS:
            ps = prompt_sensitivity(t, b, "base", "rewrite_v1")
            if ps is not None:
                ps_rows.append(ps)
                print(f"\nPS  {MODELS[b]} {t}: κ_base={ps['kappa_a']:.3f} κ_rw={ps['kappa_b']:.3f} inter={ps['kappa_ab']:.3f} (N={ps['n']})")
    if ps_rows:
        out["prompt_sensitivity"] = ps_rows

    out_path = ROOT / "mullerproksch_protocol_scores.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
