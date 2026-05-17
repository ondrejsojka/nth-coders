#!/usr/bin/env python3
"""MBIC sentence-level media-bias replication via the Codex ChatGPT backend."""

from __future__ import annotations

import argparse
import json
import random
import re
import time
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from threading import Lock

import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score, recall_score
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[1]
ZIP_PATH = REPO_ROOT / "external" / "mbic" / "10547907.zip"
RESULTS_DIR = REPO_ROOT / "results" / "mbic"
load_dotenv(REPO_ROOT / ".env")

MODEL_DEFAULT = "gpt-5.4-mini"
CODEX_URL = "https://chatgpt.com/backend-api/codex/responses"
AUTH_JSON = Path.home() / ".codex" / "auth.json"
LABELS = ["Biased", "Non-biased"]
DEV_SEED = 260515
DEV_N = 100
BOOT_N = 2000
BOOT_SEED = 260515

_cache_lock = Lock()


CODEBOOK = """\
You are applying the MBIC sentence-level media-bias annotation task from
Spinde et al. (2021).

Task:
Classify a single news sentence as either Biased or Non-biased.

MBIC asks annotators to recognize media bias instances in news statements. The
sentence-level label is about whether the sentence itself is biased or impartial,
with special attention to bias by word choice and labeling. Annotators saw only
the sentence, not the full article or outlet identity, and were asked to leave
their personal preferences aside.

Use Biased when the sentence contains wording that would reasonably be perceived
as slanted rather than impartial. Typical signals include loaded or evaluative
word choice, pejorative or legitimizing labels, sarcasm, insinuation, blame or
praise embedded in the narrator's wording, selective framing that presents a
contestable interpretation as fact, or descriptive terms that push the reader
toward a political or moral judgment.

Use Non-biased when the sentence reports an event, claim, action, quote, number,
or attribution in a neutral descriptive way, even if the topic is controversial
or the people and organizations mentioned are political. A sentence can be about
abortion, immigration, elections, race, gender, Trump, guns, or climate without
being biased if the language is factual and non-loaded.

Judge only the sentence provided. Do not infer bias from the outlet, topic, or
your own agreement with the claim. Do not classify a sentence as biased merely
because it reports a controversial fact, names an ideology, or quotes someone.
"""

OUTPUT_INSTRUCTION = """\
Return exactly one line in this format:
ANSWER: Biased
or
ANSWER: Non-biased
"""


def load_labeled_dataset(include_no_agreement: bool = False) -> pd.DataFrame:
    with zipfile.ZipFile(ZIP_PATH) as zf:
        with zf.open("labeled_dataset.xlsx") as fh:
            df = pd.read_excel(fh)
    df = df.rename(columns={"Unnamed: 0": "source_index"})
    if not include_no_agreement:
        df = df[df["Label_bias"].isin(LABELS)].copy()
    df["gold_label"] = df["Label_bias"]
    return df.reset_index(drop=True)


def load_annotations() -> pd.DataFrame:
    with zipfile.ZipFile(ZIP_PATH) as zf:
        with zf.open("annotations.xlsx") as fh:
            return pd.read_excel(fh)


def load_items() -> list[dict]:
    df = load_labeled_dataset(include_no_agreement=False)
    items = []
    for i, row in df.iterrows():
        items.append(
            {
                "idx": int(i),
                "source_index": int(row["source_index"]),
                "text": str(row["sentence"]),
                "gold_label": str(row["gold_label"]),
                "topic": str(row["topic"]),
                "outlet": str(row["outlet"]),
                "type": str(row["type"]),
                "opinion_label": str(row["Label_opinion"]),
            }
        )
    return items


def make_dev_indices(path: Path, seed: int = DEV_SEED, n: int = DEV_N) -> list[int]:
    items = load_items()
    rng = random.Random(seed)
    by_label: dict[str, list[int]] = defaultdict(list)
    for item in items:
        by_label[item["gold_label"]].append(item["idx"])
    dev: list[int] = []
    for label in LABELS:
        take = n // 2
        dev.extend(rng.sample(by_label[label], take))
    while len(dev) < n:
        candidate = rng.randrange(len(items))
        if candidate not in dev:
            dev.append(candidate)
    dev = sorted(dev)
    path.write_text(json.dumps({"seed": seed, "n": n, "indices": dev}, indent=2) + "\n")
    return dev


def read_indices(path: Path) -> list[int]:
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        return [int(i) for i in data["indices"]]
    return [int(i) for i in data]


