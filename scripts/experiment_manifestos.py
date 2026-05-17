#!/usr/bin/env python3
"""
Manifestos × GPT-5.4-mini flex × prompt tuning.
Runs 100-item samples and reports weighted F1 + Cohen's κ.

Key insight: the codebook has 140 labels but gold uses 51 parent labels.
Sub-label → parent remapping is a critical lever.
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
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "halterman" / "manifestos_experiments"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ── Config ──────────────────────────────────────────────────────────────────
MODEL = "gpt-5.4-mini-2026-03-17"
API_URL = "https://api.openai.com/v1/chat/completions"
SAMPLE_SIZE = 100
SAMPLE_SEED = 42
MAX_WORKERS = 10

# ── Sub-label → parent-label remapping ────────────────────────────────────
# The codebook defines 140 fine-grained sub-labels; gold standard uses 51 parent labels.
# This map converts sub-label predictions to their parent gold labels.

SUBLABEL_TO_PARENT = {
    # Automatic prefix-matched (from codebook structure)
    "AGRICULTURE_AND_FARMERS_POSITIVE": "AGRICULTURE_POSITIVE",
    "AGRICULTURE_AND_FARMERS_NEGATIVE": "AGRICULTURE_POSITIVE",  # no AGRICULTURE_NEGATIVE in gold
    "CIVIC_MINDEDNESS:_GENERAL_POSITIVE": "CIVIC_MINDEDNESS_POSITIVE",
    "DEMOCRACY:_GENERAL_POSITIVE": "DEMOCRACY",
    "DEMOCRACY:_GENERAL_NEGATIVE": "DEMOCRACY",
    "FREEDOM": "FREEDOM_AND_HUMAN_RIGHTS",
    "HUMAN_RIGHTS": "FREEDOM_AND_HUMAN_RIGHTS",
    "MULTICULTURALISM:_GENERAL_POSITIVE": "MULTICULTURALISM_POSITIVE",
    "MULTICULTURALISM:_GENERAL_NEGATIVE": "MULTICULTURALISM_NEGATIVE",
    "MULTICULTURALISM:_IMMIGRANTS_ASSIMILATION": "MULTICULTURALISM_POSITIVE",  # integration = positive framing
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

    # Country-specific foreign relations → FOREIGN_SPECIAL_POSITIVE/NEGATIVE
    "FOREIGN_SPECIAL_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",  # no FOREIGN_SPECIAL_NEGATIVE in gold
    "RUSSIA_POSITIVE": "FOREIGN_SPECIAL_POSITIVE",
    "RUSSIA_NEGATIVE": "FOREIGN_SPECIAL_POSITIVE",  # still about a specific foreign country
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

    # Democracy sub-types → DEMOCRACY
    "DIRECT_DEMOCRACY_POSITIVE": "DEMOCRACY",
    "REPRESENTATIVE_DEMOCRACY_POSITIVE": "DEMOCRACY",
    "TRANSITION_TO_DEMOCRACY": "DEMOCRACY",
    "BOTTOM-UP_ACTIVISM": "DEMOCRACY",
    "CHECKS_AND_BALANCES_POSITIVE": "DEMOCRACY",

    # Political system sub-types
    "CENTRALISATION": "DECENTRALISATION",  # opposite of decentralisation, same domain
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

    # Transition labels
    "TRANSITION:_PRE-DEMOCRATIC_ELITES_POSITIVE": "POLITICAL_AUTHORITY",
    "TRANSITION:_PRE-DEMOCRATIC_ELITES_NEGATIVE": "POLITICAL_CORRUPTION",
    "TRANSITION:_REHABILITATION_AND_COMPENSATION": "FREEDOM_AND_HUMAN_RIGHTS",

    # Citizenship
    "RESTRICT_CITIZENSHIP_POSITIVE": "NATIONAL_WAY_OF_LIFE_POSITIVE",
    "LAX_CITIZENSHIP_POSITIVE": "MULTICULTURALISM_POSITIVE",

    # Economic sub-types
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

    # Welfare/quality of life sub-types
    "PRIV-PUB_MIX_CULTURE_POSITIVE": "CULTURE_POSITIVE",
    "PRIV-PUB_MIX_SOCIAL_JUSTICE_POSITIVE": "EQUALITY_POSITIVE",
    "PRIV-PUB_MIX_WELFARE_POSITIVE": "WELFARE_POSITIVE",
    "PRIV-PUB_MIX_EDUCATION_POSITIVE": "EDUCATION_POSITIVE",
    "SUSTAINABILITY_POSITIVE": "ENVIRONMENTALISM_POSITIVE",
    "CULTURAL_AUTONOMY_POSITIVE": "CULTURE_POSITIVE",

    # Security/law
    "NATIONAL_SECURITY_POSITIVE": "LAW_AND_ORDER_POSITIVE",
    "LAW_AND_ORDER_NEGATIVE": "LAW_AND_ORDER_POSITIVE",  # no LAW_AND_ORDER_NEGATIVE in gold... wait

    # Labour/groups
    "LABOUR_GROUPS_NEGATIVE": "LABOUR_GROUPS_POSITIVE",  # no LABOUR_GROUPS_NEGATIVE in gold

    # Minorities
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


# ── Build allowed labels (both gold and sub-labels for parsing) ──────────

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
    """Parse answer, optionally remapping sub-labels to parent gold labels."""
    if not raw:
        return None
    all_labels = get_all_codebook_labels()
    cleaned = re.sub(re.escape(r"\_"), "_", raw).upper()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(set(all_labels), key=len, reverse=True))
    match = re.findall(label_regex, cleaned)
    if not match:
        return None
    label = match[0]
    if remap and label in SUBLABEL_TO_PARENT:
        label = SUBLABEL_TO_PARENT[label]
    return label


# ── API calls ───────────────────────────────────────────────────────────────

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
    service_tier: str = "flex",
    sample_indices: list = None,
    remap: bool = True,
    gold_only: bool = False,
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
        json.dumps({"name": name, "guidance": guidance, "effort": reasoning_effort,
                     "tier": service_tier, "gold_only": gold_only,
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
    pred_labels_no_remap = []
    raw_preds = []
    for idx in sample_indices:
        true_labels.append(df.iloc[idx]["label"])
        raw = cache[idx]["raw_answer"]
        raw_preds.append(raw)
        parsed_remapped = parse_answer(raw, remap=remap)
        parsed_no_remap = parse_answer(raw, remap=False)
        pred_labels.append(parsed_remapped if parsed_remapped in gold_labels else "NA")
        pred_labels_no_remap.append(parsed_no_remap if parsed_no_remap in gold_labels else "NA")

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

    # Count how many were remapped
    remap_count = sum(1 for r, nr in zip(pred_labels, pred_labels_no_remap) if r != nr)

    report = classification_report(true_labels, pred_labels, zero_division=0)

    print(f"\n{'='*70}")
    print(f"EXPERIMENT: {name}")
    print(f"  Guidance: {guidance[:80] if guidance else 'None'}...")
    print(f"  Reasoning effort: {reasoning_effort}")
    print(f"  Service tier: {service_tier}")
    print(f"  Remap: {remap}")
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
        "guidance": guidance,
        "reasoning_effort": reasoning_effort,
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


if __name__ == "__main__":
    import sys

    # Fixed sample for all experiments
    df = load_dev()
    rng = random.Random(SAMPLE_SEED)
    valid_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    sample = sorted(rng.sample(valid_indices, min(SAMPLE_SIZE, len(valid_indices))))

    # Parse CLI
    exp_name = sys.argv[1] if len(sys.argv) > 1 else "baseline"
    guidance = sys.argv[2] if len(sys.argv) > 2 else None
    effort = sys.argv[3] if len(sys.argv) > 3 else "low"

    result = run_experiment(
        name=exp_name,
        guidance=guidance,
        reasoning_effort=effort,
        sample_indices=sample,
    )

    print(f"\nFinal: wF1={result['wf1']:.3f}, κ={result['kappa']:.3f} (with remap)")
    print(f"       wF1={result['wf1_no_remap']:.3f}, κ={result['kappa_no_remap']:.3f} (without remap)")
