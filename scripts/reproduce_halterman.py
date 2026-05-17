#!/usr/bin/env python3
"""
Reproduction of Halterman & Keith (2025) "Codebook LLMs" zero-shot experiments.
Uses a local LLM or OpenRouter via OpenAI-compatible Chat Completions API.
"""

import os
import re
import json
import time
import argparse
import random
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

import pandas as pd
import numpy as np
from sklearn.metrics import (
    classification_report,
    precision_recall_fscore_support,
    f1_score,
)
from tqdm import tqdm
import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# ── Paths ──────────────────────────────────────────────────────────────────────
DATAVERSE = Path(__file__).resolve().parents[1] / "external" / "dataverse_files"
CODEBOOK_DIR = DATAVERSE / "data" / "codebooks"
TRAIN_DEV_TEST_DIR = DATAVERSE / "data" / "train_dev_test"
RESULTS_DIR = Path(__file__).resolve().parents[1] / "results" / "halterman"
RESULTS_DIR.mkdir(exist_ok=True)
OPENAI_BATCH_DIR = RESULTS_DIR / "openai_batches"
OPENAI_BATCH_DIR.mkdir(exist_ok=True)
DEFAULT_OPENAI_MODEL = "gpt-5.4-mini-2026-03-17"

# ── Backend configuration ─────────────────────────────────────────────────────

BACKENDS = {
    "local": {
        "url": "http://127.0.0.1:8000/v1/chat/completions",
        "model": "model",
        "api_key": None,
        "max_tokens": 65536,
        "temperature": 0.0,
        "timeout": 3600,
    },
    "openrouter": {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "model": "qwen/qwen3.5-35b-a3b",
        "api_key_env": "OPENROUTER_API_KEY",
        "max_tokens": 65536,
        "temperature": 0.0,
        "timeout": 300,
    },
    "gptoss": {
        "url": "http://127.0.0.1:8013/v1/chat/completions",
        "model": "gpt-oss-20b",
        "api_key": None,
        "max_tokens": 65536,
        "temperature": 1.0,
        "timeout": 3600,
    },
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "model": DEFAULT_OPENAI_MODEL,
        "api_key_env": "OPENAI_API_KEY",
        "max_tokens": 0,
        "completion_tokens_param": "max_completion_tokens",
        "reasoning_effort": "low",
        # From first principles, reasoning models shall always run with temperature 1.
        "temperature": 1.0,
        "timeout": 300,
        "instruction_role": "developer",
    },
}

# Will be set by main()
_active_backend = None


def get_backend():
    return _active_backend


def slugify_tag(value: str) -> str:
    """Convert a model/backend string into a safe cache tag."""
    return re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_").lower()


def active_backend_tag() -> str:
    backend = get_backend()
    return backend.get("tag", "local") if backend else "local"


def build_chat_messages(system_message: str, user_message: str, backend: dict = None) -> list[dict]:
    """Build chat messages, using developer role for newer OpenAI models."""
    backend = backend or get_backend() or {}
    instruction_role = backend.get("instruction_role", "system")
    return [
        {"role": instruction_role, "content": system_message},
        {"role": "user", "content": user_message},
    ]


# ── Codebook parsing (mirrors codebook_utils.py) ──────────────────────────────

def parse_new_codebook_format(dataset: str):
    """Parse the structured codebook into a list of category dicts + instruction dict."""
    fnames = {
        "bfrs": "bfrs_codebook_new_format.txt",
        "ccc": "ccc_codebook_new_format.txt",
        "manifestos": "manifesto_codebook_new_hand.txt",
    }
    with open(CODEBOOK_DIR / fnames[dataset], "r", encoding="utf-8") as f:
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


def load_original_codebook(dataset: str) -> str:
    fnames = {
        "bfrs": "bfrs_codebook_original_format.txt",
        "ccc": "ccc_codebook_original_format.txt",
        "manifestos": "manifesto_codebook_original.txt",
    }
    with open(CODEBOOK_DIR / fnames[dataset], "r", encoding="utf-8") as f:
        return f.read()


def make_messages_new_format(
    document: str,
    codebook_list: list,
    instruction_dict: dict,
    meta: str = None,
    context: str = None,
    excluded_sections: list = None,
    extra_guidance: str = None,
):
    """Construct system + user messages in the paper's 'new format'."""
    excluded_sections = excluded_sections or []
    category_parts = []
    for section in codebook_list:
        sub = {k: v for k, v in section.items() if k not in excluded_sections}
        category_parts.append(
            "\n".join(f"{k}: {v}" for k, v in sub.items()).strip()
        )
    categories = "\n\n".join(category_parts).strip()

    context_str = (
        f'\n\nTo provide some context for your coding, here\'s the previous passage: "{context}".'
        if context
        else ""
    )
    meta_str = f"\n\nThe following is {meta}." if meta else ""

    system_message = (
        f"Instructions: {instruction_dict['Instruction']}\n"
        f"Task Type: {instruction_dict['Task']}"
    )
    if extra_guidance:
        system_message += f"\nAdditional Guidance: {extra_guidance.strip()}"
    user_message = f"Categories:\n{categories}{context_str}{meta_str}\n\nDocument: {document}"

    if "Output Reminder" not in excluded_sections:
        user_message += "\n\n" + instruction_dict["Output Reminder"]

    return system_message, user_message


def make_messages_original(document: str, codebook_text: str, instruction_dict: dict):
    """Construct system + user messages in the 'original' codebook format."""
    system_message = (
        f"Instructions: {instruction_dict['Instruction']}\n\nCategories:\n{codebook_text}"
    )
    user_message = f"Document: {document}"
    return system_message, user_message


# ── LLM API calling ───────────────────────────────────────────────────────────