def _load_codex_auth(auth_json_path: Path = AUTH_JSON) -> dict:
    try:
        auth = json.loads(auth_json_path.read_text())
    except FileNotFoundError as exc:
        raise RuntimeError(f"Codex auth file not found: {auth_json_path}") from exc
    tokens = auth.get("tokens") or {}
    access_token = (tokens.get("access_token") or "").strip()
    if not access_token:
        raise RuntimeError(f"Codex auth file has no ChatGPT access token: {auth_json_path}")
    return {
        "access_token": access_token,
        "account_id": (tokens.get("account_id") or "").strip(),
    }


def call_codex(system_message: str, user_message: str, model: str, reasoning_effort: str = "") -> str:
    auth = _load_codex_auth()
    headers = {
        "Accept": "text/event-stream",
        "Authorization": f"Bearer {auth['access_token']}",
        "Content-Type": "application/json",
        "User-Agent": "codebookss-mbic-codex-chatgpt",
    }
    if auth["account_id"]:
        headers["ChatGPT-Account-ID"] = auth["account_id"]

    payload = {
        "model": model,
        "instructions": system_message,
        "input": [
            {
                "type": "message",
                "role": "user",
                "content": user_message,
            }
        ],
        "stream": True,
        "store": False,
    }
    if reasoning_effort:
        payload["reasoning"] = {"effort": reasoning_effort}

    text_parts: list[str] = []
    with requests.post(CODEX_URL, json=payload, headers=headers, timeout=300, stream=True) as resp:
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


def call_with_retries(system_message: str, user_message: str, model: str, reasoning_effort: str = "") -> str:
    for attempt in range(3):
        try:
            return call_codex(system_message, user_message, model, reasoning_effort)
        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "?"
            body = ""
            try:
                body = exc.response.text[:300]
            except Exception:
                pass
            print(f"  [HTTP {status} attempt {attempt + 1}/3: {body}]")
            if attempt == 0 and reasoning_effort and status in (400, 422):
                print("  [retrying without reasoning_effort; backend rejected the field]")
                return call_with_retries(system_message, user_message, model, "")
            time.sleep(30 * (attempt + 1) if status == 429 else 2**attempt)
        except requests.exceptions.Timeout:
            print(f"  [timeout attempt {attempt + 1}/3]")
            time.sleep(5)
        except Exception as exc:
            print(f"  [error attempt {attempt + 1}/3: {exc}]")
            time.sleep(2**attempt)
    return ""


def make_prompt(text: str, addendum: str = "") -> tuple[str, str]:
    system = CODEBOOK.strip()
    if addendum.strip():
        system += "\n\nCoder-training addendum:\n" + addendum.strip()
    system += "\n\n" + OUTPUT_INSTRUCTION.strip()
    user = "Classify this sentence for MBIC sentence-level media bias:\n\n" + text
    return system, user


def parse_answer(raw: str) -> str | None:
    if not raw:
        return None
    text = raw.strip()
    match = re.search(r"ANSWER:\s*([^\n\r]+)", text, re.IGNORECASE)
    if match:
        text = match.group(1).strip()
    low = text.lower()
    if re.search(r"\bnon[- ]?biased\b", low) or "not biased" in low or "impartial" in low:
        if "biased" in low and not re.search(r"\bnon[- ]?biased\b", low) and "not biased" not in low:
            return None
        return "Non-biased"
    if re.search(r"\bbiased\b", low):
        return "Biased"
    return None


def cache_path(model_tag: str, tag: str) -> Path:
    return RESULTS_DIR / f"cache_codex_chatgpt_mbic_{model_tag}_{tag}.jsonl"


def load_cache(path: Path) -> dict[int, str]:
    rows: dict[int, str] = {}
    if not path.exists():
        return rows
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        rows[int(rec["idx"])] = rec["raw_answer"]
    return rows


def append_cache(path: Path, idx: int, raw_answer: str) -> None:
    with _cache_lock:
        with path.open("a") as fh:
            fh.write(json.dumps({"idx": int(idx), "raw_answer": raw_answer}) + "\n")


def bootstrap_kappa(gold: list[str], pred: list[str], n_boot: int = BOOT_N, seed: int = BOOT_SEED) -> list[float]:
    rng = np.random.default_rng(seed)
    gold_arr = np.asarray(gold)
    pred_arr = np.asarray(pred)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(gold_arr), size=len(gold_arr))
        try:
            val = cohen_kappa_score(gold_arr[idx], pred_arr[idx])
        except Exception:
            continue
        if not np.isnan(val):
            vals.append(float(val))
    if not vals:
        return [float("nan"), float("nan")]
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return [float(lo), float(hi)]


