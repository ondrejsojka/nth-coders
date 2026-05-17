#!/usr/bin/env python3
"""
Reproduction of Müller & Proksch (2024) "Nostalgia in European Party Politics"
(British Journal of Political Science).

Two tasks:
  - nostalgia_binary: is the sentence nostalgic? {nostalgic, not nostalgic}
  - nostalgia_subclass: on gold-nostalgic items, classify as
                        {cultural, economic, both, neither}

Gold comes from `data_coded_round_3.csv` (1,200 sentences, 4 coders each,
from the main replication package), normalised and majority-aggregated using
the rule encoded in M&P's `04_analysis_si_section_c.R:108`
(`nostalgic = (n_coders_marking_nostalgic >= 3)`). Sub-class gold is the
majority vote across the coders who provided a sub-label on gold-nostalgic
items (ties excluded from the sub-class eval).

Codebook: M&P's SI §C.1 "Instructions for Coding of Nostalgic Rhetoric",
mirrored verbatim in `mullerproksch_codebook_c1.txt`.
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
from sklearn.metrics import classification_report, accuracy_score
from tqdm import tqdm
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

# ── Paths ─────────────────────────────────────────────────────────────────────
DATAVERSE = ROOT / "external" / "mullerproksch2024_dataverse"
ROUND3_CSV = DATAVERSE / "data_coded_round_3.csv"
CODEBOOK_PATH = ROOT / "guidance" / "mullerproksch_codebook_c1.txt"
RESULTS_DIR = ROOT / "results" / "mullerproksch"
RESULTS_DIR.mkdir(exist_ok=True)

# ── Backend configuration ────────────────────────────────────────────────────

BACKENDS = {
    "openrouter_olmo": {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "model": "allenai/olmo-3.1-32b-instruct",
        "api_key_env": "OPENROUTER_API_KEY",
        "max_tokens": 32768,
        "temperature": 0.2,
        "top_p": 0.95,
        "timeout": 300,
    },
    "openai_gpt54mini": {
        "url": "https://api.openai.com/v1/chat/completions",
        "model": "gpt-5.4-mini-2026-03-17",
        "api_key_env": "OPENAI_API_KEY",
        "max_tokens": 2048,
        "use_max_completion_tokens": True,  # newer OpenAI models require this name
        "temperature": 0.2,
        "timeout": 300,
    },
    "codex_chatgpt": {
        "url": "https://chatgpt.com/backend-api/codex/responses",
        "model": "gpt-5.5",
        "auth_json": str(Path.home() / ".codex" / "auth.json"),
        "max_tokens": 2048,
        "timeout": 300,
        "stream": True,
        "store": False,
    },
}

_active_backend = None


def get_backend():
    return _active_backend


def _load_codex_chatgpt_auth(auth_json_path: str) -> dict:
    """Load Codex CLI ChatGPT auth without printing token material."""
    path = Path(auth_json_path).expanduser()
    try:
        auth = json.loads(path.read_text())
    except FileNotFoundError:
        raise RuntimeError(f"Codex auth file not found: {path}")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Codex auth file is not valid JSON: {path}") from exc
    tokens = auth.get("tokens") or {}
    access_token = (tokens.get("access_token") or "").strip()
    if not access_token:
        raise RuntimeError(
            f"Codex auth file has no ChatGPT access token: {path}. "
            "Run `codex login` with ChatGPT auth first."
        )
    return {
        "access_token": access_token,
        "account_id": (tokens.get("account_id") or "").strip(),
    }


def _call_codex_chatgpt(system_message: str, user_message: str) -> str:
    """Call Codex's ChatGPT-plan Responses backend and return output text."""
    backend = get_backend()
    auth = _load_codex_chatgpt_auth(backend["auth_json"])
    headers = {
        "Accept": "text/event-stream",
        "Authorization": f"Bearer {auth['access_token']}",
        "Content-Type": "application/json",
        "User-Agent": "codebookss-mullerproksch-codex-chatgpt",
    }
    if auth["account_id"]:
        headers["ChatGPT-Account-ID"] = auth["account_id"]
    payload = {
        "model": backend["model"],
        "instructions": system_message,
        "input": [
            {"type": "message", "role": "user", "content": user_message},
        ],
        "stream": True,
        "store": False,
    }
    if backend.get("reasoning_effort"):
        payload["reasoning"] = {"effort": backend["reasoning_effort"]}
    text_parts = []
    with requests.post(
        backend["url"], json=payload, headers=headers,
        timeout=backend["timeout"], stream=True,
    ) as resp:
        resp.raise_for_status()
        for raw_line in resp.iter_lines():
            if not raw_line:
                continue
            line = raw_line.decode("utf-8", errors="replace")
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            try:
                event = json.loads(data)
            except json.JSONDecodeError:
                continue
            event_type = event.get("type")
            if event_type == "response.output_text.delta":
                text_parts.append(event.get("delta", ""))
            elif event_type == "response.output_text.done" and not text_parts:
                text_parts.append(event.get("text", ""))
            elif event_type == "response.completed":
                break
    return "".join(text_parts)


