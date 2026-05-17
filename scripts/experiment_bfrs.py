#!/usr/bin/env python3
"""
Quick experiment runner: BFRS × GPT-5.4-mini flex × prompt tuning.
Runs 100-item samples and reports weighted F1 + confusion.
"""

import os
import json
import time
import random
import hashlib
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import numpy as np
from sklearn.metrics import f1_score, classification_report
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATAVERSE = Path(__file__).resolve().parents[1] / "external" / "dataverse_files"
CODEBOOK_DIR = DATAVERSE / "data" / "codebooks"
TRAIN_DEV_TEST_DIR = DATAVERSE / "data" / "train_dev_test"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "halterman" / "experiments"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Config ──────────────────────────────────────────────────────────────────
MODEL = "gpt-5.4-mini-2026-03-17"
API_URL = "https://api.openai.com/v1/chat/completions"
DATASET = "bfrs"
SAMPLE_SIZE = 100
SAMPLE_SEED = 42
MAX_WORKERS = 10

# ── Load data and codebook ──────────────────────────────────────────────────

def load_bfrs_dev():
    df = pd.read_csv(TRAIN_DEV_TEST_DIR / "bfrs_dev.csv")
    return df

def load_codebook_structured():
    with open(CODEBOOK_DIR / "bfrs_codebook_new_format.txt") as f:
        return f.read()

def load_codebook_original():
    with open(CODEBOOK_DIR / "bfrs_codebook_original_format.txt") as f:
        return f.read()

def parse_structured_codebook():
    """Parse into (codebook_list, instruction_dict) like the main script."""
    raw = load_codebook_structured()
    instructions_raw, categories_raw = raw.split("### Categories ###")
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


def build_messages_structured(doc, meta, context, codebook_list, instruction_dict, guidance=None):
    """Build system + user messages in structured format."""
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


def build_messages_original(doc, codebook_text, instruction_dict, guidance=None):
    """Build system + user messages in original format."""
    system_message = (
        f"Instructions: {instruction_dict['Instruction']}\n\nCategories:\n{codebook_text}"
    )
    if guidance:
        system_message += f"\n\nAdditional Guidance: {guidance.strip()}"
    user_message = f"Document: {doc}"
    return system_message, user_message


# ── API calls ───────────────────────────────────────────────────────────────

import re

ALLOWED_LABELS = [
    "ASSASSINATION", "DRONE_ASSASSINATION", "ATTACK_ON_STATE",
    "CONVENTIONAL_ATTACK_ON_GOV_FORCES", "GUERILLA_ATTACK_ON_GOV_FORCES",
    "GOV_ATTACK_ON_NONSTATE_COMBATANTS", "GOV_ATTACK_ON_CIVILIANS",
    "RIOT", "TERRORISM", "THREAT_OF_VIOLENCE",
    "VIOLENT_POLITICAL_DEMONSTRATION", "OTHER",
]

def parse_answer(raw):
    if not raw:
        return None
    cleaned = re.sub(re.escape(r"\_"), "_", raw).upper()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(ALLOWED_LABELS, key=len, reverse=True))
    match = re.findall(label_regex, cleaned)
    return match[0] if match else None


def call_openai(system_msg, user_msg, reasoning_effort="low", service_tier="flex"):
    api_key = os.environ.get("OPENAI_API_KEY", "")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "developer", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 1.0,
        "reasoning_effort": reasoning_effort,
    }
    if service_tier:
        payload["service_tier"] = service_tier

    for attempt in range(3):
        try:
            resp = requests.post(API_URL, json=payload, headers=headers, timeout=300)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "") or ""
            return content, reasoning
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = ""
            try:
                body = e.response.text[:300]
            except Exception:
                pass
            print(f"  [HTTP {status} attempt {attempt+1}/3: {body}]")
            if status == 429:
                time.sleep(10 * (attempt + 1))
            elif attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return "", ""
        except Exception as e:
            print(f"  [error attempt {attempt+1}/3: {e}]")
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return "", ""


# ── Experiment runner ───────────────────────────────────────────────────────

