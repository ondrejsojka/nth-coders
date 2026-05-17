#!/usr/bin/env python3
"""
Probe OLMo 3 training-data exposure for local eval datasets using the public
infini-gram API indexes.

This avoids downloading large training shards. It generates a few exact text
windows per evaluation item, issues `count` queries against a chosen OLMo index,
and optionally retrieves matching documents with `find` + `get_doc_by_rank`.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[1]
TRAIN_DEV_TEST_DIR = ROOT / "dataverse_files" / "data" / "train_dev_test"
RAW_CCC_PATH = ROOT / "dataverse_files" / "data" / "raw_data" / "CCC" / "ccc_text_merged.jsonl"
API_URL = "https://api.infini-gram.io/"
DEFAULT_INDEX = "v4_olmo-3-32b-think_olmo2"


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def maybe_str(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and math.isnan(value):
        return ""
    return str(value)


def split_sentences(text: str) -> list[str]:
    text = normalize_ws(text)
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+|\s*\n+\s*", text)
    return [p.strip() for p in parts if p.strip()]


def candidate_windows(text: str, window_sizes: Iterable[int], limit: int) -> list[str]:
    text = normalize_ws(text)
    if not text:
        return []

    candidates: list[str] = []
    seen: set[str] = set()

    def add(snippet: str) -> None:
        snippet = normalize_ws(snippet)
        if snippet and snippet not in seen:
            seen.add(snippet)
            candidates.append(snippet)

    for sent in split_sentences(text):
        words = sent.split()
        if 8 <= len(words) <= 35:
            add(sent)

    words = text.split()
    for size in window_sizes:
        if len(words) < size:
            continue
        step = max(1, size // 2)
        for start in range(0, len(words) - size + 1, step):
            add(" ".join(words[start : start + size]))

    def score(snippet: str) -> tuple[float, int]:
        words = snippet.split()
        uniq = len({w.lower() for w in words})
        properish = sum(1 for w in words if any(ch.isupper() for ch in w[1:]))
        digits = sum(ch.isdigit() for ch in snippet)
        punct = sum(ch in ",;:-()[]\"'" for ch in snippet)
        return (
            uniq / max(1, len(words)) + 0.08 * properish + 0.03 * digits + 0.01 * punct,
            len(snippet),
        )

    ranked = sorted(candidates, key=score, reverse=True)
    return ranked[:limit]


def load_eval_rows(dataset: str, split: str, limit: int | None) -> pd.DataFrame:
    df = pd.read_csv(TRAIN_DEV_TEST_DIR / f"{dataset}_{split}.csv")
    if limit is not None:
        df = df.head(limit).copy()
    return df


def load_ccc_raw_by_text() -> dict[str, dict]:
    raw: dict[str, dict] = {}
    with RAW_CCC_PATH.open() as f:
        for line in f:
            obj = json.loads(line)
            raw[obj["text"]] = obj
    return raw


def build_probe_texts(dataset: str, row: pd.Series, ccc_raw_by_text: dict[str, dict] | None) -> list[str]:
    text = maybe_str(row.get("text"))
    context = maybe_str(row.get("context"))
    texts: list[str] = []
    if dataset == "manifestos":
        if context:
            texts.append(f"{context} {text}")
        texts.append(text)
    elif dataset == "ccc":
        texts.append(text)
        if ccc_raw_by_text is not None:
            raw = ccc_raw_by_text.get(text)
            if raw:
                for key in ("source_1", "source_2", "source_3"):
                    url = maybe_str(raw.get(key))
                    if url:
                        texts.append(url)
    else:
        texts.append(text)
        if context:
            texts.append(f"{context} {text}")
    return [normalize_ws(t) for t in texts if normalize_ws(t)]


def compact_row_fields(row: pd.Series) -> dict[str, str]:
    fields: dict[str, str] = {}
    for key in row.index.tolist():
        value = maybe_str(row.get(key))
        if value:
            fields[key] = normalize_ws(value)
    return fields


def csv_row_serializations(fields: dict[str, str]) -> list[str]:
    if not fields:
        return []
    outputs: list[str] = []

    def write_row(values: list[str], quoting: int) -> str:
        buf = io.StringIO()
        writer = csv.writer(buf, quoting=quoting, lineterminator="")
        writer.writerow(values)
        return buf.getvalue()

    keys = list(fields.keys())
    vals = [fields[k] for k in keys]
    outputs.append(write_row(keys, csv.QUOTE_MINIMAL))
    outputs.append(write_row(vals, csv.QUOTE_MINIMAL))
    outputs.append(write_row(keys, csv.QUOTE_ALL))
    outputs.append(write_row(vals, csv.QUOTE_ALL))
    outputs.append(write_row(keys, csv.QUOTE_MINIMAL) + "\n" + write_row(vals, csv.QUOTE_MINIMAL))
    outputs.append(write_row(keys, csv.QUOTE_ALL) + "\n" + write_row(vals, csv.QUOTE_ALL))
    return outputs


def json_row_serializations(fields: dict[str, str]) -> list[str]:
    if not fields:
        return []
    compact = json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
    spaced = json.dumps(fields, ensure_ascii=False)
    return [compact, spaced]


def natural_row_serializations(fields: dict[str, str]) -> list[str]:
    if not fields:
        return []
    outputs: list[str] = []
    label = fields.get("label", "")
    text = fields.get("text", "")
    context = fields.get("context", "")
    meta = fields.get("meta", "")
    if text and label:
        outputs.append(f"text: {text} label: {label}")
        outputs.append(f"label: {label} text: {text}")
        outputs.append(f"Document: {text}\nLabel: {label}")
        outputs.append(f"Tweet: {text}\nLabel: {label}")
    if text and label and context:
        outputs.append(f"context: {context} text: {text} label: {label}")
    if text and label and meta:
        outputs.append(f"meta: {meta} text: {text} label: {label}")
    return outputs


def build_labeled_probe_queries(
    dataset: str,
    row: pd.Series,
    ccc_raw_by_text: dict[str, dict] | None,
    limit: int | None = None,
) -> list[str]:
    fields = compact_row_fields(row)
    label = fields.get("label", "")
    if not label:
        return []

    candidates: list[str] = []
    seen: set[str] = set()

    def add(text: str) -> None:
        text = text.strip()
        if text and text not in seen:
            seen.add(text)
            candidates.append(text)

    for text in json_row_serializations(fields):
        add(text)
    for text in csv_row_serializations(fields):
        add(text)
    for text in natural_row_serializations(fields):
        add(text)

    if dataset == "ccc" and ccc_raw_by_text is not None:
        raw = ccc_raw_by_text.get(fields.get("text", ""))
        if raw:
            raw_subset = {
                "date": maybe_str(raw.get("date")),
                "location": maybe_str(raw.get("location")),
                "type": maybe_str(raw.get("type")),
                "source_1": maybe_str(raw.get("source_1")),
                "text": maybe_str(raw.get("text")),
            }
            raw_subset = {k: normalize_ws(v) for k, v in raw_subset.items() if v}
            for text in json_row_serializations(raw_subset):
                add(text)
            for text in csv_row_serializations(raw_subset):
                add(text)

    return candidates if limit is None else candidates[:limit]


def build_dataset_artifact_queries(
    dataset: str,
    split: str,
    df: pd.DataFrame,
) -> list[str]:
    columns = [str(c) for c in df.columns.tolist()]
    filename = f"{dataset}_{split}.csv"
    queries = [
        filename,
        ",".join(columns),
        json.dumps(columns, ensure_ascii=False),
    ]
    if dataset == "ccc":
        raw_columns = [
            "date",
            "locality",
            "state",
            "location",
            "location_detail",
            "county",
            "online",
            "type",
            "macroevent",
            "actors",
            "claims",
            "valence",
            "issues",
            "size_low",
            "size_high",
            "size_text",
            "size_cat",
            "arrests",
            "injuries_crowd",
            "injuries_police",
            "damage",
            "teargas",
            "source_1",
            "source_2",
            "source_3",
            "misc",
            "final",
            "lat",
            "lon",
            "resolved_locality",
            "resolved_county",
            "resolved_state",
            "text",
        ]
        queries.extend(
            [
                "ccc_text_merged.jsonl",
                ",".join(raw_columns),
                json.dumps(raw_columns, ensure_ascii=False),
            ]
        )
    elif dataset == "manifestos":
        queries.extend(
            [
                "manifestos_dev.csv",
                "codebook_categories_MPDS2020a.csv",
                "parties_long_MPDataset_MPDS2024a.csv",
            ]
        )
    elif dataset == "bfrs":
        queries.extend(
            [
                "bfrs_dev.csv",
                "PK_Political_Violence_Codesheet_V10",
                "Event Type,Publication,Title,Description",
            ]
        )
    return list(dict.fromkeys(q for q in queries if q))


def infinigram_post(payload: dict, timeout: int = 90) -> dict:
    resp = requests.post(API_URL, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(data["error"])
    return data


@dataclass
class DocHit:
    shard: int
    rank: int
    doc_ix: int
    metadata: str
    spans: list


@dataclass
class QueryHit:
    query: str
    count: int
    latency_ms: float
    docs: list[DocHit]


def fetch_docs(index: str, query: str, max_docs: int) -> list[DocHit]:
    found = infinigram_post(
        {"index": index, "query_type": "find", "query": query},
        timeout=90,
    )
    docs: list[DocHit] = []
    for shard, (start, end) in enumerate(found.get("segment_by_shard", [])):
        if end <= start:
            continue
        for rank in range(start, min(end, start + max_docs - len(docs))):
            doc = infinigram_post(
                {
                    "index": index,
                    "query_type": "get_doc_by_rank",
                    "query": query,
                    "s": shard,
                    "rank": rank,
                },
                timeout=90,
            )
            docs.append(
                DocHit(
                    shard=shard,
                    rank=rank,
                    doc_ix=doc["doc_ix"],
                    metadata=doc.get("metadata", ""),
                    spans=doc.get("spans", []),
                )
            )
            if len(docs) >= max_docs:
                return docs
    return docs


def probe_row(
    dataset: str,
    row_idx: int,
    row: pd.Series,
    *,
    index: str,
    ccc_raw_by_text: dict[str, dict] | None,
    probe_mode: str,
    labeled_query_limit: int | None,
    window_sizes: list[int],
    snippets_per_text: int,
    max_positive_queries: int,
    docs_per_query: int,
    sleep_s: float,
) -> dict:
    candidates: list[str] = []
    seen: set[str] = set()

    if probe_mode in {"text", "both"}:
        texts = build_probe_texts(dataset, row, ccc_raw_by_text)
        for text in texts:
            if text.startswith("http://") or text.startswith("https://"):
                snippets = [text]
            else:
                snippets = candidate_windows(text, window_sizes, snippets_per_text)
            for snippet in snippets:
                if snippet not in seen:
                    seen.add(snippet)
                    candidates.append(snippet)

    if probe_mode in {"labeled", "both"}:
        for snippet in build_labeled_probe_queries(dataset, row, ccc_raw_by_text, limit=labeled_query_limit):
            if snippet not in seen:
                seen.add(snippet)
                candidates.append(snippet)

    hits: list[QueryHit] = []
    for snippet in candidates:
        try:
            res = infinigram_post(
                {"index": index, "query_type": "count", "query": snippet},
                timeout=90,
            )
        except Exception as exc:
            hits.append(QueryHit(query=snippet, count=-1, latency_ms=-1.0, docs=[]))
            continue

        count = int(res.get("count", 0))
        docs: list[DocHit] = []
        if count > 0:
            try:
                docs = fetch_docs(index=index, query=snippet, max_docs=docs_per_query)
            except Exception:
                docs = []
            hits.append(QueryHit(query=snippet, count=count, latency_ms=float(res.get("latency", 0.0)), docs=docs))
            if len(hits) >= max_positive_queries:
                break
        time.sleep(sleep_s)

    return {
        "row_idx": row_idx,
        "probe_mode": probe_mode,
        "label": maybe_str(row.get("label")),
        "label_category": maybe_str(row.get("label_category")),
        "meta": maybe_str(row.get("meta")),
        "text": maybe_str(row.get("text")),
        "context": maybe_str(row.get("context")),
        "hits": [asdict(hit) for hit in hits if hit.count > 0],
    }


def probe_dataset_artifacts(
    dataset: str,
    split: str,
    df: pd.DataFrame,
    *,
    index: str,
    docs_per_query: int,
    sleep_s: float,
) -> list[dict]:
    hits: list[dict] = []
    for query in build_dataset_artifact_queries(dataset, split, df):
        try:
            res = infinigram_post({"index": index, "query_type": "count", "query": query}, timeout=90)
        except Exception:
            continue
        count = int(res.get("count", 0))
        docs: list[DocHit] = []
        if count > 0:
            try:
                docs = fetch_docs(index=index, query=query, max_docs=docs_per_query)
            except Exception:
                docs = []
            hits.append(
                {
                    "query": query,
                    "count": count,
                    "latency_ms": float(res.get("latency", 0.0)),
                    "docs": [asdict(doc) for doc in docs],
                }
            )
        time.sleep(sleep_s)
    return hits


def probe_literal_queries(
    queries: list[str],
    *,
    index: str,
    docs_per_query: int,
    sleep_s: float,
) -> list[dict]:
    hits: list[dict] = []
    for query in queries:
        try:
            res = infinigram_post({"index": index, "query_type": "count", "query": query}, timeout=90)
        except Exception:
            continue
        count = int(res.get("count", 0))
        docs: list[DocHit] = []
        if count > 0:
            try:
                docs = fetch_docs(index=index, query=query, max_docs=docs_per_query)
            except Exception:
                docs = []
            hits.append(
                {
                    "query": query,
                    "count": count,
                    "latency_ms": float(res.get("latency", 0.0)),
                    "docs": [asdict(doc) for doc in docs],
                }
            )
        time.sleep(sleep_s)
    return hits


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=["ccc", "manifestos", "bfrs"], required=True)
    parser.add_argument("--split", default="dev")
    parser.add_argument("--index", default=DEFAULT_INDEX)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--probe-mode", choices=["text", "labeled", "both"], default="text")
    parser.add_argument("--labeled-query-limit", type=int, default=8)
    parser.add_argument("--require-label", action="store_true")
    parser.add_argument("--window-sizes", default="8,10,12,16")
    parser.add_argument("--snippets-per-text", type=int, default=6)
    parser.add_argument("--max-positive-queries", type=int, default=2)
    parser.add_argument("--docs-per-query", type=int, default=2)
    parser.add_argument("--sleep-s", type=float, default=0.2)
    parser.add_argument("--include-dataset-artifacts", action="store_true")
    parser.add_argument("--extra-query-file", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    df = load_eval_rows(args.dataset, args.split, None)
    if args.require_label and "label" in df.columns:
        df = df[df["label"].notna()].copy()
    df = df.iloc[args.start : args.start + args.limit].copy()
    ccc_raw_by_text = load_ccc_raw_by_text() if args.dataset == "ccc" else None
    window_sizes = [int(x) for x in args.window_sizes.split(",") if x.strip()]

    results = []
    for row_idx, row in df.iterrows():
        result = probe_row(
            args.dataset,
            row_idx,
            row,
            index=args.index,
            ccc_raw_by_text=ccc_raw_by_text,
            probe_mode=args.probe_mode,
            labeled_query_limit=args.labeled_query_limit,
            window_sizes=window_sizes,
            snippets_per_text=args.snippets_per_text,
            max_positive_queries=args.max_positive_queries,
            docs_per_query=args.docs_per_query,
            sleep_s=args.sleep_s,
        )
        results.append(result)

    output = {
        "dataset": args.dataset,
        "split": args.split,
        "index": args.index,
        "probe_mode": args.probe_mode,
        "start": args.start,
        "limit": args.limit,
        "results": results,
    }
    if args.include_dataset_artifacts:
        output["dataset_artifact_hits"] = probe_dataset_artifacts(
            args.dataset,
            args.split,
            df,
            index=args.index,
            docs_per_query=args.docs_per_query,
            sleep_s=args.sleep_s,
        )
    if args.extra_query_file:
        queries = [
            line.strip()
            for line in args.extra_query_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        output["extra_query_hits"] = probe_literal_queries(
            queries,
            index=args.index,
            docs_per_query=args.docs_per_query,
            sleep_s=args.sleep_s,
        )
    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    else:
        print(text)


if __name__ == "__main__":
    main()