# ── Data loading ─────────────────────────────────────────────────────────────

SUBCLASS_CANON = {"cultural": "CULTURAL", "economic": "ECONOMIC", "both": "BOTH", "neither": "NEITHER"}


def _norm_subclass(x):
    if pd.isna(x):
        return None
    s = str(x).strip().lower()
    if s.startswith("cult"):
        return "CULTURAL"
    if s.startswith("eco"):
        return "ECONOMIC"
    if s == "both":
        return "BOTH"
    if s == "neither":
        return "NEITHER"
    return None


def load_round3():
    """Load the 1,200-item 4-coder dataset and derive gold labels."""
    df = pd.read_csv(ROUND3_CSV)
    coder_cols = [
        "nostalgic_coder01", "nostalgic_coder02",
        "nostalgic_coder03", "nostalgic_coder04",
    ]
    df["n_nostalgic_coders"] = df[coder_cols].sum(axis=1).astype(int)
    df["gold_binary"] = (df["n_nostalgic_coders"] >= 3).astype(int)

    sub_cols = [
        "cultural_economic_nostalgia_coder01", "cultural_economic_nostalgia_coder02",
        "cultural_economic_nostalgia_coder03", "cultural_economic_nostalgia_coder04",
    ]
    for c in sub_cols:
        df[c + "_norm"] = df[c].apply(_norm_subclass)

    def _subclass_gold(row):
        vals = [row[c + "_norm"] for c in sub_cols]
        vals = [v for v in vals if v is not None]
        if not vals:
            return None
        c = Counter(vals).most_common()
        if len(c) > 1 and c[0][1] == c[1][1]:
            return None  # tie, excluded
        return c[0][0]

    df["gold_subclass"] = df.apply(_subclass_gold, axis=1)
    # Sub-class gold is only defined on gold_binary == 1 items (but still mark ties as None)
    df.loc[df["gold_binary"] == 0, "gold_subclass"] = None
    return df


def load_task_data(task_name: str):
    """Return list of dicts with 'text', 'gold_label', 'doc_id', 'orig_index'."""
    df = load_round3()
    items = []
    if task_name == "nostalgia_binary":
        for i, row in df.iterrows():
            items.append({
                "orig_index": int(i),
                "doc_id": row["doc_id"],
                "text": row["text"],
                "gold_label": "nostalgic" if row["gold_binary"] == 1 else "not nostalgic",
            })
    elif task_name == "nostalgia_subclass":
        # Only gold-nostalgic items that have a non-tie gold sub-class
        for i, row in df.iterrows():
            if row["gold_binary"] == 1 and pd.notna(row["gold_subclass"]):
                items.append({
                    "orig_index": int(i),
                    "doc_id": row["doc_id"],
                    "text": row["text"],
                    "gold_label": row["gold_subclass"],
                })
    else:
        raise ValueError(f"Unknown task: {task_name}")
    return items


# ── Tuning sample (frozen) ───────────────────────────────────────────────────

TUNING_SEED = 42