def score_predictions(items: list[dict], indices: list[int], raw_answers: dict[int, str]) -> dict:
    gold: list[str] = []
    pred: list[str] = []
    used_indices: list[int] = []
    for idx in indices:
        raw = raw_answers.get(idx, "")
        parsed = parse_answer(raw) or "UNPARSED"
        gold.append(items[idx]["gold_label"])
        pred.append(parsed)
        used_indices.append(idx)

    conf = Counter()
    examples: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for idx, g, p in zip(used_indices, gold, pred):
        if g == p:
            continue
        conf[(g, p)] += 1
        if len(examples[(g, p)]) < 5:
            examples[(g, p)].append(
                {
                    "idx": idx,
                    "text": items[idx]["text"],
                    "topic": items[idx]["topic"],
                    "outlet": items[idx]["outlet"],
                    "raw_answer": raw_answers.get(idx, ""),
                }
            )

    support = Counter(gold)
    recall_rows = []
    for label in LABELS:
        g_bin = [1 if g == label else 0 for g in gold]
        p_bin = [1 if p == label else 0 for p in pred]
        recall_rows.append([label, float(recall_score(g_bin, p_bin, zero_division=0)), int(support[label])])

    return {
        "n": len(gold),
        "kappa": float(cohen_kappa_score(gold, pred)),
        "kappa_ci": bootstrap_kappa(gold, pred),
        "accuracy": float(accuracy_score(gold, pred)),
        "macro_f1": float(f1_score(gold, pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(gold, pred, average="weighted", zero_division=0)),
        "legal_rate": float(sum(1 for p in pred if p != "UNPARSED") / len(pred)),
        "support": dict(support),
        "pred_distribution": dict(Counter(pred)),
        "recall": recall_rows,
        "top_confusions": [
            {
                "gold": g,
                "pred": p,
                "count": int(n),
                "examples": examples[(g, p)],
            }
            for (g, p), n in conf.most_common(10)
        ],
    }


def run(
    tag: str,
    model: str,
    model_tag: str,
    addendum_file: Path | None,
    indices: list[int] | None,
    exclude_indices: list[int] | None,
    reasoning_effort: str = "",
) -> dict:
    items = load_items()
    if indices is None:
        eval_indices = list(range(len(items)))
    else:
        eval_indices = sorted({i for i in indices if 0 <= i < len(items)})
    if exclude_indices:
        blocked = set(exclude_indices)
        eval_indices = [i for i in eval_indices if i not in blocked]

    addendum = addendum_file.read_text().strip() if addendum_file else ""
    cpath = cache_path(model_tag, tag)
    cache = load_cache(cpath)
    raw_answers = {idx: cache[idx] for idx in eval_indices if idx in cache}
    to_process = [idx for idx in eval_indices if idx not in raw_answers]

    print(f"mbic/{tag}: {len(eval_indices)} eval, {len(to_process)} to process, {len(raw_answers)} cached")
    if to_process:
        pbar = tqdm(total=len(to_process), desc=f"mbic/{tag}")
        start = time.time()
        for done, idx in enumerate(to_process, start=1):
            system, user = make_prompt(items[idx]["text"], addendum)
            raw = call_with_retries(system, user, model, reasoning_effort=reasoning_effort)
            raw_answers[idx] = raw
            append_cache(cpath, idx, raw)
            pbar.update(1)
            if done % 10 == 0:
                elapsed = time.time() - start
                rate = done / elapsed * 3600 if elapsed else 0
                remaining = (len(to_process) - done) / (rate / 3600) if rate else 0
                print(f"  [{done}/{len(to_process)}] rate={rate:.0f}/hr ETA={remaining/60:.0f}min")
        pbar.close()

    result = score_predictions(items, eval_indices, raw_answers)
    result.update(
        {
            "tag": tag,
            "model": model,
            "model_tag": model_tag,
            "backend": "codex_chatgpt",
            "backend_url": CODEX_URL,
            "reasoning_effort": reasoning_effort,
            "cache_path": str(cpath),
            "addendum_file": str(addendum_file) if addendum_file else "",
            "indices": eval_indices,
        }
    )
    return result


def fleiss_kappa_from_annotations() -> dict:
    ann = load_annotations()
    counts = ann.groupby(["text", "label"]).size().unstack(fill_value=0)
    for label in LABELS:
        if label not in counts:
            counts[label] = 0
    arr = counts[LABELS].to_numpy()
    n_i = arr.sum(axis=1)
    p_j = arr.sum(axis=0) / n_i.sum()
    p_i = (arr * (arr - 1)).sum(axis=1) / (n_i * (n_i - 1))
    p_bar = p_i.mean()
    p_e = float((p_j**2).sum())
    kappa = float((p_bar - p_e) / (1 - p_e))
    return {
        "n_sentences": int(len(arr)),
        "annotation_count_distribution": {str(int(k)): int(v) for k, v in Counter(n_i).items()},
        "label_prevalence": {label: float(p_j[i]) for i, label in enumerate(LABELS)},
        "fleiss_kappa_variable_n": kappa,
        "mean_observed_agreement": float(p_bar),
        "chance_agreement": p_e,
    }


def write_note(path: Path, results_json: Path, title: str) -> None:
    data = json.loads(results_json.read_text())
    lines = [f"# {title}", ""]
    lines.append(f"Date: {time.strftime('%Y-%m-%d')}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    for name, r in data["results"].items():
        lo, hi = r["kappa_ci"]
        lines.append(
            f"- {name}: N={r['n']}, κ={r['kappa']:.3f} [{lo:.3f}, {hi:.3f}], "
            f"accuracy={r['accuracy']*100:.1f}%, legal={r['legal_rate']*100:.1f}%."
        )
    if "human_benchmark" in data:
        hb = data["human_benchmark"]
        lines.append(f"- Recomputed MBIC sentence-level Fleiss κ: {hb['fleiss_kappa_variable_n']:.3f}.")
    lines.append("")
    lines.append("## Error Structure")
    for name, r in data["results"].items():
        lines.append("")
        lines.append(f"### {name}")
        lines.append("")
        lines.append(f"Gold distribution: `{r['support']}`")
        lines.append(f"Predicted distribution: `{r['pred_distribution']}`")
        lines.append("")
        lines.append("Dominant confusions:")
        for row in r["top_confusions"]:
            lines.append(f"- `{row['gold']}` -> `{row['pred']}`: {row['count']}")
            for ex in row["examples"][:2]:
                text = ex["text"].replace("\n", " ")
                if len(text) > 220:
                    text = text[:217] + "..."
                lines.append(f"  - idx {ex['idx']} ({ex['topic']}, {ex['outlet']}): {text}")
    lines.append("")
    lines.append("## Artifacts")
    lines.append("")
    lines.append(f"- Machine-readable scores: `{results_json}`")
    for name, r in data["results"].items():
        lines.append(f"- {name} cache: `{r['cache_path']}`")
        if r.get("addendum_file"):
            lines.append(f"- {name} addendum: `{r['addendum_file']}`")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="dev_v0")
    parser.add_argument("--model", default=MODEL_DEFAULT)
    parser.add_argument("--model-tag", default="")
    parser.add_argument("--reasoning-effort", default="")
    parser.add_argument("--addendum-file", default="")
    parser.add_argument("--indices-json", default="")
    parser.add_argument("--exclude-indices-json", default="")
    parser.add_argument("--make-dev-indices", action="store_true")
    parser.add_argument("--score-human", action="store_true")
    parser.add_argument("--output-json", default="")
    parser.add_argument("--note-output", default="")
    args = parser.parse_args()

    dev_path = ROOT / "mbic_dev100_indices.json"
    if args.make_dev_indices:
        indices = make_dev_indices(dev_path)
        print(f"Wrote {dev_path} with {len(indices)} indices")
        return

    if args.score_human:
        print(json.dumps(fleiss_kappa_from_annotations(), indent=2))
        return

    model_tag = args.model_tag or re.sub(r"[^a-zA-Z0-9]+", "_", args.model).strip("_").lower()
    indices = read_indices(Path(args.indices_json)) if args.indices_json else None
    exclude = read_indices(Path(args.exclude_indices_json)) if args.exclude_indices_json else None
    addendum_file = Path(args.addendum_file) if args.addendum_file else None
    result = run(
        tag=args.tag,
        model=args.model,
        model_tag=model_tag,
        addendum_file=addendum_file,
        indices=indices,
        exclude_indices=exclude,
        reasoning_effort=args.reasoning_effort,
    )
    lo, hi = result["kappa_ci"]
    print(
        f"MBIC {args.tag}: N={result['n']} kappa={result['kappa']:.3f} "
        f"[{lo:.3f}, {hi:.3f}] acc={result['accuracy']*100:.1f}% "
        f"legal={result['legal_rate']*100:.1f}%"
    )
    for row in result["top_confusions"][:5]:
        print(f"  {row['gold']} -> {row['pred']}: {row['count']}")

    if args.output_json:
        out_path = Path(args.output_json)
        payload = {
            "results": {args.tag: result},
            "human_benchmark": fleiss_kappa_from_annotations(),
            "config": {
                "dev_seed": DEV_SEED,
                "dev_n": DEV_N,
                "bootstrap_resamples": BOOT_N,
                "zip_path": str(ZIP_PATH),
            },
        }
        out_path.write_text(json.dumps(payload, indent=2) + "\n")
        print(f"Wrote {out_path}")
        if args.note_output:
            write_note(Path(args.note_output), out_path, "MBIC Codex Replication Research Note")
            print(f"Wrote {args.note_output}")


if __name__ == "__main__":
    main()
