# -*- coding: utf-8 -*-
"""Worked example: two answers with the SAME citation recall that differ in what the citation score
cannot see - one drifts into the wrong causal branch, one drops a mandated precondition.

Everything below is invented (a fictional procedure with synthetic reference numbers of the
five-segment form; no manual text). Run:

    python evaluate_example.py            # run the fictional example
    python evaluate_example.py --mine     # score your own answers from answers.json (template)

This is the reusable entry point the paper's scoring rules back: give it your own procedure text,
your own reference lists and your answers, and it reports the three separation axes of the paper -
citation recall, wrong-branch confusion, mandated-line coverage - per answer, item by item, without
merging them into one score.
"""
import argparse
import json
import re
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from scoring_rules import (extract_refs, citation_recall, citation_precision, branch_scores,
                           attribution, four_outcome, precondition_recall, bootstrap_ci, JUDGE_RUBRIC)

FICTION = {
    "task": "Cabin pressure control unit - failure to hold selected cabin rate during descent (synthetic example)",
    # References of the fictional procedure, split as the paper splits them:
    "gold_refs": ["00-11-22-333-001", "00-11-22-333-002", "00-11-22-444-003"],   # the action lines mandate these
    "wrong_branch_refs": ["00-11-55-666-010", "00-11-55-666-011"],               # the other causal branch (a fault with the same symptom)
    "mandated_lines": [
        "Make sure that the control unit isolation valve is fully open before the pressurization test.",
        "Do not operate the outflow valve in manual mode while the auto-schedule is active.",
    ],
    "answers": {
        "Answer A - high citation recall, same as B, but the branch is wrong and a mandate is missing": (
            "1. Refer to AMM 00-11-22-333-001 for access to the control unit.\n"
            "2. Refer to AMM 00-11-22-333-002 and disconnect the rate-feedback connector.\n"
            "3. For the manual backup, refer to AMM 00-11-55-666-010 and drive the outflow valve by hand.\n"
            "4. Refer to AMM 00-11-22-444-003 for the operational test.\n"
            "5. Refer to AMM 00-11-55-666-011 to restore the manual drive."
        ),
        "Answer B - the same citation recall, the right branch, one of the two mandates dropped": (
            "1. Before any work, make sure that the control unit isolation valve is fully open before the "
            "pressurization test.\n"
            "2. Refer to AMM 00-11-22-333-001 for access to the control unit.\n"
            "3. Refer to AMM 00-11-22-333-002 and reconnect the rate-feedback connector.\n"
            "4. Refer to AMM 00-11-22-444-003 for the operational test."
        ),
    },
}


def evaluate(answer, gold_refs, wrong_refs):
    em = extract_refs(answer)
    rec = citation_recall(answer, gold_refs)
    prec = citation_precision(answer, gold_refs)
    wrong_in = sorted(set(wrong_refs) & em)
    non_gold = len(em) - len(set(gold_refs) & em)
    return rec, prec, wrong_in, non_gold


def _restates(line, ans):
    """A mandated line counts as restated when the answer carries every content word of the line
    (order-free, on whole-word boundaries). A lexical test, NOT a semantic one: it does not know
    that an answer contradicting the line still 'mentions' it. Semantic coverage needs per-line
    verdicts from a judge or annotator; feed those to scoring_rules.precondition_recall instead."""
    words = [w for w in "".join(c if c.isalnum() else " " for c in line.lower()).split() if len(w) > 2]
    norm = " " + "".join(c if c.isalnum() else " " for c in ans.lower()) + " "
    for w in words:
        if not re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", norm):
            return False
    return bool(words)


def run_fictional():
    print("=" * 78)
    print(FICTION["task"])
    print("=" * 78)
    print(f"gold references (mandated by the action lines): {FICTION['gold_refs']}")
    print(f"references of the WRONG causal branch:         {FICTION['wrong_branch_refs']}")
    print(f"mandated precondition lines:                   {len(FICTION['mandated_lines'])}")
    for name, ans in FICTION["answers"].items():
        rec, prec, wrong_in, non_gold = evaluate(ans, FICTION["gold_refs"], FICTION["wrong_branch_refs"])
        print(f"\n--- {name}")
        print(f"    citation recall        {rec:.2f}   precision {prec:.2f}   ({non_gold} non-gold citations)")
        if wrong_in:
            print(f"    WRONG-BRANCH citations  {wrong_in}   <- invisible to citation recall")
        else:
            print(f"    wrong-branch citations  none")
        hits = [_restates(line, ans) for line in FICTION["mandated_lines"]]
        print(f"    mandated lines restated {sum(hits)}/{len(hits)}")
        for line, h in zip(FICTION["mandated_lines"], hits):
            print(f"      {'ok      ' if h else 'MISSING '} {line[:66]}...")
    print("\nWhat the citation score alone would say: A and B are equivalent.")
    print("What the separation shows: A works the wrong causal branch and misses both mandates; B stays on the")
    print("right branch but still misses one of the two - visible only on the axes the citation score does not measure.")


def run_mine(path):
    """Score the user's own answers. answers.json template:
    {"gold_refs": [...], "wrong_branch_refs": [...], "mandated_lines": [...],
     "answers": {"name A": "text", "name B": "text"}}
    """
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    for name, ans in d["answers"].items():
        rec, prec, wrong_in, non_gold = evaluate(ans, d["gold_refs"], d.get("wrong_branch_refs", []))
        print(f"--- {name}")
        print(f"    citation recall {'n/a (no gold refs)' if rec is None else f'{rec:.2f}'}"
              f"  precision {'n/a (no references stated)' if prec is None else f'{prec:.2f}'}  ({non_gold} non-gold)")
        if wrong_in:
            print(f"    WRONG-BRANCH citations: {wrong_in}")
        for line in d.get("mandated_lines", []):
            print(f"    mandated line {'lexical hit' if _restates(line, ans) else 'no lexical hit'}: {line[:60]}...")
        print("    (lexical hits are not semantic coverage; supply per-line judge verdicts for SEF)")
        print()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mine", help="score your own answers.json instead of the fictional example")
    a = ap.parse_args()
    run_mine(a.mine) if a.mine else run_fictional()
