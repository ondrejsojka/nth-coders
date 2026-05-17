#!/usr/bin/env python3
"""
CAP NYT Front Page × Trinity Large Preview via OpenRouter.
Runs 100-item samples and reports weighted F1 + Cohen's kappa.

Concurrency: 1 request at a time (as specified).
"""

import os
import json
import time
import random
import hashlib
import re
import sys
from pathlib import Path
from collections import Counter

import pandas as pd
import numpy as np
from sklearn.metrics import f1_score, classification_report, cohen_kappa_score, confusion_matrix
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

DATA_DIR = Path(__file__).resolve().parents[1] / "external" / "cap_data"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "cap"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Config ──────────────────────────────────────────────────────────────────
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_PAID = "nvidia/nemotron-3-super-120b-a12b"
MODEL_FREE = "nvidia/nemotron-3-super-120b-a12b:free"
MODEL = MODEL_PAID  # default; override via --free flag
SAMPLE_SIZE = 100
SAMPLE_SEED = 42

# ── CAP Major Topic Codes ──────────────────────────────────────────────────

CAP_TOPICS = {
    1: "Macroeconomics",
    2: "Civil Rights, Minority Issues, and Civil Liberties",
    3: "Health",
    4: "Agriculture",
    5: "Labor and Employment",
    6: "Education",
    7: "Environment",
    8: "Energy",
    9: "Immigration",
    10: "Transportation",
    12: "Law, Crime, and Family Issues",
    13: "Social Welfare",
    14: "Community Development and Housing Issues",
    15: "Banking, Finance, and Domestic Commerce",
    16: "Defense",
    17: "Space, Science, Technology and Communications",
    18: "Foreign Trade",
    19: "International Affairs and Foreign Aid",
    20: "Government Operations",
    21: "Public Lands and Water Management",
    23: "Arts and Entertainment",
    24: "State and Local Government Administration",
    26: "Weather and Natural Disasters",
    27: "Fires",
    29: "Sports and Recreation",
    30: "Death Notices",
    31: "Churches and Religion",
    99: "Other, Miscellaneous, and Human Interest",
}

# Reverse map: name -> code (for flexible parsing)
CAP_NAME_TO_CODE = {}
for code, name in CAP_TOPICS.items():
    CAP_NAME_TO_CODE[name.upper()] = code
    # Also add short forms
    CAP_NAME_TO_CODE[str(code)] = code

# Additional aliases for flexible parsing
CAP_ALIASES = {
    "MACROECONOMICS": 1,
    "CIVIL RIGHTS": 2,
    "HEALTH": 3,
    "AGRICULTURE": 4,
    "LABOR": 5,
    "LABOUR": 5,
    "LABOR AND EMPLOYMENT": 5,
    "EDUCATION": 6,
    "ENVIRONMENT": 7,
    "ENERGY": 8,
    "IMMIGRATION": 9,
    "TRANSPORTATION": 10,
    "LAW AND CRIME": 12,
    "LAW, CRIME": 12,
    "LAW, CRIME, AND FAMILY ISSUES": 12,
    "LAW, CRIME, AND FAMILY": 12,
    "CRIME": 12,
    "SOCIAL WELFARE": 13,
    "WELFARE": 13,
    "COMMUNITY DEVELOPMENT": 14,
    "HOUSING": 14,
    "COMMUNITY DEVELOPMENT AND HOUSING": 14,
    "COMMUNITY DEVELOPMENT AND HOUSING ISSUES": 14,
    "BANKING": 15,
    "FINANCE": 15,
    "BANKING, FINANCE": 15,
    "BANKING, FINANCE, AND DOMESTIC COMMERCE": 15,
    "DOMESTIC COMMERCE": 15,
    "DEFENSE": 16,
    "DEFENCE": 16,
    "MILITARY": 16,
    "SPACE": 17,
    "SCIENCE": 17,
    "TECHNOLOGY": 17,
    "SCIENCE AND TECHNOLOGY": 17,
    "SPACE, SCIENCE, TECHNOLOGY AND COMMUNICATIONS": 17,
    "SPACE, SCIENCE, TECHNOLOGY, AND COMMUNICATIONS": 17,
    "COMMUNICATIONS": 17,
    "FOREIGN TRADE": 18,
    "TRADE": 18,
    "INTERNATIONAL AFFAIRS": 19,
    "INTERNATIONAL AFFAIRS AND FOREIGN AID": 19,
    "FOREIGN AID": 19,
    "FOREIGN AFFAIRS": 19,
    "GOVERNMENT OPERATIONS": 20,
    "GOVERNMENT": 20,
    "PUBLIC LANDS": 21,
    "PUBLIC LANDS AND WATER MANAGEMENT": 21,
    "WATER MANAGEMENT": 21,
    "ARTS AND ENTERTAINMENT": 23,
    "ARTS": 23,
    "ENTERTAINMENT": 23,
    "STATE AND LOCAL GOVERNMENT": 24,
    "STATE AND LOCAL GOVERNMENT ADMINISTRATION": 24,
    "LOCAL GOVERNMENT": 24,
    "WEATHER": 26,
    "NATURAL DISASTERS": 26,
    "WEATHER AND NATURAL DISASTERS": 26,
    "FIRES": 27,
    "FIRE": 27,
    "SPORTS": 29,
    "SPORTS AND RECREATION": 29,
    "RECREATION": 29,
    "DEATH NOTICES": 30,
    "DEATH": 30,
    "OBITUARIES": 30,
    "CHURCHES AND RELIGION": 31,
    "RELIGION": 31,
    "CHURCHES": 31,
    "OTHER": 99,
    "MISCELLANEOUS": 99,
    "HUMAN INTEREST": 99,
    "OTHER, MISCELLANEOUS, AND HUMAN INTEREST": 99,
}


