#!/usr/bin/env python3
"""
Full-dev BFRS run with Nemotron 3 Super 120B via OpenRouter.
Uses v5 guidance, paid→free fallback, bootstrap CI.

Output: bfrs_results/cache_nemotron_bfrs_v5_full.jsonl  (resumable)
        bfrs_results/bfrs_nemotron_v5_full_report.md
"""

import os
import re
import json
import time
import random
import sys
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import numpy as np
from sklearn.metrics import f1_score, classification_report, cohen_kappa_score
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# ── Paths ────────────────────────────────────────────────────────────────────
DATAVERSE = Path(__file__).resolve().parents[1] / "external" / "dataverse_files"
CODEBOOK_DIR = DATAVERSE / "data" / "codebooks"
TRAIN_DEV_TEST_DIR = DATAVERSE / "data" / "train_dev_test"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "bfrs"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── OpenRouter config ────────────────────────────────────────────────────────
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_PAID = "nvidia/nemotron-3-super-120b-a12b"
MODEL_FREE = "nvidia/nemotron-3-super-120b-a12b:free"
MODELS_FALLBACK = [MODEL_PAID, MODEL_FREE]

MAX_WORKERS = 2
TEMPERATURE = 0.6

# ── Guidance ─────────────────────────────────────────────────────────────────
GUIDANCE_FILE = Path(__file__).resolve().parents[1] / "guidance" / "bfrs_guidance_v5.txt"

# ── Codebook parsing (same as reproduce_halterman.py) ────────────────────────

def parse_codebook():
    with open(CODEBOOK_DIR / "bfrs_codebook_new_format.txt", encoding="utf-8") as f:
        codebook = f.read()

    instructions_raw, categories_raw = codebook.split("### Categories ###")
    instructions_raw = instructions_raw.strip().replace("### Instructions ###", "").strip()
    instruction_dict = {}
    for line in instructions_raw.split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            if value.strip():
                instruction_dict[key.strip()] = value.strip()

    codebook_list = []
    for section in categories_raw.split("\n\n"):
        try:
            section_list = section.strip().split("\n")
            section_dict = {"Category": section_list[0].strip()}
            for line in section_list[1:]:
                line = line.strip()
                if line.startswith("--") or not line:
                    continue
                if ":" in line:
                    key, value = line.split(":", 1)
                    if value.strip():
                        section_dict[key.strip()] = value.strip()
        except ValueError:
            pass
        codebook_list.append(section_dict)
    codebook_list = [i for i in codebook_list if "Label" in i]
    return codebook_list, instruction_dict


def build_messages(doc, meta, context, codebook_list, instruction_dict, guidance):
    category_parts = []
    for section in codebook_list:
        category_parts.append("\n".join(f"{k}: {v}" for k, v in section.items()).strip())
    categories = "\n\n".join(category_parts).strip()

    context_str = f'\n\nTo provide some context for your coding, here\'s the previous passage: "{context}".' if context else ""
    meta_str = f"\n\nThe following is {meta}." if meta else ""

    system_message = (
        f"Instructions: {instruction_dict['Instruction']}\n"
        f"Task Type: {instruction_dict['Task']}"
    )
    if guidance:
        system_message += f"\nAdditional Guidance: {guidance.strip()}"

    user_message = f"Categories:\n{categories}{context_str}{meta_str}\n\nDocument: {doc}"
    user_message += "\n\n" + instruction_dict["Output Reminder"]

    return system_message, user_message


# ── Label parsing ────────────────────────────────────────────────────────────

def parse_answer(raw, allowed_labels):
    if not raw:
        return None
    cleaned = re.sub(re.escape(r"\_"), "_", raw).upper()
    # Remove think tags
    cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL).strip()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(allowed_labels, key=len, reverse=True))
    match = re.findall(label_regex, cleaned)
    return match[0] if match else None


# ── OpenRouter API with paid→free fallback ───────────────────────────────────

def _call_single(system_msg, user_msg, model_id):
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/codebooks",
        "X-Title": "BFRS Full Dev Experiment",
    }
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": 2048,
    }

    for attempt in range(3):
        try:
            resp = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=180)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            reasoning = msg.get("reasoning", "") or ""
            return content, reasoning
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = ""
            try:
                body = e.response.text[:300]
            except Exception:
                pass
            print(f"  [HTTP {status} attempt {attempt+1}/3 model={model_id}: {body}]", flush=True)
            if status == 429:
                time.sleep(30 * (attempt + 1))
            elif attempt < 2:
                time.sleep(5 * (attempt + 1))
            else:
                return "", ""
        except Exception as e:
            print(f"  [error attempt {attempt+1}/3: {e}]", flush=True)
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
            else:
                return "", ""


def call_openrouter(system_msg, user_msg):
    """Try paid endpoint first, fall back to free on empty response."""
    for model_id in MODELS_FALLBACK:
        content, reasoning = _call_single(system_msg, user_msg, model_id)
        if content.strip():
            return content, reasoning
    return "", ""


# ── Bootstrap CI ─────────────────────────────────────────────────────────────