def run_experiment(
    name: str,
    guidance: str = None,
    reasoning_effort: str = "low",
    codebook_type: str = "structured",
    service_tier: str = "flex",
    sample_indices: list = None,
):
    """Run a single experiment variant and return results."""
    df = load_bfrs_dev()
    codebook_list, instruction_dict = parse_structured_codebook()
    original_codebook = load_codebook_original()

    if sample_indices is None:
        rng = random.Random(SAMPLE_SEED)
        valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
        sample_indices = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    # Build cache key from experiment params
    cache_key = hashlib.md5(
        json.dumps({"name": name, "guidance": guidance, "effort": reasoning_effort,
                     "codebook": codebook_type, "tier": service_tier,
                     "indices": sample_indices}, sort_keys=True).encode()
    ).hexdigest()[:12]
    cache_path = RESULTS_DIR / f"cache_{name}_{cache_key}.jsonl"

    # Load existing cache
    cache = {}
    if cache_path.exists():
        with open(cache_path) as f:
            for line in f:
                rec = json.loads(line.strip())
                cache[rec["idx"]] = rec

    # Build messages for uncached items
    to_process = []
    for idx in sample_indices:
        if idx in cache:
            continue
        row = df.iloc[idx]
        doc = row["text"]
        meta = row["meta"] if "meta" in df.columns and pd.notna(row.get("meta")) else None
        ctx = row["context"] if "context" in df.columns and pd.notna(row.get("context")) else None

        if codebook_type == "structured":
            sys_msg, usr_msg = build_messages_structured(
                doc, meta, ctx, codebook_list, instruction_dict, guidance=guidance
            )
        else:
            sys_msg, usr_msg = build_messages_original(
                doc, original_codebook, instruction_dict, guidance=guidance
            )
        to_process.append((idx, sys_msg, usr_msg))

    print(f"[{name}] {len(sample_indices)} items, {len(cache)} cached, {len(to_process)} to call")

    if to_process:
        def _call(args):
            idx, sys_msg, usr_msg = args
            t0 = time.time()
            content, reasoning = call_openai(sys_msg, usr_msg,
                                              reasoning_effort=reasoning_effort,
                                              service_tier=service_tier)
            return idx, content, reasoning, time.time() - t0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(_call, item): item for item in to_process}
            done = 0
            for future in as_completed(futures):
                idx, content, reasoning, elapsed = future.result()
                rec = {"idx": idx, "raw_answer": content}
                if reasoning:
                    rec["reasoning"] = reasoning
                cache[idx] = rec
                with open(cache_path, "a") as f:
                    f.write(json.dumps(rec) + "\n")
                done += 1
                if done % 20 == 0:
                    print(f"  [{done}/{len(to_process)}]")

    # Evaluate
    true_labels = []
    pred_labels = []
    raw_preds = []
    for idx in sample_indices:
        true_labels.append(df.iloc[idx]["label"])
        raw = cache[idx]["raw_answer"]
        raw_preds.append(raw)
        parsed = parse_answer(raw)
        pred_labels.append(parsed if parsed else "NA")

    wf1 = f1_score(true_labels, pred_labels, average="weighted", zero_division=0)
    report = classification_report(true_labels, pred_labels, zero_division=0)

    # Confusion summary
    confusion = Counter()
    for t, p in zip(true_labels, pred_labels):
        if t != p:
            confusion[(t, p)] += 1

    legal = sum(1 for p in pred_labels if p != "NA") / len(pred_labels) * 100

    print(f"\n{'='*60}")
    print(f"EXPERIMENT: {name}")
    print(f"  Guidance: {guidance[:80] if guidance else 'None'}...")
    print(f"  Reasoning effort: {reasoning_effort}")
    print(f"  Codebook: {codebook_type}")
    print(f"  Service tier: {service_tier}")
    print(f"  Weighted F1: {wf1:.3f}")
    print(f"  Legal label rate: {legal:.1f}%")
    print(f"\nTop confusion pairs:")
    for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:10]:
        print(f"  {t:45s} -> {p:20s}  {c}")
    print(f"\nClassification Report:\n{report}")
    print(f"{'='*60}\n")

    return {
        "name": name,
        "guidance": guidance,
        "reasoning_effort": reasoning_effort,
        "codebook_type": codebook_type,
        "wf1": wf1,
        "legal_rate": legal,
        "confusion": dict(confusion),
        "true_labels": true_labels,
        "pred_labels": pred_labels,
        "sample_indices": sample_indices,
        "cache_path": str(cache_path),
    }


if __name__ == "__main__":
    import sys

    # Fixed sample for all experiments
    df = load_bfrs_dev()
    rng = random.Random(SAMPLE_SEED)
    valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    sample = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    # Parse CLI: experiment_bfrs.py <experiment_name> [guidance_text] [effort] [codebook_type]
    exp_name = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    guidance = sys.argv[2] if len(sys.argv) > 2 else None
    effort = sys.argv[3] if len(sys.argv) > 3 else "low"
    cb_type = sys.argv[4] if len(sys.argv) > 4 else "structured"

    result = run_experiment(
        name=exp_name,
        guidance=guidance,
        reasoning_effort=effort,
        codebook_type=cb_type,
        sample_indices=sample,
    )

    from sklearn.metrics import cohen_kappa_score
    kappa = cohen_kappa_score(result['true_labels'], result['pred_labels'])
    print(f"\nFinal: wF1={result['wf1']:.3f}, kappa={kappa:.3f}")
