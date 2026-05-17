#!/usr/bin/env python3
"""
Protocol-compliant scoring of the cached Gilardi replication.

Re-scores `reproduce_gilardi.py`'s OLMo 3.1 32B Instruct caches into the metrics
required by the validation protocol in paper.tex:

    - Cohen's kappa vs gold with bootstrap 95% CI
    - Macro F1 and accuracy (supplementary)
    - Per-category recall, worst 5
    - Prompt sensitivity: kappa for v6_stable vs a second prompt variant on
      the 17-item per-task tuning sample, plus inter-variant kappa on the
      same items.
    - Held-out eval = full - tuning indices
    - Tier B only (Gilardi does not release per-coder labels)
"""

import json
import random
import argparse
import time
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.metrics import (
    cohen_kappa_score,
    f1_score,
    accuracy_score,
    recall_score,
)

import reproduce_gilardi as rg

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "results" / "gilardi"
TUNING_N = 17
TUNING_SEED = 42
BOOT_N = 10_000
BOOT_SEED = 1


def load_cache(path: Path):
    records = {}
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
    if n < 2:
        return float("nan"), float("nan")
    kappas = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                kappas[i] = cohen_kappa_score(gold[idx], pred[idx])
        except Exception:
            kappas[i] = np.nan
    kappas = kappas[~np.isnan(kappas)]
    if len(kappas) == 0:
        return float("nan"), float("nan")
    lo, hi = np.percentile(kappas, [2.5, 97.5])
    return float(lo), float(hi)


def cache_path_for(task, tag, backend_tag):
    return OUT_DIR / f"cache_{backend_tag}_{task}_{tag}.jsonl"


def score_task(task, tag="full_v6", backend_tag="openrouter"):
    items = rg.load_task_data(task)
    cache_path = cache_path_for(task, tag, backend_tag)
    if not cache_path.exists():
        raise FileNotFoundError(f"Cache not found: {cache_path}")
    raw = load_cache(cache_path)

    cached_idx = sorted(raw.keys())
    # Reproduce the 17-item tuning sample used by the hillclimb
    n_items = len(items)
    if n_items > TUNING_N:
        rng = random.Random(TUNING_SEED)
        tuning_idx = set(rng.sample(range(n_items), TUNING_N))
    else:
        tuning_idx = set()

    gold = []
    pred = []
    eval_gold = []
    eval_pred = []
    all_gold = []
    all_pred = []

    for idx in cached_idx:
        if idx >= len(items):
            continue
        g = items[idx]["gold_label"]
        p = rg.parse_answer(raw[idx], task) or "UNPARSED"
        all_gold.append(g)
        all_pred.append(p)
        if idx not in tuning_idx:
            eval_gold.append(g)
            eval_pred.append(p)

    # Full-set metrics
    kappa_full = cohen_kappa_score(all_gold, all_pred)
    lo_full, hi_full = bootstrap_kappa(all_gold, all_pred)
    acc_full = accuracy_score(all_gold, all_pred)
    f1m_full = f1_score(all_gold, all_pred, average="macro", zero_division=0)
    wf1_full = f1_score(all_gold, all_pred, average="weighted", zero_division=0)

    # Held-out eval (exclude tuning sample, if present)
    if eval_gold:
        kappa_eval = cohen_kappa_score(eval_gold, eval_pred)
        lo_eval, hi_eval = bootstrap_kappa(eval_gold, eval_pred)
        acc_eval = accuracy_score(eval_gold, eval_pred)
        f1m_eval = f1_score(eval_gold, eval_pred, average="macro", zero_division=0)
        wf1_eval = f1_score(eval_gold, eval_pred, average="weighted", zero_division=0)
        n_eval = len(eval_gold)
    else:
        kappa_eval = kappa_full
        lo_eval, hi_eval = lo_full, hi_full
        acc_eval = acc_full
        f1m_eval = f1m_full
        wf1_eval = wf1_full
        n_eval = len(all_gold)

    # Per-category recall on held-out eval
    labels = sorted(set(eval_gold))
    recall_by_label = {}
    support_by_label = Counter(eval_gold)
    for lbl in labels:
        g_arr = [1 if g == lbl else 0 for g in eval_gold]
        p_arr = [1 if p == lbl else 0 for p in eval_pred]
        if sum(g_arr) == 0:
            recall_by_label[lbl] = float("nan")
        else:
            recall_by_label[lbl] = recall_score(g_arr, p_arr, zero_division=0)

    worst5 = sorted(
        [(lbl, r, support_by_label[lbl]) for lbl, r in recall_by_label.items()],
        key=lambda t: (t[1], -t[2]),
    )[:5]

    # Top confusion pairs (gold, pred) where gold != pred
    cm_pairs = Counter()
    for g, p in zip(eval_gold, eval_pred):
        if g != p:
            cm_pairs[(g, p)] += 1
    top_conf = cm_pairs.most_common(5)

    # Legal label rate
    legal_rate = sum(1 for p in all_pred if p != "UNPARSED") / max(1, len(all_pred))

    return {
        "task": task,
        "cache_path": str(cache_path),
        "n_full": len(all_gold),
        "n_eval": n_eval,
        "n_tuning": len(all_gold) - n_eval,
        "kappa_full": kappa_full,
        "kappa_full_ci": (lo_full, hi_full),
        "kappa_eval": kappa_eval,
        "kappa_eval_ci": (lo_eval, hi_eval),
        "acc_full": acc_full,
        "acc_eval": acc_eval,
        "f1_macro_eval": f1m_eval,
        "f1_weighted_eval": wf1_eval,
        "legal_rate": legal_rate,
        "worst5_recall": worst5,
        "top_confusions": top_conf,
        "support": dict(support_by_label),
    }