# ── Load data ──────────────────────────────────────────────────────────────

def load_nyt():
    df = pd.read_csv(DATA_DIR / "US-Media-NYTimes_front_page_19.3.csv")
    return df


def build_codebook_text(brief=False):
    """Build the codebook section listing all categories."""
    parts = []
    for code, name in sorted(CAP_TOPICS.items()):
        parts.append(f"{code}. {name}")
    return "\n".join(parts)


def build_system_message(guidance=None):
    """Build the system prompt with codebook and optional guidance prefix."""
    codebook = build_codebook_text()

    system = (
        "You are a trained content analyst. Your task: read a news story (title + summary) "
        "and assign it to exactly ONE major topic code from the Comparative Agendas Project (CAP) codebook.\n\n"
        "TOPIC CODES:\n"
        f"{codebook}\n\n"
        "CODING RULES:\n"
        "- Classify by the single predominant SUBSTANTIVE policy area, not the actors or institutions mentioned\n"
        "- If a story spans multiple topics, pick the one receiving the most emphasis\n"
        "- Stories about terrorism, war, and military operations abroad use code 16 (Defense)\n"
        "- Stories about diplomacy, foreign relations, treaties, and international organizations use code 19\n"
        "- Stories about government scandals, elections, appointments, and bureaucratic operations use code 20\n"
        "- Stories about state/local elections, campaigns, and local government issues use code 24\n"
    )

    if guidance:
        system += "\n" + guidance.strip() + "\n"

    system += (
        "\nOUTPUT FORMAT: Respond with ONLY the numeric topic code. "
        "Do not repeat the title, do not explain, do not add any text. Just the number."
    )

    return system


def build_user_message(title, summary):
    """Build the user message with the article to classify."""
    parts = []
    if pd.notna(title) and title:
        parts.append(f"Title: {title}")
    if pd.notna(summary) and summary:
        parts.append(f"Summary: {summary}")
    text = "\n".join(parts)
    return f"{text}\n\nRespond with the single numeric topic code:"


# ── Label parsing ──────────────────────────────────────────────────────────