def call_llm(system_message: str, user_message: str) -> tuple:
    """Call the configured Chat Completions API and return (content, reasoning) tuple."""
    backend = get_backend()
    headers = {"Content-Type": "application/json"}
    api_key = backend.get("api_key")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": backend["model"],
        "messages": build_chat_messages(system_message, user_message, backend=backend),
        "temperature": backend.get("temperature", 0.0),
    }
    if backend.get("service_tier"):
        payload["service_tier"] = backend["service_tier"]
    if backend.get("reasoning_effort"):
        payload["reasoning_effort"] = backend["reasoning_effort"]
    if backend.get("max_tokens", 0) > 0:
        payload[backend.get("completion_tokens_param", "max_tokens")] = backend["max_tokens"]
    timeout = backend["timeout"]

    for attempt in range(3):
        try:
            resp = requests.post(backend["url"], json=payload, headers=headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            reasoning = msg.get("reasoning", "") or msg.get("reasoning_content", "") or ""
            return content, reasoning
        except requests.exceptions.Timeout:
            print(f"  [timeout on attempt {attempt+1}/3]")
            if attempt < 2:
                time.sleep(5)
            else:
                print(f"  API call timed out after 3 attempts")
                return "", ""
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else "?"
            body = ""
            try:
                body = e.response.text[:200]
            except Exception:
                pass
            print(f"  [HTTP {status} on attempt {attempt+1}/3: {body}]")
            if status == 429:
                time.sleep(10 * (attempt + 1))
            elif attempt < 2:
                time.sleep(2 ** attempt)
            else:
                print(f"  API call failed after 3 attempts: {e}")
                return "", ""
        except Exception as e:
            print(f"  [error on attempt {attempt+1}/3: {e}]")
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                print(f"  API call failed after 3 attempts: {e}")
                return "", ""


def parse_answer(raw_answer: str, allowed_labels: list) -> str:
    """Extract a valid label from the model's raw text output."""
    if not raw_answer:
        return None
    cleaned = re.sub(re.escape(r"\_"), "_", raw_answer).upper()
    label_regex = "|".join(re.escape(lbl) for lbl in sorted(set(allowed_labels), key=len, reverse=True))
    match = re.findall(label_regex, cleaned)
    return match[0] if match else None


# ── Cache management ──────────────────────────────────────────────────────────

_cache_lock = Lock()


def _cache_path_for_tag(backend_tag: str, dataset: str, codebook_type: str, excluded_tag: str) -> Path:
    return RESULTS_DIR / f"cache_{backend_tag}_{dataset}_{codebook_type}_{excluded_tag}.jsonl"


def _cache_path(dataset: str, codebook_type: str, excluded_tag: str) -> Path:
    backend = get_backend()
    backend_tag = backend.get("tag", "local")
    return _cache_path_for_tag(backend_tag, dataset, codebook_type, excluded_tag)


def _load_cache(path: Path) -> dict:
    cache = {}
    if path.exists():
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                cache[rec["idx"]] = rec["raw_answer"]
    return cache


def _load_cache_records(path: Path) -> dict:
    records = {}
    if path.exists():
        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                records[rec["idx"]] = rec
    return records


def _append_cache(path: Path, idx: int, raw_answer: str, reasoning: str = ""):
    with _cache_lock:
        rec = {"idx": idx, "raw_answer": raw_answer}
        if reasoning:
            rec["reasoning"] = reasoning
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")


def select_reference_error_indices(
    dataset: str,
    codebook_type: str,
    split: str = "dev",
    excluded_sections: list = None,
    reference_backend_tag: str = "local",
) -> list[int]:
    """Return indices where a reference backend prediction is wrong for this dataset/run."""
    excluded_sections = excluded_sections or []
    excluded_tag = "_".join(excluded_sections) if excluded_sections else "none"
    df = pd.read_csv(TRAIN_DEV_TEST_DIR / f"{dataset}_{split}.csv")
    labels = df["label"].tolist()
    valid_gold_labels = {lbl for lbl in labels if pd.notna(lbl)}

    codebook_list, _instruction_dict = parse_new_codebook_format(dataset)
    allowed_labels = [section["Label"] for section in codebook_list]
    cache_path = _cache_path_for_tag(reference_backend_tag, dataset, codebook_type, excluded_tag)
    cache_records = _load_cache_records(cache_path)

    wrong_indices = []
    for idx, gold_label in enumerate(labels):
        if pd.isna(gold_label):
            continue
        rec = cache_records.get(idx)
        if not rec:
            continue
        pred = parse_answer(rec.get("raw_answer", ""), allowed_labels)
        pred_clean = pred if pred in valid_gold_labels else "NA"
        if pred_clean != gold_label:
            wrong_indices.append(idx)
    return wrong_indices


# ── Zero-shot experiment ──────────────────────────────────────────────────────

def prepare_zero_shot_run(
    dataset: str,
    codebook_type: str = "new_format",
    excluded_sections: list = None,
    split: str = "dev",
    only_indices: list[int] = None,
    extra_guidance: str = None,
):
    """Prepare dataset rows, prompts, and label metadata for a zero-shot run."""
    excluded_sections = excluded_sections or []
    excluded_tag = "_".join(excluded_sections) if excluded_sections else "none"

    df = pd.read_csv(TRAIN_DEV_TEST_DIR / f"{dataset}_{split}.csv")
    documents = df["text"].tolist()
    labels = df["label"].tolist()
    meta_list = df["meta"].tolist() if "meta" in df.columns else [None] * len(documents)
    context_list = (
        df["context"].tolist() if "context" in df.columns else [None] * len(documents)
    )

    codebook_list, instruction_dict = parse_new_codebook_format(dataset)
    old_codebook = load_original_codebook(dataset)
    allowed_labels = [s["Label"] for s in codebook_list]

    if only_indices is None:
        eval_indices = [i for i, lbl in enumerate(labels) if pd.notna(lbl)]
    else:
        eval_indices = sorted({i for i in only_indices if 0 <= i < len(documents) and pd.notna(labels[i])})

    message_pairs = {}
    for i in eval_indices:
        doc = documents[i]
        meta = meta_list[i] if pd.notna(meta_list[i]) else None
        ctx = context_list[i] if pd.notna(context_list[i]) else None
        if "meta" in excluded_sections:
            meta = None
        if "context" in excluded_sections:
            ctx = None

        if codebook_type == "original":
            sys_msg, usr_msg = make_messages_original(doc, old_codebook, instruction_dict)
        else:
            sys_msg, usr_msg = make_messages_new_format(
                doc,
                codebook_list,
                instruction_dict,
                meta=meta,
                context=ctx,
                excluded_sections=excluded_sections,
                extra_guidance=extra_guidance,
            )
        message_pairs[i] = (sys_msg, usr_msg)

    valid_gold_labels = {lbl for lbl in labels if pd.notna(lbl)}

    return {
        "dataset": dataset,
        "codebook_type": codebook_type,
        "excluded_sections": excluded_sections,
        "excluded_tag": excluded_tag,
        "labels": labels,
        "eval_indices": eval_indices,
        "allowed_labels": allowed_labels,
        "valid_gold_labels": valid_gold_labels,
        "message_pairs": message_pairs,
    }

def run_zero_shot(
    dataset: str,
    codebook_type: str = "new_format",
    excluded_sections: list = None,
    split: str = "dev",
    max_workers: int = 4,
    only_indices: list[int] = None,
    extra_guidance: str = None,
    allow_api_calls: bool = True,
):
    """Run zero-shot classification on a dataset, return results dict."""
    prep = prepare_zero_shot_run(
        dataset=dataset,
        codebook_type=codebook_type,
        excluded_sections=excluded_sections,
        split=split,
        only_indices=only_indices,
        extra_guidance=extra_guidance,
    )

    excluded_sections = prep["excluded_sections"]
    excluded_tag = prep["excluded_tag"]
    labels = prep["labels"]
    allowed_labels = prep["allowed_labels"]
    eval_indices = prep["eval_indices"]
    eval_index_set = set(eval_indices)
    valid_gold_labels = prep["valid_gold_labels"]
    message_pairs = prep["message_pairs"]

    # Load cache
    cache_file = _cache_path(dataset, codebook_type, excluded_tag)
    cache = _load_cache(cache_file)
    raw_answers = {}
    for idx, ans in cache.items():
        if idx in eval_index_set:
            raw_answers[idx] = ans

    # Find uncached indices
    to_process = [i for i in eval_indices if raw_answers.get(i) is None]
    print(f"  {dataset}/{codebook_type} (excl={excluded_tag}): {len(eval_indices)} eval, {len(to_process)} to process, {len(raw_answers)} cached")

    if to_process and not allow_api_calls:
        raise RuntimeError(
            f"missing {len(to_process)} cached predictions for {dataset}/{codebook_type} "
            f"(backend tag: {active_backend_tag()})"
        )

    if to_process:
        pbar = tqdm(total=len(to_process), desc=f"{dataset}/{codebook_type}")
        start_time = time.time()
        completed_count = [0]

        def _process(idx):
            sys_msg, usr_msg = message_pairs[idx]
            t0 = time.time()
            content, reasoning = call_llm(sys_msg, usr_msg)
            elapsed = time.time() - t0
            return idx, content, reasoning, elapsed

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(_process, i): i for i in to_process}
            for future in as_completed(futures):
                idx, content, reasoning, call_time = future.result()
                raw_answers[idx] = content
                _append_cache(cache_file, idx, content, reasoning)
                completed_count[0] += 1
                pbar.update(1)
                # Log progress every 10 items
                if completed_count[0] % 10 == 0:
                    elapsed_total = time.time() - start_time
                    rate = completed_count[0] / elapsed_total * 3600
                    remaining = (len(to_process) - completed_count[0]) / (rate / 3600) if rate > 0 else 0
                    print(f"  [{completed_count[0]}/{len(to_process)}] last={call_time:.1f}s, rate={rate:.0f}/hr, ETA={remaining/60:.0f}min")
        pbar.close()

    # Parse answers
    raw_eval_answers = [raw_answers.get(i) for i in eval_indices]
    true_eval_labels = [labels[i] for i in eval_indices]
    parsed = [parse_answer(raw, allowed_labels) for raw in raw_eval_answers]
    parsed_clean = [p if p in valid_gold_labels else "NA" for p in parsed]

    # Metrics
    prec, rec, f1, _ = precision_recall_fscore_support(
        true_eval_labels, parsed_clean, average="weighted", zero_division=0
    )
    report = classification_report(true_eval_labels, parsed_clean, zero_division=0)

    # Legal label rate (Test I)
    legal_rate = sum(1 for p in parsed if p is not None) / len(parsed) if parsed else 0.0

    pred_dist = dict(Counter(parsed_clean))
    true_dist = dict(Counter(true_eval_labels))

    return {
        "dataset": dataset,
        "codebook_type": codebook_type,
        "excluded_sections": excluded_sections,
        "n_total": len(eval_indices),
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "legal_label_rate": legal_rate,
        "classification_report": report,
        "pred_distribution": pred_dist,
        "true_distribution": true_dist,
        "raw_answers": raw_eval_answers,
        "parsed_answers": parsed_clean,
        "true_labels": true_eval_labels,
        "indices": eval_indices,
        "extra_guidance": extra_guidance,
    }


