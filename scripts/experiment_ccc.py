#!/usr/bin/env python3
"""
Quick experiment runner: CCC × GPT-5.4-mini flex × prompt tuning.
Runs 100-item samples and reports κ + weighted F1 + confusion.
"""

import os
import json
import time
import random
import hashlib
import re
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import numpy as np
from sklearn.metrics import f1_score, classification_report, cohen_kappa_score
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATAVERSE = Path(__file__).resolve().parents[1] / "external" / "dataverse_files"
CODEBOOK_DIR = DATAVERSE / "data" / "codebooks"
TRAIN_DEV_TEST_DIR = DATAVERSE / "data" / "train_dev_test"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "halterman" / "ccc_experiments"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

MODEL = "gpt-5.4-mini-2026-03-17"
SAMPLE_SIZE = 100
SAMPLE_SEED = 42
MAX_WORKERS = 10

ALLOWED_LABELS = [
    "PROTEST", "RALLY", "DEMONSTRATION", "MARCH",
    "CARAVAN", "BICYCLE_RIDE", "DIRECT_ACTION", "COUNTER_PROTEST",
]


def load_ccc_dev():
    return pd.read_csv(TRAIN_DEV_TEST_DIR / "ccc_dev.csv")


def load_codebook_structured():
    with open(CODEBOOK_DIR / "ccc_codebook_new_format.txt") as f:
        return f.read()


def parse_structured_codebook():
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


def build_messages(doc, codebook_list, instruction_dict, guidance=None):
    category_parts = []
    for section in codebook_list:
        category_parts.append("\n".join(f"{k}: {v}" for k, v in section.items()).strip())
    categories = "\n\n".join(category_parts).strip()

    system_message = (
        f"Instructions: {instruction_dict['Instruction']}\n"
        f"Task Type: {instruction_dict['Task']}"
    )
    if guidance:
        system_message += f"\nAdditional Guidance: {guidance.strip()}"

    user_message = f"Categories:\n{categories}\n\nDocument: {doc}"
    user_message += "\n\n" + instruction_dict["Output Reminder"]

    return system_message, user_message


def parse_answer(raw):
    if not raw:
        return None
    cleaned = re.sub(re.escape(r"\_"), "_", raw).upper()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(ALLOWED_LABELS, key=len, reverse=True))
    match = re.findall(label_regex, cleaned)
    return match[0] if match else None