def freeze_tuning_indices(task_name: str, n_per_class: int = 20):
    """Return a frozen, stratified list of orig_indices to use for prompt tuning.

    Design choice: one unified tuning pool drawn from the binary task (20
    gold-nostalgic + 20 gold-not-nostalgic, stratified, seeded). The sub-class
    task inherits the same pool — its tuning items are the nostalgic subset
    that also have a non-tie sub-gold. This keeps the overall tuning footprint
    to ~40 items and prevents any item from appearing in the sub-class eval
    if it was seen during binary-task prompt iteration.
    """
    # Always build the binary-side 40-item pool first.
    bin_items = load_task_data("nostalgia_binary")
    by_class = {}
    for it in bin_items:
        by_class.setdefault(it["gold_label"], []).append(it["orig_index"])
    rng = random.Random(TUNING_SEED)
    sampled = set()
    for lbl in sorted(by_class):
        cand = sorted(by_class[lbl])
        k = min(n_per_class, len(cand))
        sampled.update(rng.sample(cand, k))

    if task_name == "nostalgia_binary":
        return sorted(sampled)
    if task_name == "nostalgia_subclass":
        sub_items = {it["orig_index"] for it in load_task_data("nostalgia_subclass")}
        return sorted(sampled & sub_items)
    raise ValueError(task_name)


# ── Codebook / prompt construction ───────────────────────────────────────────

CODEBOOK_TEXT = CODEBOOK_PATH.read_text()

BINARY_OUTPUT_INSTRUCTIONS = """\
OUTPUT FORMAT
After weighing the evidence, output one line containing exactly:
ANSWER: nostalgic
or
ANSWER: not nostalgic
Do not output anything else on that line.
"""

SUBCLASS_OUTPUT_INSTRUCTIONS = """\
The sentence below has already been identified as nostalgic. Your task is to
classify which subtype of nostalgia applies.

OUTPUT FORMAT
Output one line containing exactly one of:
ANSWER: cultural
ANSWER: economic
ANSWER: both
ANSWER: neither

Use:
- cultural: only cultural aspects (e.g. religion, language, heritage, way of life, traditions)
- economic: only economic aspects (growth, public services, welfare, unemployment, pensions, industrial relations)
- both: references to both cultural and economic aspects
- neither: nostalgic but about neither cultural nor economic aspects (e.g. historical pride about national character without either content)
"""


def make_prompt(task_name: str, text: str, extra_guidance: str = None):
    """Return (system_message, user_message)."""
    system_message = CODEBOOK_TEXT.strip()
    if extra_guidance:
        system_message += "\n\n" + extra_guidance.strip()

    if task_name == "nostalgia_binary":
        system_message += "\n\n" + BINARY_OUTPUT_INSTRUCTIONS
        user_message = (
            f"Sentence:\n{text}\n\n"
            "Is this sentence nostalgic? Follow the definition and examples "
            "in the instructions."
        )
    elif task_name == "nostalgia_subclass":
        system_message += "\n\n" + SUBCLASS_OUTPUT_INSTRUCTIONS
        user_message = (
            f"Sentence (already identified as nostalgic):\n{text}\n\n"
            "Classify the subtype."
        )
    else:
        raise ValueError(f"Unknown task: {task_name}")

    return system_message, user_message


# ── LLM API calling ──────────────────────────────────────────────────────────

