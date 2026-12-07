# -*- coding: utf-8 -*-
"""Recompute the tables of the AeroProc-Bench paper from this package alone.

Every number printed below comes from the files in this folder; no model output, manual text or
gold reference is needed. Identifiers are keyed hashes: the same item carries the same hash in
every file, so rows can be matched across files but not read back to task numbers.

Cells that exist here only as a stored aggregate (no per-item record) are marked [aggregate].

Run:  python recompute_tables.py        (needs numpy and scipy)
"""
import json
import os
from collections import Counter

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *a: json.load(open(os.path.join(HERE, *a), encoding="utf-8"))
nm = lambda xs: float(np.nanmean(np.array([np.nan if x is None else x for x in xs], float)))

cef, clc, xfa, sef = J("per_item", "cef_240.json"), J("per_item", "clc_300.json"), J("per_item", "xfa_300.json"), J("per_item", "sef_154_lines.json")
cef80 = J("per_item", "cef_80_subset.json")["per_item"]
NAME = {"fewshot": "few-shot", "context_contrast": "cc", "scunion": "SC-union", "ccfs": "fs+cc", "bonfs": "fs+bon", "caa": "CAA", "dola": "DoLa",
        "iti": "ITI", "scd_list": "SCD-list", "scd_selfext": "SCD-selfext", "mfvd": "MFVD", "safbon_safety": "safbon-safety", "dsf_union": "DSF",
        "deepseek-v4-pro-base": "DeepSeek-V4-Pro", "glm-52-base": "GLM-5.2", "kimi-k3-1-base": "Kimi-K3", "grok-45-base": "Grok-4.5",
        "gpt-56-sol-base": "GPT-5.6", "custom_model_gpt-5-base": "GPT-5", "minimax-m3-base": "MiniMax-M3", "qwen37-max-base": "Qwen3.7-Max"}
NAME = {**{k: k for k in ("base", "sft", "bon", "cchyb", "ccunion")}, **NAME}
ROW = lambda d: nm(list(d.values()))          # one value per eval row, as the producing scripts averaged


# ---------------------------------------------------------------- SEF machinery
def per_item(verdicts):
    """SEF per scored item = share of the item's frozen lines judged COVERED (UNSURE is not covered)."""
    out = {}
    for it, rec in sef["items"].items():
        vs = [verdicts[l] for l in rec["lines"] if l in verdicts]
        if len(vs) == len(rec["lines"]):                 # only items whose every line was judged
            out[it] = sum(v == "COVERED" for v in vs) / len(vs)
    return out


def ci(x, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    bs = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]


def sef_row(verdicts, allcov=False):
    p = per_item(verdicts)
    v = list(p.values())
    return (float(np.mean(v)), ci(v), len(v), float(np.mean([x == 1.0 for x in v]))) if allcov else (float(np.mean(v)), ci(v), len(v))


def show(name, m, c, n):
    print(f"  {name:<18} {m:.3f} [{c[0]:.2f}, {c[1]:.2f}]  n = {n}")


V = sef["verdicts"]
print("=" * 78)
print("Table 3 - precondition recall (SEF), Qwen2.5-7B, main judge, 53 items / 154 frozen lines")
print("=" * 78)
for lab in ("base", "fewshot", "sft", "context_contrast", "caa", "dola", "iti", "ccfs", "bonfs"):
    m, c, n = sef_row(V[lab])
    show(NAME[lab], m, c, n)
for base, name in (("bon", "bon"), ("scunion", "SC-union")):
    xs = [sef_row(V[base + s])[0] for s in ("", "_s1", "_s2")]
    print(f"  {name:<18} {np.mean(xs):.3f} +- {np.std(xs, ddof=1):.3f}   (three seeds: {', '.join(f'{x:.3f}' for x in xs)})")
V41 = sef["verdicts_v41_rejudge"]
if "scvt_modal" in V41:
    m, c, n = sef_row(V41["scvt_modal"])
    show("SC-vote [V4.1]", m, c, n)
V41B = sef["verdicts_v41_batched"]
if "clean_sft" in V41B:
    m, c, n = sef_row(V41B["clean_sft"])
    show("SFT clean [V4.1]", m, c, n)