def prompt_sensitivity(task, variant_a="v6_stable", variant_b="v2_avoid_generic", backend_tag="openrouter"):
    """Score variant_a vs variant_b on indices present in both caches.

    Returns kappa_a vs gold, kappa_b vs gold, inter-variant kappa between a and b,
    and N of the overlap.
    """
    items = rg.load_task_data(task)
    path_a = cache_path_for(task, variant_a, backend_tag)
    path_b = cache_path_for(task, variant_b, backend_tag)
    if not (path_a.exists() and path_b.exists()):
        return None
    a = load_cache(path_a)
    b = load_cache(path_b)
    overlap = sorted(set(a) & set(b))
    if not overlap:
        return None

    gold = [items[i]["gold_label"] for i in overlap if i < len(items)]
    pred_a = [rg.parse_answer(a[i], task) or "UNPARSED" for i in overlap if i < len(items)]
    pred_b = [rg.parse_answer(b[i], task) or "UNPARSED" for i in overlap if i < len(items)]

    kappa_a = cohen_kappa_score(gold, pred_a)
    kappa_b = cohen_kappa_score(gold, pred_b)
    kappa_ab = cohen_kappa_score(pred_a, pred_b)
    return {
        "task": task,
        "variant_a": variant_a,
        "variant_b": variant_b,
        "n": len(overlap),
        "kappa_a": kappa_a,
        "kappa_b": kappa_b,
        "kappa_inter": kappa_ab,
    }


TASKS = [
    "relevance",
    "problem_solution",
    "topics",
    "frames_contentmod",
    "frames_congress",
    "stance",
]


TASK_DISPLAY = {
    "relevance": "Relevance",
    "problem_solution": "Frames I Problem/Solution",
    "topics": "Topics",
    "frames_contentmod": "Frames II Content Moderation",
    "frames_congress": "Frames II US Congress",
    "stance": "Stance",
}


def _jsonable_results(results):
    return {
        t: {
            "cache_path": results[t]["cache_path"],
            "n_full": results[t]["n_full"],
            "n_eval": results[t]["n_eval"],
            "n_tuning": results[t]["n_tuning"],
            "kappa_eval": results[t]["kappa_eval"],
            "kappa_eval_ci": list(results[t]["kappa_eval_ci"]),
            "kappa_full": results[t]["kappa_full"],
            "kappa_full_ci": list(results[t]["kappa_full_ci"]),
            "acc_eval": results[t]["acc_eval"],
            "f1_macro_eval": results[t]["f1_macro_eval"],
            "f1_weighted_eval": results[t]["f1_weighted_eval"],
            "legal_rate": results[t]["legal_rate"],
            "worst5_recall": [
                [lbl, float(r), int(s)] for lbl, r, s in results[t]["worst5_recall"]
            ],
            "top_confusions": [
                [list(pair), int(n)] for pair, n in results[t]["top_confusions"]
            ],
            "support": {k: int(v) for k, v in results[t]["support"].items()},
        }
        for t in results
    }