def parse_answer(raw):
    """Parse the model's response into a CAP major topic code.

    Robust against:
    - Model echoing the article text
    - Numbers from article content (e.g., "392 PLANTS")
    - Verbose explanations around the code
    - Think tags
    """
    if not raw:
        return None

    cleaned = raw.strip()

    # Remove thinking tags if present
    cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL).strip()

    # If the response is very short (1-3 chars), try direct parse
    stripped = cleaned.strip().strip('.')
    if len(stripped) <= 3:
        try:
            code = int(stripped)
            if code in CAP_TOPICS:
                return code
        except ValueError:
            pass

    # Look for patterns like "Topic code: 19" or "Code: 19" or "Answer: 19"
    code_match = re.search(r'(?:topic\s*(?:code)?|code|answer|category)\s*[:=]\s*(\d{1,2})\b', cleaned, re.IGNORECASE)
    if code_match:
        code = int(code_match.group(1))
        if code in CAP_TOPICS:
            return code

    # Look for a standalone number on its own line
    for line in cleaned.split('\n'):
        line = line.strip()
        if re.match(r'^\d{1,2}$', line):
            code = int(line)
            if code in CAP_TOPICS:
                return code

    # Look for a valid CAP code that appears as a standalone number (word boundary)
    valid_codes = set(str(c) for c in CAP_TOPICS.keys())
    for m in re.finditer(r'\b(\d{1,2})\b', cleaned):
        if m.group(1) in valid_codes:
            return int(m.group(1))

    # Try matching topic name keywords
    cleaned_upper = cleaned.upper()
    for alias, code in sorted(CAP_ALIASES.items(), key=lambda x: -len(x[0])):
        if alias in cleaned_upper:
            return code

    return None


# ── API calls ──────────────────────────────────────────────────────────────

MODELS_FALLBACK = [
    MODEL_PAID,   # Nebius-hosted, faster
    MODEL_FREE,   # Nvidia-hosted, more reliable fallback
]

def _call_single(system_msg, user_msg, model_id):
    """Make a single API call to OpenRouter with the given model."""
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/codebooks",
        "X-Title": "CAP NYT Experiment",
    }
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.6,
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
            if status == 429:
                time.sleep(30 * (attempt + 1))
            elif attempt < 2:
                time.sleep(5 * (attempt + 1))
            else:
                return "", ""
        except Exception as e:
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
            else:
                return "", ""


def call_openrouter(system_msg, user_msg, with_fallback=False):
    """Call OpenRouter. If with_fallback, try multiple model endpoints and retry empty responses."""
    if not with_fallback:
        # Simple mode: just use MODEL
        return _call_single(system_msg, user_msg, MODEL)

    # Fallback mode: try each endpoint, retry empty responses
    for model_id in MODELS_FALLBACK:
        content, reasoning = _call_single(system_msg, user_msg, model_id)
        if content.strip():
            return content, reasoning
        # Empty response, try next endpoint
    return "", ""


# ── Experiment runner ──────────────────────────────────────────────────────