# ── OpenAI Batch API helpers ──────────────────────────────────────────────────

def make_batch_custom_id(dataset: str, codebook_type: str, excluded_tag: str, idx: int) -> str:
    return f"{dataset}|{codebook_type}|{excluded_tag}|{idx}"


def parse_batch_custom_id(custom_id: str) -> tuple[str, str, str, int]:
    dataset, codebook_type, excluded_tag, idx_str = custom_id.split("|", 3)
    return dataset, codebook_type, excluded_tag, int(idx_str)


def build_batch_body(system_message: str, user_message: str) -> dict:
    backend = get_backend()
    body = {
        "model": backend["model"],
        "messages": build_chat_messages(system_message, user_message, backend=backend),
        "temperature": backend.get("temperature", 0.0),
    }
    if backend.get("reasoning_effort"):
        body["reasoning_effort"] = backend["reasoning_effort"]
    if backend.get("max_tokens", 0) > 0:
        body[backend.get("completion_tokens_param", "max_tokens")] = backend["max_tokens"]
    return body


def openai_headers(json_content: bool = True) -> dict:
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set in environment or .env file")
    headers = {"Authorization": f"Bearer {api_key}"}
    if json_content:
        headers["Content-Type"] = "application/json"
    return headers


def write_openai_batch_input(
    datasets: list[str],
    codebook_types: list[str],
    split: str = "dev",
    only_wrongs_from_backend: str = "",
    sample_size: int = 0,
    sample_seed: int = 42,
    extra_guidance: str = None,
) -> tuple[Path, Path, dict]:
    """Build a Batch API jsonl file and a manifest for the selected eval runs."""
    backend = get_backend()
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    input_path = OPENAI_BATCH_DIR / f"batch_input_{active_backend_tag()}_{timestamp}.jsonl"
    manifest_path = OPENAI_BATCH_DIR / f"batch_manifest_{active_backend_tag()}_{timestamp}.json"

    request_count = 0
    request_groups = []

    with open(input_path, "w", encoding="utf-8") as fout:
        for dataset in datasets:
            for codebook_type in codebook_types:
                only_indices = None
                if only_wrongs_from_backend:
                    only_indices = select_reference_error_indices(
                        dataset=dataset,
                        codebook_type=codebook_type,
                        split=split,
                        reference_backend_tag=only_wrongs_from_backend,
                    )
                    if sample_size > 0 and len(only_indices) > sample_size:
                        rng = random.Random(sample_seed)
                        only_indices = sorted(rng.sample(only_indices, sample_size))

                prep = prepare_zero_shot_run(
                    dataset=dataset,
                    codebook_type=codebook_type,
                    split=split,
                    only_indices=only_indices,
                    extra_guidance=extra_guidance,
                )
                cache_file = _cache_path(dataset, codebook_type, prep["excluded_tag"])
                cache = _load_cache(cache_file)
                pending_indices = [i for i in prep["eval_indices"] if cache.get(i) is None]

                for idx in pending_indices:
                    sys_msg, usr_msg = prep["message_pairs"][idx]
                    request = {
                        "custom_id": make_batch_custom_id(dataset, codebook_type, prep["excluded_tag"], idx),
                        "method": "POST",
                        "url": "/v1/chat/completions",
                        "body": build_batch_body(sys_msg, usr_msg),
                    }
                    fout.write(json.dumps(request) + "\n")
                    request_count += 1

                request_groups.append({
                    "dataset": dataset,
                    "codebook_type": codebook_type,
                    "excluded_tag": prep["excluded_tag"],
                    "eval_count": len(prep["eval_indices"]),
                    "pending_count": len(pending_indices),
                    "cache_path": str(cache_file),
                })

    manifest = {
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "backend_tag": active_backend_tag(),
        "model": backend["model"],
        "split": split,
        "input_file_path": str(input_path),
        "request_count": request_count,
        "request_groups": request_groups,
        "batch": None,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2))
    return input_path, manifest_path, manifest