def call_llm(system_message: str, user_message: str) -> str:
    backend = get_backend()
    if backend.get("type") == "codex_chatgpt":
        for attempt in range(3):
            try:
                return _call_codex_chatgpt(system_message, user_message)
            except requests.exceptions.Timeout:
                if attempt < 2:
                    time.sleep(5)
                else:
                    return ""
            except requests.exceptions.HTTPError as e:
                status = e.response.status_code if e.response is not None else "?"
                body = ""
                try:
                    body = e.response.text[:300]
                except Exception:
                    pass
                print(f"  [HTTP {status} attempt {attempt+1}/3: {body}]")
                if status == 429:
                    time.sleep(30 * (attempt + 1))
                elif attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    return ""
            except Exception as e:
                print(f"  [error attempt {attempt+1}/3: {e}]")
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    return ""

    headers = {"Content-Type": "application/json"}
    api_key = backend.get("api_key")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": backend["model"],
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
        "temperature": backend.get("temperature", 0.2),
    }
    if backend.get("use_max_completion_tokens"):
        payload["max_completion_tokens"] = backend["max_tokens"]
    else:
        payload["max_tokens"] = backend["max_tokens"]
    if "top_p" in backend:
        payload["top_p"] = backend["top_p"]

    timeout = backend["timeout"]

    for attempt in range(3):
        try:
            resp = requests.post(backend["url"], json=payload, headers=headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            content = msg.get("content", "") or ""
            if not content:
                content = msg.get("reasoning", "") or msg.get("reasoning_content", "") or ""
            return content
        except requests.exceptions.Timeout:
            if attempt < 2:
                time.sleep(5)
            else:
                return ""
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
            elif status == 400 and 'max_tokens' in body.lower():
                # some providers complain about max_tokens field name
                return ""
            elif attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return ""
        except Exception as e:
            print(f"  [error attempt {attempt+1}/3: {e}]")
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                return ""


# ── Answer parsing ───────────────────────────────────────────────────────────

BINARY_LABELS = {"nostalgic", "not nostalgic"}
SUBCLASS_LABELS = {"CULTURAL", "ECONOMIC", "BOTH", "NEITHER"}


def parse_answer(raw: str, task_name: str):
    if not raw:
        return None
    raw_clean = raw.strip()
    m = re.search(r"ANSWER:\s*(.+)", raw_clean, re.IGNORECASE)
    if m:
        raw_clean = m.group(1).strip()
    low = raw_clean.lower()

    if task_name == "nostalgia_binary":
        # order matters: 'not nostalgic' must be checked first
        if "not nostalgic" in low or re.search(r"\bnot\s+nostalg", low):
            return "not nostalgic"
        if "nostalgic" in low:
            return "nostalgic"
        # fallback: look for yes/no
        if re.search(r"\bno\b", low) and "nostalgic" in low:
            return "not nostalgic"
        if re.search(r"\byes\b", low) and "nostalgic" in low:
            return "nostalgic"
        return None
    elif task_name == "nostalgia_subclass":
        # look for keywords; prefer last ANSWER mention
        # order matters: 'both' before 'cultural'/'economic' when mentioned explicitly
        matches = []
        for lbl in ["cultural", "economic", "both", "neither"]:
            pos = low.rfind(lbl)
            if pos >= 0:
                matches.append((pos, lbl))
        if not matches:
            return None
        # the *last* label-word in the answer token is most likely the answer
        matches.sort()
        return matches[-1][1].upper()
    return None


# ── Cache management ─────────────────────────────────────────────────────────

_cache_lock = Lock()


def _cache_path(task_name: str, tag: str) -> Path:
    backend = get_backend()
    backend_tag = backend.get("tag", "default")
    return RESULTS_DIR / f"cache_{backend_tag}_{task_name}_{tag}.jsonl"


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


def _append_cache(path: Path, idx: int, raw_answer: str):
    with _cache_lock:
        rec = {"idx": idx, "raw_answer": raw_answer}
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")


# ── Run a task ───────────────────────────────────────────────────────────────

def run_task(task_name: str, tag: str = "base", max_workers: int = 4,
             only_orig_indices: set = None, extra_guidance: str = None):
    items = load_task_data(task_name)
    if only_orig_indices is not None:
        items = [it for it in items if it["orig_index"] in only_orig_indices]

    cache_file = _cache_path(task_name, tag)
    cache = _load_cache(cache_file)

    # Build messages by orig_index
    message_pairs = {}
    for it in items:
        message_pairs[it["orig_index"]] = make_prompt(task_name, it["text"], extra_guidance)

    raw_answers = {i: cache[i] for i in message_pairs if i in cache}
    to_process = [i for i in message_pairs if i not in raw_answers]
    print(f"  {task_name}/{tag}: {len(items)} items, {len(to_process)} to process, {len(raw_answers)} cached")

    if to_process:
        pbar = tqdm(total=len(to_process), desc=f"{task_name}/{tag}")
        start_time = time.time()
        completed = [0]

        def _process(idx):
            sys_msg, usr_msg = message_pairs[idx]
            t0 = time.time()
            content = call_llm(sys_msg, usr_msg)
            return idx, content, time.time() - t0

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(_process, i): i for i in to_process}
            for future in as_completed(futures):
                idx, content, call_time = future.result()
                raw_answers[idx] = content
                _append_cache(cache_file, idx, content)
                completed[0] += 1
                pbar.update(1)
                if completed[0] % 20 == 0:
                    elapsed = time.time() - start_time
                    rate = completed[0] / elapsed * 3600
                    remaining = (len(to_process) - completed[0]) / (rate / 3600) if rate > 0 else 0
                    print(f"  [{completed[0]}/{len(to_process)}] last={call_time:.1f}s, rate={rate:.0f}/hr, ETA={remaining/60:.1f}min")
        pbar.close()

    # Parse and evaluate on in-scope items
    gold = [it["gold_label"] for it in items]
    raw_list = [raw_answers.get(it["orig_index"], "") for it in items]
    parsed_raw = [parse_answer(r, task_name) for r in raw_list]

    # Normalise parsed labels to match gold alphabet
    def _canon(p):
        if p is None:
            return "UNPARSED"
        if task_name == "nostalgia_binary":
            return p  # already 'nostalgic' / 'not nostalgic'
        return p  # UPPERCASE for subclass
    parsed = [_canon(p) for p in parsed_raw]

    legal_rate = sum(1 for p in parsed_raw if p is not None) / max(1, len(parsed_raw))
    acc = accuracy_score(gold, parsed)
    report = classification_report(gold, parsed, zero_division=0)

    return {
        "task": task_name,
        "tag": tag,
        "n_total": len(items),
        "legal_label_rate": legal_rate,
        "accuracy": acc,
        "classification_report": report,
        "pred_distribution": dict(Counter(parsed)),
        "true_distribution": dict(Counter(gold)),
        "raw_answers": raw_list,
        "parsed_answers": parsed,
        "true_labels": gold,
        "orig_indices": [it["orig_index"] for it in items],
        "extra_guidance": extra_guidance,
    }