def run_experiment(
    name: str,
    guidance: str = None,
    sample_indices: list = None,
    full: bool = False,
    with_fallback: bool = False,
):
    """Run a single experiment variant and return results."""
    df = load_nyt()

    if sample_indices is None:
        rng = random.Random(SAMPLE_SEED)
        valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["majortopic"])]
        if full:
            sample_indices = valid_indices
        else:
            sample_indices = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    # Build cache path
    cache_tag = "full" if full else "sample"
    cache_path = RESULTS_DIR / f"cache_{name}_{cache_tag}.jsonl"

    # Load existing cache (skip empty responses)
    cache = {}
    if cache_path.exists():
        with open(cache_path) as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line.strip())
                    if rec.get("raw_answer", "").strip():
                        cache[rec["idx"]] = rec

    system_msg = build_system_message(guidance=guidance)

    # Build items to process
    to_process = []
    for idx in sample_indices:
        if idx in cache:
            continue
        row = df.iloc[idx]
        user_msg = build_user_message(row.get("title"), row.get("summary"))
        to_process.append((idx, user_msg))

    print(f"[{name}] {len(sample_indices)} items, {len(cache)} cached, {len(to_process)} to call")

    if to_process:
        for i, (idx, user_msg) in enumerate(to_process):
            t0 = time.time()
            content, reasoning = call_openrouter(system_msg, user_msg, with_fallback=with_fallback)
            elapsed = time.time() - t0

            # Don't cache empty responses (API failures)
            if not content.strip():
                print(f"  [EMPTY response for idx={idx}, skipping cache]")
                continue

            rec = {"idx": idx, "raw_answer": content}
            if reasoning:
                rec["reasoning"] = reasoning
            cache[idx] = rec
            with open(cache_path, "a") as f:
                f.write(json.dumps(rec) + "\n")

            step = 100 if len(to_process) > 1000 else 10
            if (i + 1) % step == 0:
                print(f"  [{i+1}/{len(to_process)}] last: {elapsed:.1f}s")

    # Evaluate (skip items with no cached response)
    true_labels = []
    pred_labels = []
    raw_preds = []
    eval_indices = []
    for idx in sample_indices:
        if idx not in cache:
            continue
        eval_indices.append(idx)
        true_labels.append(int(df.iloc[idx]["majortopic"]))
        raw = cache[idx]["raw_answer"]
        raw_preds.append(raw)
        parsed = parse_answer(raw)
        pred_labels.append(parsed if parsed is not None else -1)

    if len(eval_indices) < len(sample_indices):
        print(f"  [WARNING: {len(sample_indices) - len(eval_indices)} items had no valid response]")

    # Convert to strings for sklearn
    true_str = [str(t) for t in true_labels]
    pred_str = [str(p) for p in pred_labels]

    wf1 = f1_score(true_str, pred_str, average="weighted", zero_division=0)
    kappa = cohen_kappa_score(true_str, pred_str)
    accuracy = sum(1 for t, p in zip(true_labels, pred_labels) if t == p) / len(true_labels)
    legal = sum(1 for p in pred_labels if p != -1) / len(pred_labels) * 100

    # Confusion summary
    confusion = Counter()
    for t, p in zip(true_labels, pred_labels):
        if t != p:
            confusion[(CAP_TOPICS.get(t, str(t)), CAP_TOPICS.get(p, str(p)))] += 1

    # Per-category stats
    cat_stats = {}
    for code in sorted(CAP_TOPICS.keys()):
        true_count = sum(1 for t in true_labels if t == code)
        pred_count = sum(1 for p in pred_labels if p == code)
        correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == code and p == code)
        if true_count > 0:
            recall = correct / true_count
            cat_stats[code] = {"true": true_count, "pred": pred_count, "correct": correct, "recall": recall}

    print(f"\n{'='*70}")
    print(f"EXPERIMENT: {name}")
    print(f"  Guidance: {(guidance[:100] + '...') if guidance else 'None'}")
    print(f"  Weighted F1: {wf1:.3f}")
    print(f"  Cohen's kappa: {kappa:.3f}")
    print(f"  Accuracy: {accuracy:.3f}")
    print(f"  Legal label rate: {legal:.1f}%")
    print(f"\nPer-category performance:")
    for code in sorted(cat_stats.keys()):
        s = cat_stats[code]
        name_str = CAP_TOPICS[code][:40]
        print(f"  {code:2d} {name_str:42s} true={s['true']:3d} pred={s['pred']:3d} correct={s['correct']:3d} recall={s['recall']:.2f}")
    print(f"\nTop confusion pairs:")
    for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:15]:
        print(f"  {t:45s} -> {p:45s}  {c}")
    print(f"{'='*70}\n")

    return {
        "name": name,
        "guidance": guidance,
        "wf1": wf1,
        "kappa": kappa,
        "accuracy": accuracy,
        "legal_rate": legal,
        "confusion": {f"{t}->{p}": c for (t, p), c in confusion.items()},
        "cat_stats": cat_stats,
        "true_labels": true_labels,
        "pred_labels": pred_labels,
        "sample_indices": sample_indices,
        "cache_path": str(cache_path),
    }


if __name__ == "__main__":
    df = load_nyt()

    # Fixed sample for all experiments
    rng = random.Random(SAMPLE_SEED)
    valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["majortopic"])]
    sample = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    exp_name = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    guidance_file = sys.argv[2] if len(sys.argv) > 2 else None
    full_run = "--full" in sys.argv
    use_free = "--free" in sys.argv
    use_fallback = "--fallback" in sys.argv

    if use_free:
        MODEL = MODEL_FREE
        print(f"[Using free endpoint: {MODEL}]")

    guidance = None
    if guidance_file and os.path.isfile(guidance_file):
        with open(guidance_file) as f:
            guidance = f.read().strip()
    elif guidance_file and guidance_file not in ("--full", "--free"):
        guidance = guidance_file

    indices = valid_indices if full_run else sample

    result = run_experiment(
        name=exp_name,
        guidance=guidance,
        sample_indices=indices,
        full=full_run,
        with_fallback=use_fallback,
    )

    print(f"\nFinal: wF1={result['wf1']:.3f}, kappa={result['kappa']:.3f}, accuracy={result['accuracy']:.3f}")
