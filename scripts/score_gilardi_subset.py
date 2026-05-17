#!/usr/bin/env python3
"""Score cached Gilardi predictions on explicit index subsets."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score, recall_score

import reproduce_gilardi as rg

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results" / "gilardi"


def load_cache(path):
    rows = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        rows[int(rec["idx"])] = rec["raw_answer"]
    return rows


def bootstrap_kappa(gold, pred, n_boot=2000, seed=1):
    rng = np.random.default_rng(seed)
    gold = np.asarray(gold)
    pred = np.asarray(pred)
    if len(gold) < 2:
        return float("nan"), float("nan")
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(gold), size=len(gold))
        try:
            k = cohen_kappa_score(gold[idx], pred[idx])
        except Exception:
            continue
        if not np.isnan(k):
            vals.append(k)
    if not vals:
        return float("nan"), float("nan")
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def score_task(task, backend_tag, tag, include_indices=None, exclude_indices=None):
    items = rg.load_task_data(task)
    path = RESULTS_DIR / f"cache_{backend_tag}_{task}_{tag}.jsonl"
    if not path.exists():
        raise FileNotFoundError(path)
    raw = load_cache(path)
    indices = sorted(raw)
    if include_indices is not None:
        allowed = {int(i) for i in include_indices}
        indices = [i for i in indices if i in allowed]
    if exclude_indices is not None:
        blocked = {int(i) for i in exclude_indices}
        indices = [i for i in indices if i not in blocked]

    gold = []
    pred = []
    for idx in indices:
        if idx >= len(items):
            continue
        gold.append(items[idx]["gold_label"])
        pred.append(rg.parse_answer(raw[idx], task) or "UNPARSED")

    kappa = cohen_kappa_score(gold, pred) if gold else float("nan")
    lo, hi = bootstrap_kappa(gold, pred)
    acc = accuracy_score(gold, pred) if gold else float("nan")
    macro_f1 = f1_score(gold, pred, average="macro", zero_division=0) if gold else float("nan")
    weighted_f1 = f1_score(gold, pred, average="weighted", zero_division=0) if gold else float("nan")
    legal = sum(1 for p in pred if p != "UNPARSED") / max(1, len(pred))

    support = Counter(gold)
    recall_rows = []
    for label in sorted(support):
        g_bin = [1 if g == label else 0 for g in gold]
        p_bin = [1 if p == label else 0 for p in pred]
        recall_rows.append((label, recall_score(g_bin, p_bin, zero_division=0), support[label]))
    worst = sorted(recall_rows, key=lambda row: (row[1], -row[2]))[:8]

    conf = Counter()
    examples = defaultdict(list)
    for idx, g, p in zip(indices, gold, pred):
        if g != p:
            conf[(g, p)] += 1
            if len(examples[(g, p)]) < 3:
                examples[(g, p)].append(idx)
    top_conf = conf.most_common(12)

    return {
        "task": task,
        "cache_path": str(path),
        "n": len(gold),
        "kappa": kappa,
        "kappa_ci": [lo, hi],
        "accuracy": acc,
        "f1_macro": macro_f1,
        "f1_weighted": weighted_f1,
        "legal_rate": legal,
        "support": dict(support),
        "pred_distribution": dict(Counter(pred)),
        "worst_recall": [[label, float(rec), int(sup)] for label, rec, sup in worst],
        "top_confusions": [
            {
                "gold": g,
                "pred": p,
                "count": int(n),
                "example_indices": examples[(g, p)],
            }
            for (g, p), n in top_conf
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend-tag", default="codex_chatgpt")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--tasks", default="frames_contentmod,frames_congress")
    parser.add_argument("--include-indices-json", default="")
    parser.add_argument("--exclude-indices-json", default="")
    parser.add_argument("--output-json", default="")
    args = parser.parse_args()

    include = json.loads(Path(args.include_indices_json).read_text()) if args.include_indices_json else {}
    exclude = json.loads(Path(args.exclude_indices_json).read_text()) if args.exclude_indices_json else {}

    out = {"per_task": {}}
    for task in [t.strip() for t in args.tasks.split(",") if t.strip()]:
        result = score_task(
            task,
            args.backend_tag,
            args.tag,
            include_indices=include.get(task) if include else None,
            exclude_indices=exclude.get(task) if exclude else None,
        )
        out["per_task"][task] = result
        lo, hi = result["kappa_ci"]
        print(
            f"{task:20s} N={result['n']:4d} "
            f"kappa={result['kappa']:.3f} [{lo:.3f}, {hi:.3f}] "
            f"acc={result['accuracy']*100:.1f}% legal={result['legal_rate']*100:.1f}%"
        )
        print("  top confusions:")
        for row in result["top_confusions"][:8]:
            print(f"    {row['gold']} -> {row['pred']}: {row['count']}  examples={row['example_indices']}")

    if args.output_json:
        Path(args.output_json).write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
