#!/usr/bin/env python3
"""
Prompt-sensitivity pass: run a second, genuinely rewritten addendum on the two
Frames tasks at full scale. Same model / temperature / top_p as v6_stable;
differs only in the Frames addendum text.

Variant A = existing cache_openrouter_frames_*_full_v6.jsonl (v6_stable addendum).
Variant B = this run, tag "rewrite_v1".
"""
import os
from pathlib import Path

import reproduce_gilardi as rg

# Redirect cache writes to a writable dir (the original gilardi_results/ is owned by root).
_WRITABLE = Path(__file__).resolve().parents[1] / "results" / "gilardi"
_WRITABLE.mkdir(exist_ok=True)
rg.RESULTS_DIR = _WRITABLE

# Substantively rewritten addendum — same failure-mode targets, different surface.
VARIANT_B_FRAMES_ADDENDUM = """\
Frame labels describe what the tweet is primarily ABOUT, not who produced it.
A tweet written or quoted by a politician is not automatically POLITICAL.
Reserve POLITICAL only for tweets whose primary content is partisan strategy,
electoral positioning, party competition, or intra-legislative maneuvering.
When the tweet makes a substantive claim — economic, legal, moral,
constitutional, public-health, public-safety — label it with that substantive
frame even if a politician is involved. POLICY PRESCRIPTION AND EVALUATION is
the appropriate frame when the tweet proposes, endorses, or evaluates a
specific content-moderation policy.
"""

# Monkey-patch: replace the frames task-specific guidance in place.
rg.TASK_SPECIFIC_GUIDANCE["frames_contentmod"] = VARIANT_B_FRAMES_ADDENDUM
rg.TASK_SPECIFIC_GUIDANCE["frames_congress"] = VARIANT_B_FRAMES_ADDENDUM


def main():
    backend_cfg = dict(rg.BACKENDS["openrouter"])
    backend_cfg["tag"] = "openrouter"
    backend_cfg["temperature"] = 0.2
    backend_cfg["top_p"] = 0.95
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        # dotenv is loaded by reproduce_gilardi at import
        from dotenv import load_dotenv
        load_dotenv(Path(__file__).resolve().parents[1] / ".env")
        key = os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY not set")
    backend_cfg["api_key"] = key
    rg._active_backend = backend_cfg

    for task in ("frames_contentmod", "frames_congress"):
        print(f"\n=== {task} (variant B, tag=rewrite_v1) ===")
        result = rg.run_task(
            task_name=task,
            tag="rewrite_v1",
            max_workers=6,
            only_indices=None,
            extra_guidance=None,
        )
        print(
            f"  accuracy={result['accuracy']*100:.1f}%, "
            f"legal_rate={result['legal_label_rate']:.0%}, "
            f"N={result['n_total']}"
        )


if __name__ == "__main__":
    main()