# ── CLI ──────────────────────────────────────────────────────────────────────

ALL_TASKS = ["nostalgia_binary", "nostalgia_subclass"]


def main():
    global _active_backend

    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default=",".join(ALL_TASKS))
    parser.add_argument("--backend", default="openrouter_olmo", choices=list(BACKENDS.keys()))
    parser.add_argument("--tag", default="base")
    parser.add_argument("--max-workers", type=int, default=6)
    parser.add_argument("--tuning-only", action="store_true",
                        help="Run only the frozen 40-item tuning sample")
    parser.add_argument("--holdout-only", action="store_true",
                        help="Run only the held-out eval (full set minus tuning sample)")
    parser.add_argument("--extra-guidance-file", default="")
    parser.add_argument("--temperature", type=float, default=None)
    parser.add_argument("--max-tokens", type=int, default=0)
    parser.add_argument("--reasoning-effort", default=None,
                        help="codex_chatgpt only: one of none/low/medium/high/xhigh")
    args = parser.parse_args()

    backend_cfg = dict(BACKENDS[args.backend])
    backend_cfg["tag"] = args.backend
    backend_cfg["type"] = args.backend
    if "api_key_env" in backend_cfg:
        key = os.environ.get(backend_cfg["api_key_env"], "")
        if not key:
            print(f"ERROR: {backend_cfg['api_key_env']} not set")
            return
        backend_cfg["api_key"] = key
    if args.temperature is not None:
        backend_cfg["temperature"] = args.temperature
    if args.max_tokens > 0:
        backend_cfg["max_tokens"] = args.max_tokens
    if args.reasoning_effort:
        backend_cfg["reasoning_effort"] = args.reasoning_effort
    if args.backend == "codex_chatgpt" and args.max_workers == parser.get_default("max_workers"):
        args.max_workers = 1
        print("Using max_workers=1 for codex_chatgpt backend")
    _active_backend = backend_cfg

    print(f"Backend: {args.backend} model={backend_cfg['model']} t={backend_cfg.get('temperature')}")

    extra = Path(args.extra_guidance_file).read_text().strip() if args.extra_guidance_file else None

    for task in args.tasks.split(","):
        task = task.strip()
        tuning_set = set(freeze_tuning_indices(task, n_per_class=20))
        if args.tuning_only and args.holdout_only:
            indices = None  # full set
        elif args.tuning_only:
            indices = tuning_set
        elif args.holdout_only:
            all_items = load_task_data(task)
            indices = {it["orig_index"] for it in all_items if it["orig_index"] not in tuning_set}
        else:
            indices = None

        print(f"\n{'='*60}\nTask: {task} (indices={'all' if indices is None else len(indices)})\n{'='*60}")
        result = run_task(task, tag=args.tag, max_workers=args.max_workers,
                          only_orig_indices=indices, extra_guidance=extra)
        print(f"  → acc={result['accuracy']*100:.1f}%, legal={result['legal_label_rate']*100:.1f}%")
        print(f"  pred dist: {result['pred_distribution']}")


if __name__ == "__main__":
    main()