def load_baseline(path):
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text()).get("per_task", {})
    except Exception:
        return {}


def write_research_note(path, results, config, baseline=None):
    baseline = baseline or {}
    lines = []
    lines.append("# Research note: GPT-5.5 escalation on Gilardi Frames II")
    lines.append("")
    lines.append(f"Date: {time.strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    lines.append("## Question")
    lines.append("")
    lines.append(
        "Do the weak OLMo 3.1 32B results on Gilardi Frames II reflect model capacity, "
        "or do they persist under a frontier-model stress test?"
    )
    lines.append("")
    lines.append("## Setup")
    lines.append("")
    lines.append(f"- Model: `{config['model']}`")
    lines.append(f"- Backend/cache tag: `{config['backend']}` / `{config['tag']}`")
    lines.append("- Concurrency: 1")
    lines.append(f"- Held-out scoring: full cached set minus the {TUNING_N}-item tuning sample from seed {TUNING_SEED}")
    lines.append(f"- Uncertainty: {config['bootstrap_resamples']:,}-resample percentile bootstrap 95% CI for Cohen's kappa")
    lines.append("- Prompt/addendum: published Gilardi frame codebook plus the pre-existing task-specific guidance in `reproduce_gilardi.py`.")
    lines.append("")
    lines.append("## Results")
    lines.append("")
    has_baseline = any(t in baseline for t in results)
    if has_baseline:
        lines.append("| Task | N eval | GPT-5.5 kappa | 95% CI | OLMo kappa | Delta | Accuracy | Legal |")
        lines.append("|---|---:|---:|---|---:|---:|---:|---:|")
    else:
        lines.append("| Task | N eval | GPT-5.5 kappa | 95% CI | Accuracy | Legal |")
        lines.append("|---|---:|---:|---|---:|---:|")

    for task, r in results.items():
        lo, hi = r["kappa_eval_ci"]
        display = TASK_DISPLAY.get(task, task)
        if has_baseline:
            b = baseline.get(task, {})
            b_k = b.get("kappa_eval")
            b_str = f"{b_k:.3f}" if isinstance(b_k, (int, float)) else "NA"
            delta = r["kappa_eval"] - b_k if isinstance(b_k, (int, float)) else None
            delta_str = f"{delta:+.3f}" if delta is not None else "NA"
            lines.append(
                f"| {display} | {r['n_eval']} | {r['kappa_eval']:.3f} | "
                f"[{lo:.3f}, {hi:.3f}] | {b_str} | {delta_str} | "
                f"{r['acc_eval']*100:.1f}% | {r['legal_rate']*100:.1f}% |"
            )
        else:
            lines.append(
                f"| {display} | {r['n_eval']} | {r['kappa_eval']:.3f} | "
                f"[{lo:.3f}, {hi:.3f}] | {r['acc_eval']*100:.1f}% | {r['legal_rate']*100:.1f}% |"
            )

    lines.append("")
    lines.append("## Error structure")
    for task, r in results.items():
        lines.append("")
        lines.append(f"### {TASK_DISPLAY.get(task, task)}")
        lines.append("")
        lines.append("Worst recall categories:")
        for lbl, rec, sup in r["worst5_recall"]:
            lines.append(f"- `{lbl}`: recall {rec:.2f}, support {sup}")
        lines.append("")
        lines.append("Dominant confusions:")
        if r["top_confusions"]:
            for (gold, pred), n in r["top_confusions"]:
                lines.append(f"- `{gold}` -> `{pred}`: {n}")
        else:
            lines.append("- None.")

    lines.append("")
    lines.append("## Interpretation")
    lines.append("")
    if has_baseline:
        for task, r in results.items():
            b = baseline.get(task, {})
            b_k = b.get("kappa_eval")
            if not isinstance(b_k, (int, float)):
                continue
            delta = r["kappa_eval"] - b_k
            display = TASK_DISPLAY.get(task, task)
            if delta < 0.05:
                outcome = "small gain"
            elif delta <= 0.15:
                outcome = "moderate gain"
            else:
                outcome = "large gain"
            lines.append(f"- {display}: {outcome} over OLMo (delta {delta:+.3f}).")
    else:
        lines.append("- No baseline JSON was available, so this note does not compute OLMo deltas.")

    lines.append("")
    lines.append("## Artifacts")
    lines.append("")
    lines.append(f"- Protocol scores JSON: `{config['output']}`")
    for task, r in results.items():
        lines.append(f"- {TASK_DISPLAY.get(task, task)} cache: `{r['cache_path']}`")

    Path(path).write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Protocol-score cached Gilardi runs")
    parser.add_argument("--backend-tag", default="openrouter", help="Cache backend tag, e.g. openrouter or codex_chatgpt")
    parser.add_argument("--tag", default="full_v6", help="Cache run tag")
    parser.add_argument("--tasks", default=",".join(TASKS), help="Comma-separated tasks to score")
    parser.add_argument("--output", default=str(ROOT / "gilardi_protocol_scores.json"), help="Output JSON path")
    parser.add_argument("--model", default="allenai/olmo-3.1-32b-instruct", help="Model name for metadata")
    parser.add_argument("--backend-name", default="openrouter", help="Backend name for metadata")
    parser.add_argument("--baseline-json", default="", help="Optional baseline protocol JSON for deltas")
    parser.add_argument("--note-output", default="", help="Optional internal research note markdown path")
    parser.add_argument("--skip-prompt-sensitivity", action="store_true", help="Skip overlap prompt-sensitivity scoring")
    args = parser.parse_args()

    tasks = [t.strip() for t in args.tasks.split(",") if t.strip()]

    print(f"Scoring {args.backend_tag}/{args.tag} caches...\n")
    results = {}
    for t in tasks:
        r = score_task(t, args.tag, args.backend_tag)
        results[t] = r
        lo, hi = r["kappa_eval_ci"]
        print(
            f"{t:20s}  N_eval={r['n_eval']:5d}  "
            f"kappa={r['kappa_eval']:.3f} [{lo:.3f}, {hi:.3f}]  "
            f"acc={r['acc_eval']*100:.1f}%  "
            f"wF1={r['f1_weighted_eval']:.3f}  "
            f"legal={r['legal_rate']*100:.1f}%"
        )

    ps_rows = []
    if not args.skip_prompt_sensitivity:
        print("\nPrompt sensitivity: v6_stable vs v2_avoid_generic (on overlap)...\n")
        for t in tasks:
            ps = prompt_sensitivity(t, "v6_stable", "v2_avoid_generic", args.backend_tag)
            if ps is None:
                continue
            ps_rows.append(ps)
            print(
                f"{t:20s}  N={ps['n']:3d}  "
                f"kappa_v6={ps['kappa_a']:.3f}  "
                f"kappa_v2={ps['kappa_b']:.3f}  "
                f"inter-variant kappa={ps['kappa_inter']:.3f}"
            )

    # Save machine-readable summary
    out = {
        "per_task": _jsonable_results(results),
        "prompt_sensitivity": ps_rows,
        "config": {
            "model": args.model,
            "backend": args.backend_name,
            "backend_tag": args.backend_tag,
            "tag": args.tag,
            "tuning_n_per_task": TUNING_N,
            "tuning_seed": TUNING_SEED,
            "bootstrap_resamples": BOOT_N,
        },
    }
    out_path = Path(args.output)
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nWrote {out_path}")

    if args.note_output:
        note_config = dict(out["config"])
        note_config["output"] = str(out_path)
        baseline = load_baseline(args.baseline_json)
        write_research_note(args.note_output, results, note_config, baseline)
        print(f"Wrote {args.note_output}")

    # Print details for the report
    print("\n" + "=" * 70)
    print("Per-task details (held-out eval)")
    print("=" * 70)
    for t in tasks:
        r = results[t]
        lo, hi = r["kappa_eval_ci"]
        print(f"\n## {t}  (N_eval={r['n_eval']}, N_tuning={r['n_tuning']})")
        print(f"  kappa = {r['kappa_eval']:.3f}  95% CI [{lo:.3f}, {hi:.3f}]")
        print(f"  macro F1 = {r['f1_macro_eval']:.3f}, weighted F1 = {r['f1_weighted_eval']:.3f}")
        print(f"  accuracy = {r['acc_eval']*100:.1f}%")
        print(f"  worst-5 recall:")
        for lbl, rec, sup in r["worst5_recall"]:
            print(f"    {lbl:45s}  recall={rec:.2f}  support={sup}")
        print(f"  top confusions (gold -> pred, count):")
        for (g, p), n in r["top_confusions"]:
            print(f"    {g:30s} -> {p:30s}  {n}")


if __name__ == "__main__":
    main()