def upload_openai_batch_file(file_path: Path) -> dict:
    with open(file_path, "rb") as fin:
        resp = requests.post(
            "https://api.openai.com/v1/files",
            headers=openai_headers(json_content=False),
            data={"purpose": "batch"},
            files={"file": (file_path.name, fin, "application/jsonl")},
            timeout=600,
        )
    resp.raise_for_status()
    return resp.json()


def create_openai_batch(input_file_id: str, description: str = "") -> dict:
    payload = {
        "input_file_id": input_file_id,
        "endpoint": "/v1/chat/completions",
        "completion_window": "24h",
        "metadata": {
            "description": description or f"codebook-eval:{get_backend()['model']}",
        },
    }
    resp = requests.post(
        "https://api.openai.com/v1/batches",
        headers=openai_headers(),
        json=payload,
        timeout=300,
    )
    resp.raise_for_status()
    return resp.json()


def retrieve_openai_batch(batch_id: str) -> dict:
    resp = requests.get(
        f"https://api.openai.com/v1/batches/{batch_id}",
        headers=openai_headers(),
        timeout=300,
    )
    resp.raise_for_status()
    return resp.json()


def download_openai_file(file_id: str, output_path: Path):
    resp = requests.get(
        f"https://api.openai.com/v1/files/{file_id}/content",
        headers=openai_headers(json_content=False),
        timeout=600,
    )
    resp.raise_for_status()
    output_path.write_bytes(resp.content)


def load_batch_manifest(path: str) -> dict:
    return json.loads(Path(path).read_text())


def save_batch_manifest(path: Path, manifest: dict):
    path.write_text(json.dumps(manifest, indent=2))


def extract_chat_completion_text(body: dict) -> tuple[str, str]:
    choices = body.get("choices") or []
    if not choices:
        return "", ""
    message = choices[0].get("message") or {}
    content = message.get("content", "") or ""
    if isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, dict):
                if item.get("type") in {"text", "output_text"} and item.get("text"):
                    text_parts.append(item["text"])
        content = "\n".join(text_parts)
    reasoning = message.get("reasoning", "") or message.get("reasoning_content", "") or ""
    return content, reasoning


