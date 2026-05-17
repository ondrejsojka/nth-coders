#!/usr/bin/env python3
"""
Wave 2: Targeted tuning of OLMo 3.1 32B Think on Manifestos.
Starting from cycle 8 (κ=0.509), trying to close the gap to 0.56.
"""

import random
import pandas as pd
from experiment_olmo_manifestos import (
    run_experiment, print_comparison, diagnose_errors, load_dev
)

df = load_dev()
rng = random.Random(42)
valid = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
sample = sorted(rng.sample(valid, 100))

MODEL = "allenai/olmo-3.1-32b-think"
all_results = []

# ── The winning c8 guidance (baseline for this wave) ──────────────────────
c8_guidance = (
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
    "specific policy instruments are mentioned. "
    "WELFARE_POSITIVE covers social services, healthcare, housing provision, and pensions. "
    "NON-ECONOMIC_DEMOGRAPHIC_GROUPS covers references to specific social groups (elderly, "
    "youth, women, disabled) as groups rather than as policy beneficiaries. "
    "TECHNOLOGY_AND_INFRASTRUCTURE covers transport, communication networks, and "
    "technology development — not environmental policy even when green technology is mentioned."
)

# ── Cycle 11: Stronger EQUALITY_POSITIVE guidance ────────────────────────
print("\n" + "="*70)
print("CYCLE 11: Stronger EQUALITY_POSITIVE disambiguation")
print("="*70)
c11_guidance = (
    "Manifesto quasi-sentences are often fragments, so use the previous passage to infer "
    "the underlying policy domain before selecting a label. Prefer the most specific "
    "substantive policy label supported by the sentence plus context rather than a generic "
    "political-process label. If surface words like committee, subsidy, tax credit, or "
    "security conflict with the broader context, trust the broader context. DEMOCRACY covers "
    "transparency, openness, accountability of government processes, and citizen "
    "participation — not POLITICAL_CORRUPTION (which is only actual malfeasance). "
    "EQUALITY_POSITIVE covers reducing inequality, improving fairness, or expanding access "
    "for disadvantaged groups — including housing affordability, legal aid, benefit reform, "
    "income redistribution, and ending discriminatory practices. If a policy's primary "
    "rhetorical purpose is to make society more equal or help those who are worse off, "
    "choose EQUALITY_POSITIVE even when the instrument is welfare, tax, or housing. "
    "WELFARE_POSITIVE covers the provision or expansion of social services, healthcare, "
    "housing, and pensions as such — not their distributional fairness. "
    "TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards; "
    "TRADITIONAL_MORALITY_NEGATIVE covers liberalising divorce, abortion, drug laws, or "
    "non-traditional family values. "
    "TECHNOLOGY_AND_INFRASTRUCTURE covers transport, communication networks, and "
    "technology development — not environmental policy even when green technology is mentioned."
)
r11 = run_experiment(
    name="c11_stronger_equality",
    model=MODEL,
    guidance=c11_guidance,
    sample_indices=sample,
    gold_only=True,
)
all_results.append(r11)
diagnose_errors(r11, df)
print_comparison(all_results)

# ── Cycle 12: Add POLITICAL_AUTHORITY party competence guidance ──────────
print("\n" + "="*70)
print("CYCLE 12: Add POLITICAL_AUTHORITY party competence guidance")
print("="*70)
c12_guidance = c11_guidance + (
    " POLITICAL_AUTHORITY covers claims about a party's competence in government, "
    "its strong leadership record, or criticism of opponents' governing ability — "
    "even when the topic is economic, military, or environmental policy. If a statement's "
    "main point is that a party/leader did well or badly at governing, it is POLITICAL_AUTHORITY."
)
r12 = run_experiment(
    name="c12_polauth_competence",
    model=MODEL,
    guidance=c12_guidance,
    sample_indices=sample,
    gold_only=True,
)
all_results.append(r12)
diagnose_errors(r12, df)
print_comparison(all_results)

# ── Cycle 13: Disambiguation-only (no context-first preamble) ────────────
# Maybe the preamble interferes with the think model's reasoning
print("\n" + "="*70)
print("CYCLE 13: Disambiguation-only (no preamble)")
print("="*70)
c13_guidance = (
    "DEMOCRACY covers transparency, openness, accountability of government, and citizen "
    "participation — not POLITICAL_CORRUPTION (which is only actual malfeasance). "
    "EQUALITY_POSITIVE covers reducing inequality, improving fairness, or expanding access "
    "for disadvantaged groups — including housing affordability, legal aid, benefit reform, "
    "and income redistribution. If the primary rhetorical purpose is making society more "
    "equal, choose EQUALITY_POSITIVE. "
    "WELFARE_POSITIVE covers provision of social services, healthcare, housing, and pensions. "
    "POLITICAL_AUTHORITY covers party competence claims, strong leadership record, or "
    "criticism of opponents' governing ability. "
    "TRADITIONAL_MORALITY_POSITIVE covers family values, religion, national moral standards. "
    "TECHNOLOGY_AND_INFRASTRUCTURE covers transport, communication, and technology — not "
    "environmental policy."
)
r13 = run_experiment(
    name="c13_disambig_only",
    model=MODEL,
    guidance=c13_guidance,
    sample_indices=sample,
    gold_only=True,
)
all_results.append(r13)
diagnose_errors(r13, df)
print_comparison(all_results)