def bootstrap_ci(true_labels, pred_labels, n_boot=2000, ci=0.95, seed=42):
    """Bootstrap 95% CI for Cohen's kappa and weighted F1."""
    rng = np.random.RandomState(seed)
    n = len(true_labels)
    true_arr = np.array(true_labels)
    pred_arr = np.array(pred_labels)

    kappas = []
    wf1s = []
    for _ in range(n_boot):
        idx = rng.choice(n, size=n, replace=True)
        t = true_arr[idx]
        p = pred_arr[idx]
        try:
            k = cohen_kappa_score(t, p)
            f = f1_score(t, p, average="weighted", zero_division=0)
            kappas.append(k)
            wf1s.append(f)
        except Exception:
            continue

    alpha = (1 - ci) / 2
    kappas = sorted(kappas)
    wf1s = sorted(wf1s)

    return {
        "kappa_lo": kappas[int(alpha * len(kappas))],
        "kappa_hi": kappas[int((1 - alpha) * len(kappas))],
        "wf1_lo": wf1s[int(alpha * len(wf1s))],
        "wf1_hi": wf1s[int((1 - alpha) * len(wf1s))],
        "n_boot": len(kappas),
    }


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 70, flush=True)
    print("BFRS Full-Dev Run — Nemotron 3 Super 120B via OpenRouter", flush=True)
    print(f"Paid model:  {MODEL_PAID}", flush=True)
    print(f"Free model:  {MODEL_FREE}", flush=True)
    print(f"Temperature: {TEMPERATURE}", flush=True)
    print(f"Workers:     {MAX_WORKERS}", flush=True)
    print("=" * 70, flush=True)

    # Load data
    df = pd.read_csv(TRAIN_DEV_TEST_DIR / "bfrs_dev.csv")
    eval_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    print(f"\nDataset: {len(df)} rows, {len(eval_indices)} with labels", flush=True)

    # Load codebook and guidance
    codebook_list, instruction_dict = parse_codebook()
    allowed_labels = [s["Label"] for s in codebook_list]
    guidance = GUIDANCE_FILE.read_text().strip()
    print(f"Guidance: {guidance[:80]}...", flush=True)
    print(f"Allowed labels: {allowed_labels}", flush=True)

    # Cache
    cache_path = RESULTS_DIR / "cache_nemotron_bfrs_v5_full.jsonl"
    cache = {}
    if cache_path.exists():
        with open(cache_path) as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line.strip())
                    if rec.get("raw_answer", "").strip():
                        cache[rec["idx"]] = rec

    # Build messages for uncached items
    to_process = []
    for idx in eval_indices:
        if idx in cache:
            continue
        row = df.iloc[idx]
        doc = row["text"]
        meta = row["meta"] if "meta" in df.columns and pd.notna(row.get("meta")) else None
        ctx = row["context"] if "context" in df.columns and pd.notna(row.get("context")) else None
        sys_msg, usr_msg = build_messages(doc, meta, ctx, codebook_list, instruction_dict, guidance)
        to_process.append((idx, sys_msg, usr_msg))

    print(f"\n{len(eval_indices)} items total, {len(cache)} cached, {len(to_process)} to call", flush=True)

    # Run inference
    if to_process:
        start_time = time.time()
        completed = 0
        empty_count = 0

        def _call(args):
            idx, sys_msg, usr_msg = args
            t0 = time.time()
            content, reasoning = call_openrouter(sys_msg, usr_msg)
            return idx, content, reasoning, time.time() - t0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(_call, item): item for item in to_process}
            for future in as_completed(futures):
                idx, content, reasoning, elapsed = future.result()

                if not content.strip():
                    empty_count += 1
                    print(f"  [EMPTY response idx={idx}, skipping]", flush=True)
                    continue

                rec = {"idx": idx, "raw_answer": content}
                if reasoning:
                    rec["reasoning"] = reasoning
                cache[idx] = rec
                with open(cache_path, "a") as f:
                    f.write(json.dumps(rec) + "\n")

                completed += 1
                if completed % 100 == 0:
                    elapsed_total = time.time() - start_time
                    rate = completed / elapsed_total * 3600
                    remaining = (len(to_process) - completed) / max(rate / 3600, 0.001)
                    print(
                        f"  [{completed}/{len(to_process)}] "
                        f"last={elapsed:.1f}s, rate={rate:.0f}/hr, "
                        f"ETA={remaining/60:.0f}min, empty={empty_count}",
                        flush=True,
                    )

        elapsed_total = time.time() - start_time
        print(f"\nInference done: {completed} completed, {empty_count} empty, {elapsed_total/60:.1f}min total", flush=True)

    # Evaluate
    true_labels = []
    pred_labels = []
    missing = 0
    for idx in eval_indices:
        if idx not in cache:
            missing += 1
            continue
        true_labels.append(df.iloc[idx]["label"])
        raw = cache[idx]["raw_answer"]
        parsed = parse_answer(raw, allowed_labels)
        pred_labels.append(parsed if parsed else "NA")

    if missing:
        print(f"\n[WARNING: {missing} items had no valid response]", flush=True)

    n_eval = len(true_labels)
    kappa = cohen_kappa_score(true_labels, pred_labels)
    wf1 = f1_score(true_labels, pred_labels, average="weighted", zero_division=0)
    accuracy = sum(1 for t, p in zip(true_labels, pred_labels) if t == p) / n_eval
    legal = sum(1 for p in pred_labels if p != "NA") / n_eval * 100

    print(f"\n{'='*70}", flush=True)
    print(f"RESULTS: n={n_eval}", flush=True)
    print(f"  Cohen's kappa:  {kappa:.4f}", flush=True)
    print(f"  Weighted F1:    {wf1:.4f}", flush=True)
    print(f"  Accuracy:       {accuracy:.4f}", flush=True)
    print(f"  Legal label %:  {legal:.1f}%", flush=True)

    # Bootstrap CI
    print(f"\nBootstrapping CI (2000 resamples)...", flush=True)
    ci = bootstrap_ci(true_labels, pred_labels)
    print(f"  kappa 95% CI:   [{ci['kappa_lo']:.4f}, {ci['kappa_hi']:.4f}]", flush=True)
    print(f"  wF1   95% CI:   [{ci['wf1_lo']:.4f}, {ci['wf1_hi']:.4f}]", flush=True)

    # Confusion
    confusion = Counter()
    for t, p in zip(true_labels, pred_labels):
        if t != p:
            confusion[(t, p)] += 1

    print(f"\nTop confusion pairs:", flush=True)
    for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:15]:
        print(f"  {t:45s} -> {p:20s}  {c}", flush=True)

    # Per-label stats
    label_set = sorted(set(true_labels))
    print(f"\nPer-label performance:", flush=True)
    for lbl in label_set:
        true_count = sum(1 for t in true_labels if t == lbl)
        pred_count = sum(1 for p in pred_labels if p == lbl)
        correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == lbl and p == lbl)
        recall = correct / true_count if true_count > 0 else 0
        precision = correct / pred_count if pred_count > 0 else 0
        print(f"  {lbl:45s} true={true_count:4d} pred={pred_count:4d} correct={correct:4d} P={precision:.2f} R={recall:.2f}", flush=True)

    report = classification_report(true_labels, pred_labels, zero_division=0)
    print(f"\nFull classification report:\n{report}", flush=True)
    print("=" * 70, flush=True)

    # Write report
    report_path = RESULTS_DIR / "bfrs_nemotron_v5_full_report.md"
    with open(report_path, "w") as f:
        f.write("# BFRS Full-Dev — Nemotron 3 Super 120B × v5 Guidance\n\n")
        f.write(f"- **Date**: {time.strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"- **Model**: {MODEL_PAID} (paid→free fallback)\n")
        f.write(f"- **Dataset**: BFRS dev, {n_eval} items scored\n")
        f.write(f"- **Temperature**: {TEMPERATURE}\n")
        f.write(f"- **Guidance**: v5 (balanced ASSN/TERR/OTHER)\n\n")
        f.write("## Results\n\n")
        f.write(f"| Metric | Value | 95% CI |\n")
        f.write(f"|--------|-------|--------|\n")
        f.write(f"| Cohen's kappa | {kappa:.4f} | [{ci['kappa_lo']:.4f}, {ci['kappa_hi']:.4f}] |\n")
        f.write(f"| Weighted F1 | {wf1:.4f} | [{ci['wf1_lo']:.4f}, {ci['wf1_hi']:.4f}] |\n")
        f.write(f"| Accuracy | {accuracy:.4f} | — |\n")
        f.write(f"| Legal label rate | {legal:.1f}% | — |\n")
        if missing:
            f.write(f"| Missing responses | {missing} | — |\n")
        f.write(f"\n## Confusion (top 15)\n\n")
        f.write(f"| True | Predicted | Count |\n")
        f.write(f"|------|-----------|-------|\n")
        for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:15]:
            f.write(f"| {t} | {p} | {c} |\n")
        f.write(f"\n## Per-label\n\n")
        f.write(f"| Label | True | Pred | Correct | P | R |\n")
        f.write(f"|-------|------|------|---------|---|---|\n")
        for lbl in label_set:
            true_count = sum(1 for t in true_labels if t == lbl)
            pred_count = sum(1 for p in pred_labels if p == lbl)
            correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == lbl and p == lbl)
            recall = correct / true_count if true_count > 0 else 0
            precision = correct / pred_count if pred_count > 0 else 0
            f.write(f"| {lbl} | {true_count} | {pred_count} | {correct} | {precision:.2f} | {recall:.2f} |\n")
        f.write(f"\n## Classification Report\n\n```\n{report}\n```\n")
        f.write(f"\n## Guidance (v5)\n\n```\n{guidance}\n```\n")

    print(f"\nReport saved to {report_path}", flush=True)
    print(f"Cache at {cache_path}", flush=True)


if __name__ == "__main__":
    main()