def ingest_batch_output(output_path: Path, backend_tag: str = None) -> dict:
    """Convert OpenAI batch output lines into the existing cache format."""
    backend_tag = backend_tag or active_backend_tag()
    existing_by_cache = {}
    added = 0
    skipped = 0
    failed = 0

    with open(output_path, "r", encoding="utf-8") as fin:
        for line in fin:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            custom_id = rec.get("custom_id", "")
            if not custom_id:
                failed += 1
                continue

            dataset, codebook_type, excluded_tag, idx = parse_batch_custom_id(custom_id)
            cache_path = _cache_path_for_tag(backend_tag, dataset, codebook_type, excluded_tag)
            existing = existing_by_cache.setdefault(cache_path, set(_load_cache(cache_path).keys()))

            if idx in existing:
                skipped += 1
                continue

            response = rec.get("response") or {}
            body = response.get("body") or {}
            raw_answer, reasoning = extract_chat_completion_text(body)
            _append_cache(cache_path, idx, raw_answer, reasoning)
            existing.add(idx)
            added += 1

    return {"added": added, "skipped": skipped, "failed": failed}


def summarize_batch_status(batch: dict) -> str:
    counts = batch.get("request_counts") or {}
    return (
        f"status={batch.get('status')} "
        f"completed={counts.get('completed', 0)} "
        f"failed={counts.get('failed', 0)} "
        f"total={counts.get('total', 0)}"
    )


# ── Bootstrap confidence intervals ───────────────────────────────────────────

def bootstrap_f1_ci(true_labels, pred_labels, n_bootstrap=500, ci=0.95):
    """Compute bootstrap CI for weighted F1."""
    rng = np.random.RandomState(42)
    f1_scores = []
    n = len(true_labels)
    true_arr = np.array(true_labels)
    pred_arr = np.array(pred_labels)
    for _ in range(n_bootstrap):
        idx = rng.choice(n, size=n, replace=True)
        f1_val = f1_score(true_arr[idx], pred_arr[idx], average="weighted", zero_division=0)
        f1_scores.append(f1_val)
    lo = np.percentile(f1_scores, (1 - ci) / 2 * 100)
    hi = np.percentile(f1_scores, (1 + ci) / 2 * 100)
    return lo, hi


# ── Ablation study ────────────────────────────────────────────────────────────

ABLATION_CONFIGS = [
    {"name": "Full codebook", "excluded": []},
    {"name": "− Output Reminder", "excluded": ["Output Reminder"]},
    {"name": "− Examples", "excluded": ["Positive Example", "Negative Example"]},
    {"name": "− Examples, Clarifications", "excluded": ["Positive Example", "Negative Example", "Clarification", "Negative Clarification"]},
    {"name": "− Examples, Clarif., Reminder", "excluded": ["Positive Example", "Negative Example", "Clarification", "Negative Clarification", "Output Reminder"]},
    {"name": "− Examples, Clarif., Defn., Reminder", "excluded": ["Positive Example", "Negative Example", "Clarification", "Negative Clarification", "Definition", "Output Reminder"]},
]


# ── Markdown report generation ────────────────────────────────────────────────