print()
print("=" * 78)
print("Table 5 / Table 6 - frontier models, precondition recall (main judge)")
print("=" * 78)
for lab in ("custom_model_gpt-5-base", "gpt-56-sol-base", "minimax-m3-base", "deepseek-v4-pro-base", "grok-45-base", "glm-52-base",
            "kimi-k3-1-base", "qwen37-max-base", "sft", "base"):
    m, c, n, a = sef_row(V[lab], allcov=True)
    print(f"  {NAME[lab]:<18} {m:.3f} [{c[0]:.2f}, {c[1]:.2f}]   all lines restated {a:.2f}")

print()
print("=" * 78)
print("Table 7 - extended grid, SEF")
print("=" * 78)
for lab in ("base", "sft", "context_contrast", "ccunion", "cchyb", "scd_list", "scd_selfext", "mfvd", "safbon_safety", "dsf_union"):
    m, c, n = sef_row(V[lab])
    show(NAME[lab], m, c, n)

# paired differences
print()
print("Paired SEF differences (A - B, item level, 20,000 bootstrap resamples, seed 0):")
for a, b in (("ccunion", "context_contrast"), ("cchyb", "context_contrast"), ("cchyb", "sft"), ("ccunion", "sft")):
    pa, pb = per_item(V[a]), per_item(V[b])
    t = sorted(set(pa) & set(pb))
    d = np.array([pa[x] - pb[x] for x in t])
    lo, hi = ci(d)
    print(f"  {NAME[a]:<10} - {NAME[b]:<4}  n = {len(t)}  {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]")

# ---------------------------------------------------------------- CEF
print()
print("=" * 78)
print("CEF, 240-row pool (219 identifiers with gold references)")
print("=" * 78)


def cef_of(system):
    return ROW(cef["systems"][system]["per_item"])


for s in cef["systems"]:
    if s != "copy":
        print(f"  {s:<15} {cef_of(s):.3f}   (n scored = {sum(1 for v in cef['systems'][s]['per_item'].values() if v is not None)})")
print(f"  {'copy baseline':<15} {cef_of('copy'):.3f}")

# ---------------------------------------------------------------- CLC / XFA
print()
print("=" * 78)
print("CLC (300 probes) and XFA (300 pairs x 2 sides)")
print("=" * 78)


def clc_of(system):
    """Mean over the system's stored probe rows - the convention of every producing script."""
    d = clc["systems"][system]["per_row"]
    return nm([np.nan if v["recall"] is None else v["recall"] for v in d]),            nm([np.nan if v["confusion"] is None else v["confusion"] for v in d])


def xfa_of(system):
    d = xfa["systems"][system]["per_pair"]
    n = sum(v["n_sides"] for v in d.values())
    return sum(v["hit"] for v in d.values()) / n, sum(v["confused"] for v in d.values()) / n


for s in clc["systems"]:
    if s in xfa["systems"]:
        r, c = clc_of(s)
        h, f = xfa_of(s)
        print(f"  {s:<12} CLC {r:.3f} / {c:.3f}   XFA hit {h:.3f} confusion {f:.3f}")
for s in ("cc-union", "cchyb"):
    if s in clc["systems"] or True:
        pass

print()
print("XFA four-outcome decomposition (only-own / both / only-other / neither), per side:")
for s, d in xfa["four_outcome"]["systems"].items():
    c = Counter()
    for code in d.values():
        own_a, own_b, oth_a, oth_b = (code[0] == "1"), (code[1] == "1"), (code[2] == "1"), (code[3] == "1")
        for own, oth in ((own_a, oth_a), (own_b, oth_b)):
            c[("only-own" if own and not oth else "both" if own and oth else "only-other" if oth else "neither")] += 1
    n = sum(c.values())
    print(f"  {s:<10} " + " / ".join(f"{c[k] / n:.3f}" for k in ("only-own", "both", "only-other", "neither")) + f"   (n = {n})")

# ---------------------------------------------------------------- Section 5.4: per-item association
print()
print("=" * 78)
print("Per-item CEF vs SEF (items that carry both), and method-level covariation")
print("=" * 78)
GOLDN = {it: len([l for l in rec["lines"]]) for it, rec in sef["items"].items()}
M = {}
for lab in ("base", "fewshot", "sft", "context_contrast", "bon", "caa", "dola", "scunion", "iti", "ccfs", "bonfs"):
    p = per_item(V[lab])
    c = cef80.get(lab, {})
    t = sorted(set(p) & set(c))
    x, y = np.array([c[k] for k in t]), np.array([p[k] for k in t])
    r, pv = stats.pearsonr(x, y)
    z = np.arctanh(r)
    se = 1 / np.sqrt(len(t) - 3)
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    M[lab] = (x.mean(), y.mean())
    print(f"  {NAME[lab]:<10} n = {len(t)}  r = {r:+.3f}  95% CI [{lo:+.2f}, {hi:+.2f}]  p = {pv:.3f}")