# ── Cycle 14: 3x majority vote of best config ───────────────────────────
# First, re-run best config twice more (cycle 8 already has one run cached)
best_so_far = max(all_results, key=lambda x: x["kappa"])
best_guidance = best_so_far["guidance"]
best_name = best_so_far["name"]
print(f"\n>>> Best after wave 2 targeted cycles: {best_name} (κ={best_so_far['kappa']:.3f})")

print("\n" + "="*70)
print("CYCLE 14: Majority vote (3 runs of best config)")
print("="*70)
vote_results = []
for run_i in range(3):
    r_vote = run_experiment(
        name=f"c14_vote_r{run_i}_{best_name}",
        model=MODEL,
        guidance=best_guidance,
        sample_indices=sample,
        gold_only=True,
    )
    vote_results.append(r_vote)
    print(f"  Run {run_i}: κ={r_vote['kappa']:.3f}")

# Majority vote
from collections import Counter
gold_labels = sorted(df["label"].dropna().unique())
vote_preds = []
for i in range(len(sample)):
    votes = [r["pred_labels"][i] for r in vote_results]
    majority = Counter(votes).most_common(1)[0][0]
    vote_preds.append(majority)

from sklearn.metrics import f1_score, cohen_kappa_score
true_labels = [df.iloc[idx]["label"] for idx in sample]
vote_kappa = cohen_kappa_score(true_labels, vote_preds)
vote_wf1 = f1_score(true_labels, vote_preds, average="weighted", zero_division=0)
print(f"\nMajority vote: κ={vote_kappa:.3f}, wF1={vote_wf1:.3f}")

# ── Cycle 15: Even more targeted — just the top 3 disambiguations ────────
print("\n" + "="*70)
print("CYCLE 15: Ultra-minimal (just top 3 disambiguations)")
print("="*70)
c15_guidance = (
    "DEMOCRACY = transparency, openness, accountability, citizen participation (NOT corruption). "
    "EQUALITY_POSITIVE = reducing inequality or expanding access for disadvantaged groups, "
    "even via housing, legal, tax, or welfare instruments. "
    "POLITICAL_AUTHORITY = party competence claims or criticism of opponents' governing record."
)
r15 = run_experiment(
    name="c15_ultra_minimal",
    model=MODEL,
    guidance=c15_guidance,
    sample_indices=sample,
    gold_only=True,
)
all_results.append(r15)
diagnose_errors(r15, df)

# ── Cycle 16: Try combining best elements ────────────────────────────────
best_so_far = max(all_results, key=lambda x: x["kappa"])
print(f"\n>>> Best after wave 2: {best_so_far['name']} (κ={best_so_far['kappa']:.3f})")

# If we also have good vote results, note that
print(f">>> Vote result: κ={vote_kappa:.3f}")

overall_best_kappa = max(best_so_far["kappa"], vote_kappa)
overall_best_name = best_so_far["name"] if best_so_far["kappa"] >= vote_kappa else "c14_vote"
overall_best_guidance = best_so_far["guidance"] if best_so_far["kappa"] >= vote_kappa else best_guidance

print(f"\n>>> Overall best: {overall_best_name} (κ={overall_best_kappa:.3f})")
print(f">>> Target: κ ≈ 0.56")
print(f">>> Gap: {0.56 - overall_best_kappa:.3f}")

# Print final comparison
print_comparison(all_results)

# If best is within striking distance, run full dev set
if overall_best_kappa >= 0.50:
    print("\n" + "="*70)
    print("FULL DEV SET EVALUATION")
    print("="*70)
    full_indices = [i for i in range(len(df)) if pd.notna(df.iloc[i]["label"])]
    print(f"Full dev set: {len(full_indices)} items")

    r_full = run_experiment(
        name=f"full_{overall_best_name}",
        model=MODEL,
        guidance=overall_best_guidance,
        sample_indices=full_indices,
        gold_only=True,
    )
    print(f"\n{'*'*70}")
    print(f"FULL DEV SET RESULT")
    print(f"  κ = {r_full['kappa']:.3f}, wF1 = {r_full['wf1']:.3f}")
    print(f"  Legal rate: {r_full['legal_rate']:.1f}%")
    print(f"{'*'*70}")