def generate_report(results: list, ablation_results: list = None, backend_name: str = "local"):
    """Generate a Markdown report from results."""
    backend = get_backend()
    model_name = backend["model"]

    lines = []
    lines.append("# Reproduction: Halterman & Keith (2025) — Zero-Shot Codebook-LLM Measurement")
    lines.append("")
    lines.append(f"**Date:** {time.strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"**Model:** `{model_name}`")
    lines.append(f"**Backend:** {backend_name} (`{backend['url']}`)")
    lines.append(f"**Split:** dev (same as paper)")
    lines.append("")
    lines.append("This reproduces the zero-shot evaluation (Stage 2) from *Codebook LLMs: Evaluating")
    lines.append("LLMs as Measurement Tools for Political Science Concepts* (Halterman & Keith, 2025,")
    lines.append("*Political Analysis*). The original paper used Mistral-7B and Llama-8B; we use")
    lines.append(f"`{model_name}` to evaluate how a reasoning model performs on these codebook tasks.")
    lines.append("")

    # ── Table 1 reproduction: Dataset descriptives ──
    lines.append("## Dataset Descriptive Statistics (cf. Table 1)")
    lines.append("")
    lines.append("| Dataset | Num. classes | Num. dev instances |")
    lines.append("|---------|-------------:|-------------------:|")
    datasets_seen = {}
    for r in results:
        ds = r["dataset"]
        if ds not in datasets_seen:
            datasets_seen[ds] = r
            n_classes = len(set(r["true_labels"]))
            lines.append(f"| {ds.upper()} | {n_classes} | {r['n_total']} |")
    lines.append("")

    # ── Table 3 reproduction: Zero-shot weighted F1 ──
    lines.append("## Zero-Shot Weighted F1 Scores (cf. Table 3)")
    lines.append("")
    lines.append("The paper reports weighted F1 on the dev set for each dataset × codebook format.")
    lines.append("Square brackets show 95% bootstrap CIs (500 resamples).")
    lines.append("")

    lines.append("| Dataset | Codebook format | Weighted F1 | 95% CI | Legal label rate |")
    lines.append("|---------|-----------------|------------:|-------:|----------------:|")

    paper_baselines = {
        ("bfrs", "new_format"): {"Llama-8B": 0.57, "Mistral-7B": 0.53},
        ("bfrs", "original"): {"Llama-8B": 0.55, "Mistral-7B": 0.44},
        ("ccc", "new_format"): {"Llama-8B": 0.61, "Mistral-7B": 0.65},
        ("ccc", "original"): {"Llama-8B": 0.48, "Mistral-7B": 0.51},
        ("manifestos", "new_format"): {"Llama-8B": 0.19, "Mistral-7B": 0.15},
        ("manifestos", "original"): {"Llama-8B": 0.21, "Mistral-7B": 0.14},
    }

    main_results = [r for r in results if not r["excluded_sections"]]
    for r in sorted(main_results, key=lambda x: (x["dataset"], x["codebook_type"])):
        lo, hi = bootstrap_f1_ci(r["true_labels"], r["parsed_answers"])
        ds = r["dataset"].upper()
        ct = r["codebook_type"]
        ct_label = "Ours (structured)" if ct == "new_format" else "Original"
        lines.append(
            f"| {ds} | {ct_label} | {r['f1']:.2f} | [{lo:.2f}–{hi:.2f}] | {r['legal_label_rate']:.2%} |"
        )
    lines.append("")

    # Comparison table
    lines.append("### Comparison with Paper Results (Table 3)")
    lines.append("")
    lines.append(f"| Dataset | Codebook | {model_name} | Llama-8B (paper) | Mistral-7B (paper) |")
    lines.append("|---------|----------|------------:|-----------------:|-------------------:|")
    for r in sorted(main_results, key=lambda x: (x["dataset"], x["codebook_type"])):
        ds = r["dataset"]
        ct = r["codebook_type"]
        ct_label = "Structured" if ct == "new_format" else "Original"
        paper = paper_baselines.get((ds, ct), {})
        llama = paper.get("Llama-8B", "—")
        mistral = paper.get("Mistral-7B", "—")
        llama_str = f"{llama:.2f}" if isinstance(llama, float) else llama
        mistral_str = f"{mistral:.2f}" if isinstance(mistral, float) else mistral
        lines.append(
            f"| {ds.upper()} | {ct_label} | **{r['f1']:.2f}** | {llama_str} | {mistral_str} |"
        )
    lines.append("")

    # ── Per-dataset classification reports ──
    lines.append("## Per-Dataset Classification Reports")
    lines.append("")
    for r in sorted(main_results, key=lambda x: (x["dataset"], x["codebook_type"])):
        ct_label = "Structured" if r["codebook_type"] == "new_format" else "Original"
        lines.append(f"### {r['dataset'].upper()} — {ct_label} codebook")
        lines.append("")
        lines.append("```")
        lines.append(r["classification_report"])
        lines.append("```")
        lines.append("")

    # ── Predicted vs true distribution ──
    lines.append("## Label Distribution Analysis")
    lines.append("")
    for r in sorted(main_results, key=lambda x: (x["dataset"], x["codebook_type"])):
        if r["codebook_type"] != "new_format":
            continue
        lines.append(f"### {r['dataset'].upper()} — Predicted vs True Distribution")
        lines.append("")
        all_labels = sorted(
            set(list(r["true_distribution"].keys()) + list(r["pred_distribution"].keys())),
            key=str,
        )
        lines.append("| Label | True | Predicted | Diff |")
        lines.append("|-------|-----:|----------:|-----:|")
        for lbl in all_labels:
            t = r["true_distribution"].get(lbl, 0)
            p = r["pred_distribution"].get(lbl, 0)
            lines.append(f"| {lbl} | {t} | {p} | {p - t:+d} |")
        lines.append("")

    # ── Table 4 reproduction: Ablation ──
    if ablation_results:
        lines.append("## Codebook Ablation Results on BFRS (cf. Table 4)")
        lines.append("")
        lines.append("Systematically removing components of the structured codebook to measure their contribution.")
        lines.append("")

        component_names = ["Definition", "Output Reminder", "Positive Example", "Negative Example", "Clarification", "Negative Clarification"]
        lines.append("| Ablation | " + " | ".join(component_names) + " | Dev F1 |")
        lines.append("|----------|" + "|".join(["------"] * len(component_names)) + "|-------:|")

        paper_ablation = [0.53, 0.42, 0.46, 0.43, 0.20, 0.29]

        for i, ar in enumerate(ablation_results):
            excl = set(ar["excluded_sections"])
            marks = []
            for comp in component_names:
                marks.append(" X " if comp in excl else "   ")
            paper_val = paper_ablation[i] if i < len(paper_ablation) else "—"
            paper_str = f"{paper_val:.2f}" if isinstance(paper_val, float) else paper_val
            lines.append(
                f"| {ar['name']} | " + " | ".join(marks) + f" | {ar['f1']:.2f} (paper: {paper_str}) |"
            )
        lines.append("")

    # ── Summary & Discussion ──
    lines.append("## Summary")
    lines.append("")
    lines.append("### Key Findings")
    lines.append("")

    for r in sorted(main_results, key=lambda x: (x["dataset"], x["codebook_type"])):
        if r["codebook_type"] != "new_format":
            continue
        ds = r["dataset"]
        paper = paper_baselines.get((ds, "new_format"), {})
        best_paper = max(paper.values()) if paper else 0
        delta = r["f1"] - best_paper
        direction = "higher" if delta > 0 else "lower"
        lines.append(
            f"- **{ds.upper()}**: {model_name} achieves F1={r['f1']:.2f}, "
            f"which is {abs(delta):.2f} {direction} than the best paper result ({best_paper:.2f})."
        )
    lines.append("")
    lines.append("### Methodological Notes")
    lines.append("")
    lines.append("- The paper used 7-12B parameter open-weight models (Mistral-7B, Llama-8B) with 4-bit quantization.")
    lines.append(f"- This reproduction uses `{model_name}`, a reasoning model.")
    lines.append("- Temperature is set to 0 (greedy decoding), matching the paper's `do_sample=False`.")
    lines.append("- The paper finds that structured codebook format ('ours') generally outperforms original;")
    lines.append("  we can verify whether this holds with a more capable model.")
    lines.append("- The paper reports that zero-shot performance is poor on complex tasks (Manifestos with 142 classes)")
    lines.append("  and that instruction tuning provides large improvements. We only reproduce the zero-shot stage.")
    lines.append("")

    return "\n".join(lines)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    global _active_backend

    parser = argparse.ArgumentParser(description="Reproduce Halterman & Keith (2025) zero-shot experiments")
    parser.add_argument("--datasets", default="bfrs,ccc,manifestos", help="Comma-separated datasets")
    parser.add_argument("--codebook-types", default="new_format,original", help="Comma-separated codebook types")
    parser.add_argument("--max-workers", type=int, default=4, help="Concurrent API calls")
    parser.add_argument("--run-ablation", action="store_true", help="Run ablation on BFRS")
    parser.add_argument("--output", default="reproduction_results.md", help="Output markdown file")
    parser.add_argument("--backend", default="openrouter", choices=list(BACKENDS.keys()),
                        help="API backend to use (default: openrouter)")
    parser.add_argument("--model", default="", help="Override backend model name")
    parser.add_argument("--max-tokens", type=int, default=0,
                        help="Override backend max_tokens if >0")
    parser.add_argument("--temperature", type=float, default=None,
                        help="Override backend temperature")
    parser.add_argument("--reasoning-effort", default="",
                        help="Override reasoning effort, e.g. minimal, low, medium, high")
    parser.add_argument("--service-tier", default="",
                        help="Override service tier, e.g. flex")
    parser.add_argument("--only-wrongs-from-backend", default="",
                        help="Restrict eval to indices a reference backend got wrong, e.g. 'local'")
    parser.add_argument("--sample-size", type=int, default=0,
                        help="If >0, sample this many indices from the selected eval set")
    parser.add_argument("--sample-seed", type=int, default=42,
                        help="Random seed used when sampling indices")
    parser.add_argument("--extra-guidance-file", default="",
                        help="Optional text file with additional guidance appended to the system message")
    parser.add_argument("--submit-batch", action="store_true",
                        help="Create and submit an OpenAI Batch API job for the selected runs")
    parser.add_argument("--poll-batch", action="store_true",
                        help="Fetch the current status of an OpenAI batch")
    parser.add_argument("--wait-for-batch", action="store_true",
                        help="Poll an OpenAI batch until it reaches a terminal state")
    parser.add_argument("--ingest-batch", action="store_true",
                        help="Download a completed batch output and ingest it into the local cache")
    parser.add_argument("--batch-id", default="", help="OpenAI batch id")
    parser.add_argument("--batch-manifest", default="",
                        help="Path to a saved batch manifest JSON from --submit-batch")
    parser.add_argument("--poll-interval", type=int, default=60,
                        help="Seconds between status checks when --wait-for-batch is used")
    parser.add_argument("--batch-timeout", type=int, default=0,
                        help="Maximum seconds to wait in --wait-for-batch mode; 0 means no limit")
    parser.add_argument("--evaluate-cached-only", action="store_true",
                        help="Score cached predictions only; do not make live API calls")
    args = parser.parse_args()

    # Configure backend
    backend_cfg = dict(BACKENDS[args.backend])
    if args.model:
        backend_cfg["model"] = args.model
    backend_cfg["tag"] = args.backend if not args.model else f"{args.backend}_{slugify_tag(backend_cfg['model'])}"
    if "api_key_env" in backend_cfg:
        key = os.environ.get(backend_cfg["api_key_env"], "")
        if not key:
            print(f"ERROR: {backend_cfg['api_key_env']} not set in environment or .env file")
            return
        backend_cfg["api_key"] = key
    if args.max_tokens > 0:
        backend_cfg["max_tokens"] = args.max_tokens
        backend_cfg["tag"] = f"{args.backend}{args.max_tokens}"
    if args.temperature is not None:
        backend_cfg["temperature"] = args.temperature
    if args.reasoning_effort:
        backend_cfg["reasoning_effort"] = args.reasoning_effort
    if args.service_tier:
        backend_cfg["service_tier"] = args.service_tier
        if args.service_tier == "flex" and backend_cfg.get("timeout", 0) < 900:
            backend_cfg["timeout"] = 900
    _active_backend = backend_cfg

    print(f"Backend: {args.backend} ({backend_cfg['url']})")
    print(f"Model: {backend_cfg['model']}")
    print(f"Max tokens: {backend_cfg['max_tokens']}")
    print(f"Temperature: {backend_cfg.get('temperature', 0.0)}")
    if backend_cfg.get("reasoning_effort"):
        print(f"Reasoning effort: {backend_cfg['reasoning_effort']}")
    if backend_cfg.get("service_tier"):
        print(f"Service tier: {backend_cfg['service_tier']}")

    datasets = [d.strip() for d in args.datasets.split(",")]
    codebook_types = [c.strip() for c in args.codebook_types.split(",")]
    extra_guidance = Path(args.extra_guidance_file).read_text().strip() if args.extra_guidance_file else None
    batch_related = args.submit_batch or args.poll_batch or args.wait_for_batch or args.ingest_batch

    manifest = None
    manifest_path = Path(args.batch_manifest) if args.batch_manifest else None
    if manifest_path:
        manifest = load_batch_manifest(str(manifest_path))
        if args.datasets == "bfrs,ccc,manifestos":
            datasets = sorted({group["dataset"] for group in manifest.get("request_groups", [])})
        if args.codebook_types == "new_format,original":
            codebook_types = sorted({group["codebook_type"] for group in manifest.get("request_groups", [])})

    if batch_related and args.backend != "openai":
        print("ERROR: batch operations require --backend openai")
        return

    batch = None

    if args.submit_batch:
        input_path, manifest_path, manifest = write_openai_batch_input(
            datasets=datasets,
            codebook_types=codebook_types,
            split="dev",
            only_wrongs_from_backend=args.only_wrongs_from_backend,
            sample_size=args.sample_size,
            sample_seed=args.sample_seed,
            extra_guidance=extra_guidance,
        )
        print(f"Prepared batch input: {input_path}")
        print(f"Prepared batch manifest: {manifest_path}")
        print(f"Batch requests queued: {manifest['request_count']}")

        if manifest["request_count"] == 0:
            print("No uncached requests found for the selected runs; skipping batch creation.")
        else:
            uploaded_file = upload_openai_batch_file(input_path)
            batch = create_openai_batch(
                uploaded_file["id"],
                description=f"codebook-eval:{','.join(datasets)}:{backend_cfg['model']}",
            )
            manifest["uploaded_file"] = uploaded_file
            manifest["batch"] = batch
            manifest["batch_id"] = batch["id"]
            save_batch_manifest(manifest_path, manifest)
            print(f"Submitted batch: {batch['id']}")
            print(f"  {summarize_batch_status(batch)}")

    batch_id = (
        args.batch_id
        or (manifest or {}).get("batch_id", "")
        or ((manifest or {}).get("batch") or {}).get("id", "")
    )

    if (args.poll_batch or args.wait_for_batch or args.ingest_batch) and not batch_id:
        print("ERROR: --batch-id or --batch-manifest is required for polling/ingesting an existing batch")
        return

    if args.poll_batch or args.wait_for_batch or args.ingest_batch:
        terminal_statuses = {"failed", "completed", "expired", "cancelled"}
        started_at = time.time()
        while True:
            batch = retrieve_openai_batch(batch_id)
            print(f"Batch {batch_id}: {summarize_batch_status(batch)}")
            if manifest_path:
                if manifest is None:
                    manifest = {"batch_id": batch_id}
                manifest["batch"] = batch
                manifest["batch_id"] = batch["id"]
                save_batch_manifest(manifest_path, manifest)

            if not args.wait_for_batch or batch.get("status") in terminal_statuses:
                break
            if args.batch_timeout and (time.time() - started_at) >= args.batch_timeout:
                print(f"Stopped waiting after {args.batch_timeout} seconds")
                break
            time.sleep(args.poll_interval)

    if args.ingest_batch:
        if batch is None:
            batch = retrieve_openai_batch(batch_id)
        output_file_id = batch.get("output_file_id")
        error_file_id = batch.get("error_file_id")

        if not output_file_id:
            print(f"ERROR: batch {batch_id} has no output_file_id yet (status={batch.get('status')})")
            return

        output_path = OPENAI_BATCH_DIR / f"{batch_id}_output.jsonl"
        download_openai_file(output_file_id, output_path)
        print(f"Downloaded batch output: {output_path}")

        if error_file_id:
            error_path = OPENAI_BATCH_DIR / f"{batch_id}_errors.jsonl"
            download_openai_file(error_file_id, error_path)
            print(f"Downloaded batch errors: {error_path}")
            if manifest_path:
                manifest["error_file_path"] = str(error_path)

        ingest_stats = ingest_batch_output(output_path, backend_tag=active_backend_tag())
        print(
            "Ingested batch output into cache: "
            f"added={ingest_stats['added']} skipped={ingest_stats['skipped']} failed={ingest_stats['failed']}"
        )
        args.evaluate_cached_only = True
        if manifest_path:
            manifest["output_file_path"] = str(output_path)
            save_batch_manifest(manifest_path, manifest)

    if batch_related and not args.ingest_batch:
        return

    all_results = []
    ablation_results = []

    # Main zero-shot experiments
    for dataset in datasets:
        for codebook_type in codebook_types:
            print(f"\n{'='*60}")
            print(f"Running: {dataset} / {codebook_type}")
            print(f"{'='*60}")
            try:
                only_indices = None
                if args.only_wrongs_from_backend:
                    only_indices = select_reference_error_indices(
                        dataset=dataset,
                        codebook_type=codebook_type,
                        reference_backend_tag=args.only_wrongs_from_backend,
                    )
                    print(f"  restricting to {len(only_indices)} wrong predictions from backend '{args.only_wrongs_from_backend}'")
                    if args.sample_size > 0 and len(only_indices) > args.sample_size:
                        rng = random.Random(args.sample_seed)
                        only_indices = sorted(rng.sample(only_indices, args.sample_size))
                        print(f"  sampled {len(only_indices)} indices with seed={args.sample_seed}")
                result = run_zero_shot(
                    dataset=dataset,
                    codebook_type=codebook_type,
                    max_workers=args.max_workers,
                    only_indices=only_indices,
                    extra_guidance=extra_guidance,
                    allow_api_calls=not args.evaluate_cached_only,
                )
                result["name"] = "Full codebook"
                all_results.append(result)
                print(f"  → F1={result['f1']:.3f}, P={result['precision']:.3f}, R={result['recall']:.3f}")
                print(f"  → Legal label rate: {result['legal_label_rate']:.2%}")
            except Exception as e:
                import traceback
                print(f"  → ERROR: {e}")
                traceback.print_exc()

            # Write partial report after each experiment completes
            if all_results:
                report = generate_report(all_results, ablation_results if ablation_results else None,
                                         backend_name=args.backend)
                output_path = Path(args.output)
                output_path.write_text(report)
                print(f"  (partial report updated: {output_path})")

    # Ablation experiments (BFRS only, new_format only — matches paper)
    if args.run_ablation:
        print(f"\n{'='*60}")
        print("Running ablation on BFRS (new_format)")
        print(f"{'='*60}")
        for config in ABLATION_CONFIGS:
            print(f"\n  Ablation: {config['name']}")
            try:
                result = run_zero_shot(
                    dataset="bfrs",
                    codebook_type="new_format",
                    excluded_sections=config["excluded"],
                    max_workers=args.max_workers,
                    extra_guidance=extra_guidance,
                    allow_api_calls=not args.evaluate_cached_only,
                )
                result["name"] = config["name"]
                ablation_results.append(result)
                print(f"  → F1={result['f1']:.3f}")
            except Exception as e:
                import traceback
                print(f"  → ERROR: {e}")
                traceback.print_exc()

            # Update report after each ablation
            if all_results:
                report = generate_report(all_results, ablation_results if ablation_results else None,
                                         backend_name=args.backend)
                output_path = Path(args.output)
                output_path.write_text(report)

    # Final report
    if not all_results and not ablation_results:
        print("No evaluation results generated.")
        return

    report = generate_report(all_results, ablation_results if ablation_results else None,
                             backend_name=args.backend)
    output_path = Path(args.output)
    output_path.write_text(report)
    print(f"\nFinal report written to {output_path}")


if __name__ == "__main__":
    main()
