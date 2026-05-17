#!/usr/bin/env python3
"""
Full-scale prompt sensitivity: compare variant A (v6_stable, cached at
gilardi_results/cache_openrouter_{task}_full_v6.jsonl) against variant B
(rewrite_v1, cached at gilardi_results_rewrite/cache_openrouter_{task}_rewrite_v1.jsonl)
on the held-out eval split for frames_contentmod and frames_congress.
"""
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score, accuracy_score, f1_score

import reproduce_gilardi as rg

ROOT = Path(__file__).resolve().parents[1]
CACHE_A_DIR = ROOT / "results" / "gilardi"
CACHE_B_DIR = ROOT / "results" / "gilardi"
TUNING_N = 17
TUNING_SEED = 42
BOOT_N = 10_000
BOOT_SEED = 1
TASKS = ("frames_contentmod", "frames_congress")


def load_cache(path):
    out = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            out[rec["idx"]] = rec["raw_answer"]
    return out


def boot_ci(gold, pred, n_boot=BOOT_N, seed=BOOT_SEED):
    rng = np.random.default_rng(seed)
    gold = np.asarray(gold)
    pred = np.asarray(pred)
    n = len(gold)
    vals = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            vals[i] = cohen_kappa_score(gold[idx], pred[idx])
        except Exception:
            vals[i] = np.nan
    vals = vals[~np.isnan(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def boot_ci_pair(a, b, n_boot=BOOT_N, seed=BOOT_SEED + 1):
    rng = np.random.default_rng(seed)
    a = np.asarray(a)
    b = np.asarray(b)
    n = len(a)
    vals = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            vals[i] = cohen_kappa_score(a[idx], b[idx])
        except Exception:
            vals[i] = np.nan
    vals = vals[~np.isnan(vals)]
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def main():
    out_rows = []
    for task in TASKS:
        items = rg.load_task_data(task)
        n_items = len(items)
        rng = random.Random(TUNING_SEED)
        tuning_idx = set(rng.sample(range(n_items), TUNING_N))

        path_a = CACHE_A_DIR / f"cache_openrouter_{task}_full_v6.jsonl"
        path_b = CACHE_B_DIR / f"cache_openrouter_{task}_rewrite_v1.jsonl"
        a = load_cache(path_a)
        b = load_cache(path_b)
        shared = sorted(set(a) & set(b))

        gold, pred_a, pred_b = [], [], []
        for idx in shared:
            if idx in tuning_idx or idx >= n_items:
                continue
            gold.append(items[idx]["gold_label"])
            pred_a.append(rg.parse_answer(a[idx], task) or "UNPARSED")
            pred_b.append(rg.parse_answer(b[idx], task) or "UNPARSED")

        kappa_a = cohen_kappa_score(gold, pred_a)
        kappa_b = cohen_kappa_score(gold, pred_b)
        kappa_ab = cohen_kappa_score(pred_a, pred_b)
        ci_a = boot_ci(gold, pred_a)
        ci_b = boot_ci(gold, pred_b)
        ci_ab = boot_ci_pair(pred_a, pred_b)
        acc_a = accuracy_score(gold, pred_a)
        acc_b = accuracy_score(gold, pred_b)
        f1_a = f1_score(gold, pred_a, average="weighted", zero_division=0)
        f1_b = f1_score(gold, pred_b, average="weighted", zero_division=0)

        dist_a = Counter(pred_a)
        dist_b = Counter(pred_b)
        print(f"\n=== {task}  (N_eval={len(gold)}) ===")
        print(f"  variant A (v6_stable):     kappa={kappa_a:.3f} [{ci_a[0]:.3f}, {ci_a[1]:.3f}]  acc={acc_a*100:.1f}%  wF1={f1_a:.3f}")
        print(f"  variant B (rewrite_v1):    kappa={kappa_b:.3f} [{ci_b[0]:.3f}, {ci_b[1]:.3f}]  acc={acc_b*100:.1f}%  wF1={f1_b:.3f}")
        print(f"  inter-variant kappa:       {kappa_ab:.3f} [{ci_ab[0]:.3f}, {ci_ab[1]:.3f}]")
        print(f"  POLITICAL predictions A: {dist_a.get('POLITICAL', 0)}  B: {dist_b.get('POLITICAL', 0)}")
        print(f"  POLICY PRESCRIPTION A:   {dist_a.get('POLICY PRESCRIPTION AND EVALUATION', 0)}  B: {dist_b.get('POLICY PRESCRIPTION AND EVALUATION', 0)}")

        out_rows.append({
            "task": task,
            "n_eval": len(gold),
            "kappa_a": kappa_a, "ci_a": list(ci_a), "acc_a": acc_a, "f1_a": f1_a,
            "kappa_b": kappa_b, "ci_b": list(ci_b), "acc_b": acc_b, "f1_b": f1_b,
            "kappa_ab": kappa_ab, "ci_ab": list(ci_ab),
            "political_a": dist_a.get("POLITICAL", 0),
            "political_b": dist_b.get("POLITICAL", 0),
            "policy_a": dist_a.get("POLICY PRESCRIPTION AND EVALUATION", 0),
            "policy_b": dist_b.get("POLICY PRESCRIPTION AND EVALUATION", 0),
        })

    (ROOT / "gilardi_prompt_sensitivity.json").write_text(json.dumps(out_rows, indent=2))
    print("\nWrote gilardi_prompt_sensitivity.json")


if __name__ == "__main__":
    main()