def call_openai(system_msg, user_msg, reasoning_effort="low", service_tier="flex",
                use_responses_api=False):
    api_key = os.environ.get("OPENAI_API_KEY", "")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    if use_responses_api:
        url = "https://api.openai.com/v1/responses"
        payload = {
            "model": MODEL,
            "input": [
                {"role": "developer", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            "reasoning": {"effort": reasoning_effort},
            "temperature": 1.0,
        }
        if service_tier:
            payload["service_tier"] = service_tier
    else:
        url = "https://api.openai.com/v1/chat/completions"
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
            resp = requests.post(url, json=payload, headers=headers, timeout=300)
            resp.raise_for_status()
            data = resp.json()
            if use_responses_api:
                content = ""
                for item in data.get("output", []):
                    if item.get("type") == "message":
                        for c in item.get("content", []):
                            if c.get("type") == "output_text":
                                content = c.get("text", "")
                return content, ""
            else:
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


def run_experiment(
    name, guidance=None, reasoning_effort="low", service_tier="flex",
    sample_indices=None, use_responses_api=False, run_id=0,
):
    df = load_ccc_dev()
    codebook_list, instruction_dict = parse_structured_codebook()

    if sample_indices is None:
        rng = random.Random(SAMPLE_SEED)
        valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
        sample_indices = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    cache_key = hashlib.md5(
        json.dumps({"name": name, "guidance": guidance, "effort": reasoning_effort,
                     "tier": service_tier, "indices": sample_indices,
                     "api": "resp" if use_responses_api else "chat",
                     "run_id": run_id}, sort_keys=True).encode()
    ).hexdigest()[:12]
    cache_path = RESULTS_DIR / f"cache_{name}_{cache_key}.jsonl"

    cache = {}
    if cache_path.exists():
        with open(cache_path) as f:
            for line in f:
                rec = json.loads(line.strip())
                cache[rec["idx"]] = rec

    to_process = []
    for idx in sample_indices:
        if idx in cache:
            continue
        row = df.iloc[idx]
        sys_msg, usr_msg = build_messages(
            row["text"], codebook_list, instruction_dict, guidance=guidance
        )
        to_process.append((idx, sys_msg, usr_msg))

    print(f"[{name} r{run_id}] {len(sample_indices)} items, {len(cache)} cached, {len(to_process)} to call")

    if to_process:
        def _call(args):
            idx, sys_msg, usr_msg = args
            content, reasoning = call_openai(
                sys_msg, usr_msg, reasoning_effort=reasoning_effort,
                service_tier=service_tier, use_responses_api=use_responses_api
            )
            return idx, content, reasoning

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(_call, item): item for item in to_process}
            done = 0
            for future in as_completed(futures):
                idx, content, reasoning = future.result()
                rec = {"idx": idx, "raw_answer": content}
                if reasoning:
                    rec["reasoning"] = reasoning
                cache[idx] = rec
                with open(cache_path, "a") as f:
                    f.write(json.dumps(rec) + "\n")
                done += 1
                if done % 20 == 0:
                    print(f"  [{done}/{len(to_process)}]")

    true_labels = []
    pred_labels = []
    for idx in sample_indices:
        true_labels.append(df.iloc[idx]["label"])
        raw = cache[idx]["raw_answer"]
        parsed = parse_answer(raw)
        pred_labels.append(parsed if parsed else "NA")

    wf1 = f1_score(true_labels, pred_labels, average="weighted", zero_division=0)
    kappa = cohen_kappa_score(true_labels, pred_labels)
    report = classification_report(true_labels, pred_labels, zero_division=0)
    legal = sum(1 for p in pred_labels if p != "NA") / len(pred_labels) * 100

    confusion = Counter()
    for t, p in zip(true_labels, pred_labels):
        if t != p:
            confusion[(t, p)] += 1

    print(f"\n{'='*60}")
    print(f"EXPERIMENT: {name} (run {run_id})")
    print(f"  Guidance: {(guidance[:80] + '...') if guidance else 'None'}")
    print(f"  Effort: {reasoning_effort}, API: {'Responses' if use_responses_api else 'Chat'}")
    print(f"  κ = {kappa:.3f}, wF1 = {wf1:.3f}, legal = {legal:.0f}%")
    print(f"\nTop confusion pairs:")
    for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:8]:
        print(f"  {t:20s} -> {p:20s}  {c}")
    print(f"\n{report}")
    print(f"{'='*60}\n")

    return {
        "name": name, "run_id": run_id, "guidance": guidance,
        "reasoning_effort": reasoning_effort, "kappa": kappa, "wf1": wf1,
        "legal_rate": legal, "true_labels": true_labels, "pred_labels": pred_labels,
        "sample_indices": sample_indices, "cache_path": str(cache_path),
    }


def run_majority_vote(name, guidance, reasoning_effort="low", service_tier="flex",
                      sample_indices=None, use_responses_api=False, n_runs=3):
    """Run n_runs and take majority vote."""
    all_preds = {idx: [] for idx in sample_indices}
    df = load_ccc_dev()

    for r in range(n_runs):
        result = run_experiment(
            name=name, guidance=guidance, reasoning_effort=reasoning_effort,
            service_tier=service_tier, sample_indices=sample_indices,
            use_responses_api=use_responses_api, run_id=r,
        )
        for idx, pred in zip(result["sample_indices"], result["pred_labels"]):
            all_preds[idx].append(pred)

    true_labels = [df.iloc[idx]["label"] for idx in sample_indices]
    majority_preds = []
    for idx in sample_indices:
        votes = all_preds[idx]
        majority_preds.append(Counter(votes).most_common(1)[0][0])

    wf1 = f1_score(true_labels, majority_preds, average="weighted", zero_division=0)
    kappa = cohen_kappa_score(true_labels, majority_preds)
    print(f"\n*** MAJORITY VOTE ({n_runs} runs): κ = {kappa:.3f}, wF1 = {wf1:.3f} ***\n")
    return {"kappa": kappa, "wf1": wf1, "true_labels": true_labels,
            "pred_labels": majority_preds, "name": name}


if __name__ == "__main__":
    import sys

    df = load_ccc_dev()
    rng = random.Random(SAMPLE_SEED)
    valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    sample = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    exp_name = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    guidance = sys.argv[2] if len(sys.argv) > 2 else None
    effort = sys.argv[3] if len(sys.argv) > 3 else "low"
    if guidance == "":
        guidance = None

    result = run_experiment(
        name=exp_name, guidance=guidance, reasoning_effort=effort,
        sample_indices=sample,
    )
    print(f"Final: κ = {result['kappa']:.3f}, wF1 = {result['wf1']:.3f}")