xx, yy = [M[l][0] for l in M], [M[l][1] for l in M]
print(f"  method-level, {len(M)} text-producing methods: Pearson {stats.pearsonr(xx, yy)[0]:.2f}, Spearman {stats.spearmanr(xx, yy)[0]:.2f}")

# ---------------------------------------------------------------- expert audit
print()
print("=" * 78)
print("Blinded expert audit and judge validation (aggregate counts)")
print("=" * 78)
E = J("expert_audit", "aggregate_counts.json")
jv, au, gv = E["judge_validation_task_d"], E["blinded_citation_audit_task_a"], E["gold_validation_task_c"]["per_subset"]
print(f"  judge vs human: agreement {jv['all'][0]:.3f}, Cohen's kappa {jv['all'][1]:.2f} (n = {jv['n_primary']}, {jv['n_systems']} systems); "
      f"ambiguous excluded {jv['ambiguous_excluded'][0]:.3f} / {jv['ambiguous_excluded'][1]:.2f}")
for k in ("open_7b", "frontier"):
    g = jv[k]
    print(f"    {k:<9} agreement {g['agreement']:.3f} (n = {g['n']}): judge covered / human not {g['judge_covered_human_not']}, "
          f"human covered / judge not {g['human_covered_judge_not']}")
print(f"    repeated judgments: {jv['repeat_self_consistency']['agree']}/{jv['repeat_self_consistency']['n']} agree")
po = au["pooled"]
print(f"  citation audit: {po['emitted_references']} emitted references, {po['gold_hits']} gold hits, {po['gold_hit_unjudgeable']} unjudgeable, "
      f"{po['gold_hit_judgeable']} judgeable, wrong operation in {po['gold_hit_wrong_operation']} ({po['gold_hit_wrong_operation'] / po['gold_hit_judgeable']:.1%})")
for name, v in au["per_system"].items():
    print(f"    {name:<16} gold hits {v['gold_hits']}, judgeable {v['gold_hit_judgeable']}, wrong operation {v['gold_hit_wrong_operation']}")
print(f"  non-gold references: correct operation in {po['non_gold_correct_operation']} of {po['non_gold_judgeable']} judgeable")
rs = au["repeat_self_consistency"]
print(f"  repeated outputs: {rs['identical_on_every_row']} of {rs['duplicated_outputs']} identical on every row ({rs['identical_rows']} of {rs['compared_rows']} compared rows)")
print("  precondition gold validation (must carry / explicit check or precaution):")
for k in ("scored_set", "corpus_sample", "missed_by_lexicon"):
    g = gv[k]
    print(f"    {k:<18} {g['must_carry']} of {g['n']} ({g['must_carry'] / g['n']:.0%}) / {g['explicit_check_or_precaution']} ({g['explicit_check_or_precaution'] / g['n']:.0%})")

# ---------------------------------------------------------------- Table 4: scales
print()
print("=" * 78)
print("Table 4 - citation recall across scales")
print("=" * 78)
t4 = J("per_item", "table4_scales.json")["cells"]
for tag in ("0.5B", "1.5B", "7B"):
    parts = []
    for m, v in t4[tag].items():
        per = "per item" if v["per_item"] else "aggregate"
        parts.append(f"{m} {v['value']:.3f} ({per})")
    print(f"  {tag:<4} " + ", ".join(parts))

# ---------------------------------------------------------------- CFR probe set
print()
print("=" * 78)
print("Public CFR probe set (cross-domain, citation recall only)")
print("=" * 78)
cfr = J("cross_domain_cfr", "cfr_probe_set.json")
for m, v in cfr["scores"].items():
    print(f"  {m:<16} mean CFR citation recall {v['mean_cfr_cef']:.3f}  (n = {v['n']})")
print()
print("Values above are recomputed from this package where the released records support them;")
print("cells marked [aggregate] report archived summary values. Compare with Tables 3-7 of the paper.")
