#!/usr/bin/env python3
"""
Manifestos × OLMo 3.1 32B (Think/Instruct) via OpenRouter.
Runs 100-item samples and reports weighted F1 + Cohen's κ.

Adapted from experiment_manifestos.py for the GPT-5.4-mini experiments.
Uses gold-only codebook (biggest lever from prior tuning).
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
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "halterman" / "olmo_manifestos"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Config ──────────────────────────────────────────────────────────────────
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
SAMPLE_SIZE = 100
SAMPLE_SEED = 42
MAX_WORKERS = 5  # conservative for OpenRouter rate limits

# OLMo recommended settings
OLMO_TEMPERATURE = 0.6
OLMO_TOP_P = 0.95
OLMO_MAX_TOKENS = 32768

# ── Sub-label → parent-label remapping (from experiment_manifestos.py) ────
SUBLABEL_TO_PARENT = {
    "AGRICULTURE_AND_FARMERS_POSITIVE": "AGRICULTURE_POSITIVE",
    "AGRICULTURE_AND_FARMERS_NEGATIVE": "AGRICULTURE_POSITIVE",
    "CIVIC_MINDEDNESS:_GENERAL_POSITIVE": "CIVIC_MINDEDNESS_POSITIVE",
    "DEMOCRACY:_GENERAL_POSITIVE": "DEMOCRACY",
    "DEMOCRACY:_GENERAL_NEGATIVE": "DEMOCRACY",
    "FREEDOM": "FREEDOM_AND_HUMAN_RIGHTS",
    "HUMAN_RIGHTS": "FREEDOM_AND_HUMAN_RIGHTS",
    "MULTICULTURALISM:_GENERAL_POSITIVE": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM:_GENERAL_NEGATIVE": "MULTICULTURALISM_NEGATIVE",
    "MULTICULTURALISM:_IMMIGRANTS_ASSIMILATION": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM:_IMMIGRANTS_DIVERSITY": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM:_INDIGENOUS_RIGHTS_POSITIVE": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM:_INDIGENOUS_RIGHTS_NEGATIVE": "MULTICULTURALISM_NEGATIVE",
    "MULTICULTURALISM_ROMA_POSITIVE": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM_ROMA_NEGATIVE": "MULTICULTURALISM_NEGATIVE",
    "NATIONAL_WAY_OF_LIFE:_GENERAL_POSITIVE": "NATIONAL_WAY_OF_LIFE_POSITIVE",
    "NATIONAL_WAY_OF_LIFE:_GENERAL_NEGATIVE": "NATIONAL_WAY_OF_LIFE_NEGATIVE",
    "NATIONAL_WAY_OF_LIFE:_IMMIGRATION_POSITIVE": "NATIONAL_WAY_OF_LIFE_POSITIVE",
    "NATIONAL_WAY_OF_LIFE:_IMMIGRATION_NEGATIVE": "NATIONAL_WAY_OF_LIFE_NEGATIVE",
    "POLITICAL_AUTHORITY_PARTY_COMPETENCE": "POLITICAL_AUTHORITY",
    "POLITICAL_AUTHORITY_PERSONAL_COMPETENCE": "POLITICAL_AUTHORITY",
    "POLITICAL_AUTHORITY_STRONG_GOVERNMENT": "POLITICAL_AUTHORITY",
    "FOREIGN_SPECIAL_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "RUSSIA_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "RUSSIA_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "WESTERN_STATES_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "WESTERN_STATES_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "EASTERN_EUROPE_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "EASTERN_EUROPE_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "BALTIC_STATES_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "BALTIC_STATES_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "NORDIC_COUNCIL_POSITIVE": "INTERNATIONALISM_POSITIVE",
    "NORDIC_COUNCIL_NEGATIVE": "INTERNATIONALISM_NEGATIVE",
    "YUGOSLAVIA_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "YUGOSLAVIA_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",
    "RUSSIAN_ARMY_NEGATIVE": "MILITARY_NEGATIVE",
    "REBUILDING_USSR_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "CYPRUS_ISSUE": "FOREIGN_SPECIAL_POSITIVE",
    "KARABAKH_ISSUE_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "STATE_CENTERED_ANTI-IMPERIALISM": "ANTI-IMPERALISM",
    "FOREIGN_FINANCIAL_INFLUENCE_NEGATIVE": "ANTI-IMPERALISM",
    "INDEPENDENCE_POSITIVE": "ANTI-IMPERALISM",
    "RIGHTS_OF_NATIONS_POSITIVE": "ANTI-IMPERALISM",
    "DIRECT_DEMOCRACY_POSITIVE": "DEMOCRACY",
    "REPRESENTATIVE_DEMOCRACY_POSITIVE": "DEMOCRACY",
    "TRANSITION_TO_DEMOCRACY": "DEMOCRACY",
    "BOTTOM-UP_ACTIVISM": "DEMOCRACY",
    "CHECKS_AND_BALANCES_POSITIVE": "DEMOCRACY",
    "CENTRALISATION": "DECENTRALISATION",
    "PRESIDENTIAL_REGIME_POSITIVE": "POLITICAL_AUTHORITY",
    "REPUBLIC_POSITIVE": "DEMOCRACY",
    "MONARCHY_POSITIVE": "POLITICAL_AUTHORITY",
    "REPUBLICAN_POWERS_POSITIVE": "POLITICAL_AUTHORITY",
    "PUBLIC_SITUATION_NEGATIVE": "POLITICAL_CORRUPTION",
    "GENERAL_CRISIS": "POLITICAL_CORRUPTION",
    "COMMUNIST_POSITIVE": "POLITICAL_AUTHORITY",
    "COMMUNIST_NEGATIVE": "POLITICAL_AUTHORITY",
    "COALITIONS_POSITIVE": "POLITICAL_AUTHORITY",
    "REHABILITATION_POSITIVE": "FREEDOM_AND_HUMAN_RIGHTS",
    "TRANSITION:_PRE-DEMOCRATIC_ELITES_POSITIVE": "POLITICAL_AUTHORITY",
    "TRANSITION:_PRE-DEMOCRATIC_ELITES_NEGATIVE": "POLITICAL_CORRUPTION",
    "TRANSITION:_REHABILITATION_AND_COMPENSATION": "FREEDOM_AND_HUMAN_RIGHTS",
    "RESTRICT_CITIZENSHIP_POSITIVE": "NATIONAL_WAY_OF_LIFE_POSITIVE",
    "LAX_CITIZENSHIP_POSITIVE": "MULTICULTURALISM_POSITIVE",
    "KEYNESIAN_DEMAND_MANAGEMENT": "ECONOMIC_PLANNING",
    "MARXIST_ANALYSIS_POSITIVE": "CONTROLLED_ECONOMY",
    "PRIVATIZATION_POSITIVE": "FREE_MARKET_ECONOMY",
    "PRIVATIZATION_NEGATIVE": "NATIONALISATION",
    "CONTROL_ECONOMY_NEGATIVE": "FREE_MARKET_ECONOMY",
    "RESTITUTION_POSITIVE": "FREE_MARKET_ECONOMY",
    "PRIVATE_VOUCHERS_POSITIVE": "FREE_MARKET_ECONOMY",
    "SOCIAL_OWNERSHIP_POSITIVE": "NATIONALISATION",
    "MIXED_ECONOMY_POSITIVE": "CORPORATISM/MIXED_ECONOMY",
    "PUBLICLY_OWNED_INDUSTRY_POSITIVE": "NATIONALISATION",
    "SOCIALIST_PROPERTY_POSITIVE": "NATIONALISATION",
    "PROPERTY_RESTITUTION_NEGATIVE": "NATIONALISATION",
    "PRIV-PUB_MIX_CULTURE_POSITIVE": "CULTURE_POSITIVE",
    "PRIV-PUB_MIX_SOCIAL_JUSTICE_POSITIVE": "EQUALITY_POSITIVE",
    "PRIV-PUB_MIX_WELFARE_POSITIVE": "WELFARE_POSITIVE",
    "PRIV-PUB_MIX_EDUCATION_POSITIVE": "EDUCATION_POSITIVE",
    "SUSTAINABILITY_POSITIVE": "ENVIRONMENTALISM_POSITIVE",
    "CULTURAL_AUTONOMY_POSITIVE": "CULTURE_POSITIVE",
    "NATIONAL_SECURITY_POSITIVE": "LAW_AND_ORDER_POSITIVE",
    "LAW_AND_ORDER_NEGATIVE": "LAW_AND_ORDER_POSITIVE",
    "LABOUR_GROUPS_NEGATIVE": "LABOUR_GROUPS_POSITIVE",
    "MINORITIES_ABROAD_NEGATIVE": "MINORITY_GROUPS",
    "MINORITIES_INLAND_POSITIVE": "MINORITY_GROUPS",
    "REFUGEES_POSITIVE": "MINORITY_GROUPS",
    "WAR_PARTICIPANTS_POSITIVE": "WELFARE_POSITIVE",
}


# ── Load data and codebook ──────────────────────────────────────────────────

def load_dev():
    return pd.read_csv(TRAIN_DEV_TEST_DIR / "manifestos_dev.csv")


def parse_structured_codebook():
    with open(CODEBOOK_DIR / "manifesto_codebook_new_hand.txt") as f:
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


def get_gold_labels():
    df = load_dev()
    return sorted(df["label"].dropna().unique())


def get_all_codebook_labels():
    codebook_list, _ = parse_structured_codebook()
    return [s["Label"] for s in codebook_list]


def build_messages(doc, meta, context, codebook_list, instruction_dict, guidance=None, gold_only=False):
    gold_labels = set(get_gold_labels()) if gold_only else None
    category_parts = []
    for section in codebook_list:
        if gold_only and section.get("Label") not in gold_labels:
            continue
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


# ── Label parsing with parent remapping ──────────────────────────────────

def parse_answer(raw, remap=True):
    """Parse answer, optionally remapping sub-labels to parent gold labels.

    More flexible parsing for OLMo which may produce verbose output.
    """
    if not raw:
        return None

    all_labels = get_all_codebook_labels()
    gold_labels = get_gold_labels()
    all_known = set(all_labels) | set(gold_labels)

    # Strip thinking tags if present (for think model)
    cleaned = raw
    # Remove <think>...</think> blocks
    cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL)
    cleaned = cleaned.strip()

    # Try to find "Label: X" pattern first
    label_match = re.search(r'Label\s*:\s*([A-Z][A-Z0-9_/:+\-\s]+)', cleaned)
    if label_match:
        candidate = label_match.group(1).strip().rstrip('.')
        # Normalize
        candidate = re.sub(r'\s+', '_', candidate)
        candidate = candidate.upper()
        if candidate in all_known:
            if remap and candidate in SUBLABEL_TO_PARENT:
                return SUBLABEL_TO_PARENT[candidate]
            return candidate

    # Fallback: scan for any known label
    cleaned_upper = re.sub(re.escape(r"\_"), "_", cleaned).upper()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(all_known, key=len, reverse=True))
    match = re.findall(label_regex, cleaned_upper)
    if match:
        label = match[0]
        if remap and label in SUBLABEL_TO_PARENT:
            label = SUBLABEL_TO_PARENT[label]
        return label

    return None


# ── API calls ───────────────────────────────────────────────────────────────

def call_openrouter(system_msg, user_msg, model="allenai/olmo-3.1-32b-instruct"):
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/codebooks",
        "X-Title": "Codebooks Manifestos Experiment",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        "temperature": OLMO_TEMPERATURE,
        "top_p": OLMO_TOP_P,
        "max_tokens": OLMO_MAX_TOKENS,
    }

    for attempt in range(5):
        try:
            resp = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=300)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            # Think model may have reasoning in a separate field
            reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "") or ""
            return content, reasoning
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = ""
            try:
                body = e.response.text[:300]
            except Exception:
                pass
            print(f"  [HTTP {status} attempt {attempt+1}/5: {body}]")
            if status == 429:
                time.sleep(15 * (attempt + 1))
            elif attempt < 4:
                time.sleep(3 ** attempt)
            else:
                return "", ""
        except Exception as e:
            print(f"  [error attempt {attempt+1}/5: {e}]")
            if attempt < 4:
                time.sleep(3 ** attempt)
            else:
                return "", ""


# ── Experiment runner ───────────────────────────────────────────────────────

def run_experiment(
    name: str,
    model: str = "allenai/olmo-3.1-32b-instruct",
    guidance: str = None,
    sample_indices: list = None,
    remap: bool = True,
    gold_only: bool = True,  # default to gold-only (biggest lever from GPT tuning)
):
    """Run a single experiment variant and return results."""
    df = load_dev()
    codebook_list, instruction_dict = parse_structured_codebook()
    gold_labels = get_gold_labels()

    if sample_indices is None:
        rng = random.Random(SAMPLE_SEED)
        valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
        sample_indices = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    # Build cache key
    cache_key = hashlib.md5(
        json.dumps({"name": name, "model": model, "guidance": guidance,
                     "gold_only": gold_only,
                     "indices": sample_indices}, sort_keys=True).encode()
    ).hexdigest()[:12]
    cache_path = RESULTS_DIR / f"cache_{name}_{cache_key}.jsonl"

    # Load existing cache
    cache = {}
    if cache_path.exists():
        with open(cache_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    rec = json.loads(line)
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
        sys_msg, usr_msg = build_messages(doc, meta, ctx, codebook_list, instruction_dict, guidance=guidance, gold_only=gold_only)
        to_process.append((idx, sys_msg, usr_msg))

    print(f"[{name}] model={model}, {len(sample_indices)} items, {len(cache)} cached, {len(to_process)} to call")

    if to_process:
        def _call(args):
            idx, sys_msg, usr_msg = args
            t0 = time.time()
            content, reasoning = call_openrouter(sys_msg, usr_msg, model=model)
            return idx, content, reasoning, time.time() - t0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(_call, item): item for item in to_process}
            done = 0
            for future in as_completed(futures):
                idx, content, reasoning, elapsed = future.result()
                rec = {"idx": idx, "raw_answer": content, "elapsed": round(elapsed, 2)}
                if reasoning:
                    rec["reasoning"] = reasoning
                cache[idx] = rec
                with open(cache_path, "a") as f:
                    f.write(json.dumps(rec) + "\n")
                done += 1
                if done % 10 == 0:
                    print(f"  [{done}/{len(to_process)}] last={elapsed:.1f}s")

    # Evaluate
    true_labels = []
    pred_labels = []
    pred_labels_no_remap = []
    raw_preds = []
    for idx in sample_indices:
        true_labels.append(df.iloc[idx]["label"])
        raw = cache[idx]["raw_answer"]
        raw_preds.append(raw)
        parsed_remapped = parse_answer(raw, remap=remap)
        parsed_no_remap = parse_answer(raw, remap=False)
        pred_labels.append(parsed_remapped if parsed_remapped and parsed_remapped in gold_labels else "NA")
        pred_labels_no_remap.append(parsed_no_remap if parsed_no_remap and parsed_no_remap in gold_labels else "NA")

    wf1 = f1_score(true_labels, pred_labels, average="weighted", zero_division=0)
    kappa = cohen_kappa_score(true_labels, pred_labels)
    wf1_no_remap = f1_score(true_labels, pred_labels_no_remap, average="weighted", zero_division=0)
    kappa_no_remap = cohen_kappa_score(true_labels, pred_labels_no_remap)

    # Confusion summary
    confusion = Counter()
    for t, p in zip(true_labels, pred_labels):
        if t != p:
            confusion[(t, p)] += 1

    legal = sum(1 for p in pred_labels if p != "NA") / len(pred_labels) * 100
    legal_no_remap = sum(1 for p in pred_labels_no_remap if p != "NA") / len(pred_labels_no_remap) * 100
    remap_count = sum(1 for r, nr in zip(pred_labels, pred_labels_no_remap) if r != nr)

    report = classification_report(true_labels, pred_labels, zero_division=0)

    print(f"\n{'='*70}")
    print(f"EXPERIMENT: {name}")
    print(f"  Model: {model}")
    print(f"  Guidance: {(guidance[:80] + '...') if guidance else 'None'}")
    print(f"  Gold-only codebook: {gold_only}")
    print(f"  ─── With remap ───")
    print(f"  Weighted F1: {wf1:.3f}")
    print(f"  Cohen's κ:   {kappa:.3f}")
    print(f"  Legal rate:  {legal:.1f}%")
    print(f"  Remapped:    {remap_count}")
    print(f"  ─── Without remap ───")
    print(f"  Weighted F1: {wf1_no_remap:.3f}")
    print(f"  Cohen's κ:   {kappa_no_remap:.3f}")
    print(f"  Legal rate:  {legal_no_remap:.1f}%")
    print(f"\nTop confusion pairs (with remap):")
    for (t, p), c in sorted(confusion.items(), key=lambda x: -x[1])[:15]:
        print(f"  {t:45s} -> {p:30s}  {c}")
    print(f"\nClassification Report (with remap):\n{report}")
    print(f"{'='*70}\n")

    return {
        "name": name,
        "model": model,
        "guidance": guidance,
        "gold_only": gold_only,
        "remap": remap,
        "wf1": wf1,
        "kappa": kappa,
        "wf1_no_remap": wf1_no_remap,
        "kappa_no_remap": kappa_no_remap,
        "legal_rate": legal,
        "legal_rate_no_remap": legal_no_remap,
        "remap_count": remap_count,
        "confusion": {f"{t}->{p}": c for (t, p), c in confusion.items()},
        "true_labels": true_labels,
        "pred_labels": pred_labels,
        "pred_labels_no_remap": pred_labels_no_remap,
        "raw_preds": raw_preds,
        "sample_indices": sample_indices,
        "cache_path": str(cache_path),
    }


def print_comparison(results_list):
    """Print a comparison table of multiple experiments."""
    print(f"\n{'='*90}")
    print(f"{'Experiment':<30s} {'Model':<15s} {'κ':>6s} {'wF1':>6s} {'Legal%':>7s} {'Remap#':>7s}")
    print(f"{'-'*30} {'-'*15} {'-'*6} {'-'*6} {'-'*7} {'-'*7}")
    for r in results_list:
        model_short = "think" if "think" in r["model"] else "instruct"
        print(f"{r['name']:<30s} {model_short:<15s} {r['kappa']:>6.3f} {r['wf1']:>6.3f} {r['legal_rate']:>6.1f}% {r['remap_count']:>6d}")
    print(f"{'='*90}\n")


def diagnose_errors(result, df=None):
    """Print detailed error analysis."""
    if df is None:
        df = load_dev()

    print(f"\n--- Error diagnosis for {result['name']} ---")
    na_count = sum(1 for p in result["pred_labels"] if p == "NA")
    print(f"NA predictions: {na_count}/{len(result['pred_labels'])}")

    # Show some NA predictions
    if na_count > 0:
        print(f"\nSample NA raw predictions:")
        shown = 0
        for i, (idx, pred, raw) in enumerate(zip(result["sample_indices"], result["pred_labels"], result["raw_preds"])):
            if pred == "NA" and shown < 5:
                true = result["true_labels"][i]
                print(f"  [{idx}] true={true}")
                print(f"    raw: {raw[:200]}")
                shown += 1

    # Show biggest confusion categories
    print(f"\nPer-category errors (categories with ≥2 errors):")
    errors_by_true = Counter()
    for t, p in zip(result["true_labels"], result["pred_labels"]):
        if t != p:
            errors_by_true[t] += 1
    for cat, count in sorted(errors_by_true.items(), key=lambda x: -x[1]):
        if count >= 2:
            total = sum(1 for t in result["true_labels"] if t == cat)
            correct = total - count
            print(f"  {cat}: {correct}/{total} correct ({correct/total*100:.0f}%)")


if __name__ == "__main__":
    import sys

    # Fixed sample for all experiments
    df = load_dev()
    rng = random.Random(SAMPLE_SEED)
    valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    sample = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    print(f"Sample size: {len(sample)}, seed: {SAMPLE_SEED}")
    print(f"Label distribution in sample:")
    label_counts = Counter(df.iloc[i]["label"] for i in sample)
    for label, count in sorted(label_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"  {label}: {count}")
    print()

    all_results = []

    # ── Cycle 1: Baseline — instruct, gold-only, no guidance ──────────────
    print("\n" + "="*70)
    print("CYCLE 1: Baseline — instruct, gold-only, no guidance")
    print("="*70)
    r1 = run_experiment(
        name="c1_instruct_goldonly_baseline",
        model="allenai/olmo-3.1-32b-instruct",
        guidance=None,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r1)
    diagnose_errors(r1, df)
    print_comparison(all_results)

    # ── Cycle 2: Think model baseline ─────────────────────────────────────
    print("\n" + "="*70)
    print("CYCLE 2: Think model baseline — gold-only, no guidance")
    print("="*70)
    r2 = run_experiment(
        name="c2_think_goldonly_baseline",
        model="allenai/olmo-3.1-32b-think",
        guidance=None,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r2)
    diagnose_errors(r2, df)
    print_comparison(all_results)

    # Choose the better model for subsequent experiments
    best_model = r2["model"] if r2["kappa"] > r1["kappa"] else r1["model"]
    best_kappa = max(r1["kappa"], r2["kappa"])
    print(f"\n>>> Best baseline model: {best_model} (κ={best_kappa:.3f})")

    # ── Cycle 3: v9 guidance (proven with GPT-5.4-mini) ───────────────────
    print("\n" + "="*70)
    print("CYCLE 3: v9 guidance (from GPT-5.4-mini tuning)")
    print("="*70)
    v9_guidance = (
        "Manifesto quasi-sentences are often fragments, so use the previous passage to infer "
        "the underlying policy domain before selecting a label. Prefer the most specific "
        "substantive policy label supported by the sentence plus context rather than a generic "
        "political-process label. If surface words like committee, subsidy, tax credit, or "
        "security conflict with the broader context, trust the broader context. DEMOCRACY covers "
        "transparency, openness, accountability of government processes, and citizen "
        "participation — not POLITICAL_CORRUPTION (which is only actual malfeasance). "
        "TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards; "
        "TRADITIONAL_MORALITY_NEGATIVE covers liberalising divorce, abortion, drug laws, or "
        "non-traditional family values. EQUALITY_POSITIVE covers reducing inequality, improving "
        "access to housing, legal services, or benefits for disadvantaged groups — even when "
        "specific policy instruments are mentioned."
    )
    r3 = run_experiment(
        name="c3_v9_guidance",
        model=best_model,
        guidance=v9_guidance,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r3)
    diagnose_errors(r3, df)
    print_comparison(all_results)

    # ── Cycle 4: Try the other model with v9 guidance ─────────────────────
    other_model = r1["model"] if best_model == r2["model"] else r2["model"]
    print(f"\n{'='*70}")
    print(f"CYCLE 4: v9 guidance with {other_model}")
    print("="*70)
    r4 = run_experiment(
        name="c4_other_v9_guidance",
        model=other_model,
        guidance=v9_guidance,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r4)
    diagnose_errors(r4, df)
    print_comparison(all_results)

    # ── Cycle 5: Minimal context-first guidance ───────────────────────────
    # From GPT experiments, shorter guidance sometimes works better
    print(f"\n{'='*70}")
    print(f"CYCLE 5: Minimal context-first guidance (shorter than v9)")
    print("="*70)
    minimal_guidance = (
        "Manifesto quasi-sentences are often fragments. Use the previous passage to infer "
        "the underlying policy domain. Prefer the most specific substantive policy label "
        "rather than a generic political-process label. When surface words conflict with "
        "the broader context, trust the broader context."
    )
    # Use whichever model+guidance combo was best so far
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    best_model_so_far = best_so_far["model"]
    r5 = run_experiment(
        name="c5_minimal_guidance",
        model=best_model_so_far,
        guidance=minimal_guidance,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r5)
    diagnose_errors(r5, df)
    print_comparison(all_results)

    # After cycle 5, decide what to tune next based on errors
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    print(f"\n>>> Best so far: {best_so_far['name']} (κ={best_so_far['kappa']:.3f})")
    print(f">>> Target: κ ≈ 0.56 (GPT-5.4-mini level)")

    # ── Cycle 6: Full codebook (no gold-only) with best model ────────────
    # Test whether gold-only filtering helps OLMo as much as GPT
    print(f"\n{'='*70}")
    print(f"CYCLE 6: Full codebook + remap (no gold-only filter)")
    print("="*70)
    best_guidance = best_so_far["guidance"]
    r6 = run_experiment(
        name="c6_full_codebook_remap",
        model=best_model_so_far,
        guidance=best_guidance,
        sample_indices=sample,
        gold_only=False,
        remap=True,
    )
    all_results.append(r6)
    diagnose_errors(r6, df)
    print_comparison(all_results)

    # ── Dynamic cycles 7-10: targeted guidance based on error analysis ────
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    best_model_final = best_so_far["model"]
    best_gold_only = best_so_far["gold_only"]

    # Cycle 7: Add output format reinforcement
    print(f"\n{'='*70}")
    print(f"CYCLE 7: Output format reinforcement")
    print("="*70)
    format_guidance = best_so_far["guidance"] or ""
    if format_guidance:
        format_guidance += " "
    format_guidance += (
        "Respond with ONLY the label name in all caps, nothing else. "
        "Do not explain your reasoning."
    )
    r7 = run_experiment(
        name="c7_format_reinforced",
        model=best_model_final,
        guidance=format_guidance,
        sample_indices=sample,
        gold_only=best_gold_only,
    )
    all_results.append(r7)
    diagnose_errors(r7, df)
    print_comparison(all_results)

    # Cycle 8: Targeted guidance based on top confusions from best run
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    print(f"\n>>> Best after 7 cycles: {best_so_far['name']} (κ={best_so_far['kappa']:.3f})")

    # Analyze top confusions to build targeted guidance
    top_confusions = sorted(best_so_far["confusion"].items(), key=lambda x: -x[1])[:5]
    print(f"Top confusions to address:")
    for pair, count in top_confusions:
        print(f"  {pair}: {count}")

    print(f"\n{'='*70}")
    print(f"CYCLE 8: Targeted confusion guidance")
    print("="*70)
    targeted_guidance = v9_guidance + (
        " WELFARE_POSITIVE covers social services, healthcare, housing provision, and pensions. "
        "NON-ECONOMIC_DEMOGRAPHIC_GROUPS covers references to specific social groups (elderly, "
        "youth, women, disabled) as groups rather than as policy beneficiaries. "
        "TECHNOLOGY_AND_INFRASTRUCTURE covers transport, communication networks, and "
        "technology development — not environmental policy even when green technology is mentioned."
    )
    r8 = run_experiment(
        name="c8_targeted_confusions",
        model=best_so_far["model"],
        guidance=targeted_guidance,
        sample_indices=sample,
        gold_only=best_so_far["gold_only"],
    )
    all_results.append(r8)
    diagnose_errors(r8, df)
    print_comparison(all_results)

    # Cycle 9: Try instruct if think was best, or vice versa, with best guidance
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    alt_model = "allenai/olmo-3.1-32b-think" if "instruct" in best_so_far["model"] else "allenai/olmo-3.1-32b-instruct"
    print(f"\n{'='*70}")
    print(f"CYCLE 9: Best guidance ({best_so_far['name']}) with alt model ({alt_model})")
    print("="*70)
    r9 = run_experiment(
        name="c9_alt_model_best_guidance",
        model=alt_model,
        guidance=best_so_far["guidance"],
        sample_indices=sample,
        gold_only=best_so_far["gold_only"],
    )
    all_results.append(r9)
    diagnose_errors(r9, df)
    print_comparison(all_results)

    # Cycle 10: One more attempt — combine best elements
    best_so_far = max(all_results, key=lambda x: x["kappa"])
    print(f"\n{'='*70}")
    print(f"CYCLE 10: Final optimization attempt")
    print("="*70)
    # Try a clean, focused version of the best guidance
    clean_guidance = (
        "Manifesto quasi-sentences are often fragments, so use the previous passage to infer "
        "the underlying policy domain before selecting a label. Classify by the rhetorical "
        "purpose of the statement, not by surface keywords. DEMOCRACY covers transparency, "
        "openness, accountability, and citizen participation. EQUALITY_POSITIVE covers reducing "
        "inequality and improving access for disadvantaged groups. When in doubt between a "
        "generic process label and a specific policy label, choose the specific policy label."
    )
    r10 = run_experiment(
        name="c10_clean_focused",
        model=best_so_far["model"],
        guidance=clean_guidance,
        sample_indices=sample,
        gold_only=True,
    )
    all_results.append(r10)
    diagnose_errors(r10, df)

    # ── Final comparison ──────────────────────────────────────────────────
    print_comparison(all_results)

    best_final = max(all_results, key=lambda x: x["kappa"])
    print(f"\n{'*'*70}")
    print(f"BEST RESULT: {best_final['name']}")
    print(f"  Model: {best_final['model']}")
    print(f"  κ = {best_final['kappa']:.3f}, wF1 = {best_final['wf1']:.3f}")
    print(f"  Legal rate: {best_final['legal_rate']:.1f}%")
    print(f"  Gold-only: {best_final['gold_only']}")
    print(f"  Guidance: {best_final['guidance']}")
    print(f"{'*'*70}")

    target_kappa = 0.56
    if best_final["kappa"] >= target_kappa - 0.02:
        print(f"\n>>> Within striking distance of target (κ={target_kappa}). Running full dev set evaluation...")

        # Full dev set evaluation
        full_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
        print(f"\nFull dev set: {len(full_indices)} items")

        r_full = run_experiment(
            name=f"full_{best_final['name']}",
            model=best_final["model"],
            guidance=best_final["guidance"],
            sample_indices=full_indices,
            gold_only=best_final["gold_only"],
        )
        print(f"\n{'*'*70}")
        print(f"FULL DEV SET RESULT")
        print(f"  κ = {r_full['kappa']:.3f}, wF1 = {r_full['wf1']:.3f}")
        print(f"  Legal rate: {r_full['legal_rate']:.1f}%")
        print(f"{'*'*70}")
    else:
        print(f"\n>>> Best κ = {best_final['kappa']:.3f}, target = {target_kappa}. Gap = {target_kappa - best_final['kappa']:.3f}")
        print(f">>> May need more tuning cycles or a different approach.")
