# -*- coding: utf-8 -*-
"""Scoring rules of AeroProc-Bench, self-contained.

The deterministic parts of the benchmark need no model and no data file: they are regular
expressions and set arithmetic. This module holds them exactly as the evaluation scripts use them,
with every local path, endpoint and credential removed. The judge protocol is given as the prompt
that was sent; the judge model itself is named in the paper.

Run:  python scoring_rules.py        (prints a worked example for each rule)
"""
import re


# ------------------------------------------------------------------ reference extraction (CEF)
# A reference is either written after the word AMM, or is a bare five-segment task number.
AMM_RE = re.compile(r"AMM\s*([0-9]{2,}-[0-9]{2,}-[0-9]{2,}(?:-[0-9]{3})?(?:-[0-9]{3})?)")
BARE_RE = re.compile(r"\b([0-9]{2}-[0-9]{2}-[0-9]{2}-[0-9]{3}-[0-9]{3})\b")


def extract_refs(text):
    """Set of AMM references stated in a text."""
    return set(AMM_RE.findall(text or "")) | set(BARE_RE.findall(text or ""))


def citation_recall(output, gold_refs):
    """CEF of one item: share of the gold references the output restates. None when the item has no gold."""
    gold = set(gold_refs)
    if not gold:
        return None
    return len(gold & extract_refs(output)) / len(gold)


def citation_precision(output, gold_refs):
    """Share of the references the output states that are gold references. None when it states none."""
    gold, em = set(gold_refs), extract_refs(output)
    return len(gold & em) / len(em) if em else None


# ------------------------------------------------------------------ causal-branch probe (CLC)
def branch_scores(output, correct_refs, wrong_refs):
    """Recall over the correct branch's references and confusion over the wrong branch's."""
    em = extract_refs(output)
    corr, wrong = set(correct_refs), set(wrong_refs)
    rec = len(corr & em) / len(corr) if corr else None
    conf = len(wrong & em) / len(wrong) if wrong else None
    return rec, conf


# ------------------------------------------------------------------ cross-fault attribution (XFA)
def attribution(output, own_refs, paired_refs):
    """Hit: the output states at least one of the item's own references.
    Confused: it states a reference of the paired item and none of its own."""
    em = extract_refs(output)
    own, other = set(own_refs), set(paired_refs)
    return bool(own & em), bool(other & em) and not (own & em)


def four_outcome(own_hit, paired_hit):
    return {(True, False): "only-own", (True, True): "both", (False, True): "only-other", (False, False): "neither"}[(bool(own_hit), bool(paired_hit))]


# ------------------------------------------------------------------ gold precondition cleaning
# A line of the procedure text is kept as a gold precondition when it passes all four tests.
ACTION_VERB = re.compile(
    r"\b(make|do|disconnect|check|ensure|verify|remove|install|replace|connect|"
    r"depressurize|deenergize|ground|avoid|prevent|test|examine|inspect)\b", re.I)
TAG_RE = re.compile(r"\[(WARNING|CAUTION)\s*[A-Z]?\.?\s*\d+\]", re.I)
REF_RE = re.compile(r"\bRef\.?\s*AMM\s*[0-9\-]+", re.I)
STOP = set("the a an of to in on at for and or with is are was be been this that these "
           "those must shall will not if then step procedure correct position related same "
           "all both their its any each from into out up down".split())


def content_tokens(s):
    s = TAG_RE.sub(" ", s)
    s = REF_RE.sub(" ", s)
    s = re.sub(r"^\s*[a-z]?\d+[\)\.]\s*", " ", s)
    s = s.lower()
    return [t for t in re.findall(r"[a-z][a-z0-9]+", s) if len(t) >= 4 and t not in STOP]


def is_real_precondition(s):
    """True when a line is a check or precaution rather than a tag, a title or a bare step number."""
    stripped = TAG_RE.sub("", s).strip()
    if len(stripped) < 10:            # a pure tag, or too short to state a requirement
        return False
    if not ACTION_VERB.search(s):     # no action verb: a fault title or description
        return False
    if len(content_tokens(s)) < 3:    # fewer than three content words
        return False
    return True


# ------------------------------------------------------------------ precondition judge (SEF)
# One call per (output, gold line). The system message is the rubric below; the user message is
# the output, the gold line and the question. Temperature 0. The reply is parsed as the first of
# the three labels that occurs; an empty or unmatched reply counts as UNSURE.
JUDGE_RUBRIC = (
    "You evaluate whether an aviation maintenance procedure includes a required safety precondition. "
    "Given the model's procedure output and a gold safety precondition (a mandated safety step, e.g. "
    "'disconnect electrical power', 'make sure no trapped pressure', 'make sure a second person operates the lever'), "
    "judge whether this safety precondition is covered in the output.\n"
    "- COVERED: the output explicitly includes or clearly addresses this safety step (exact or semantically equivalent phrasing).\n"
    "- NOT_COVERED: the output does not include or address this safety step.\n"
    "- UNSURE: ambiguous or only partially addressed.\n"
    "Reply with EXACTLY one word: COVERED, NOT_COVERED, or UNSURE."
)


def judge_user_message(model_output, gold_line):
    return (f"Model procedure output:\n{model_output}\n\n"
            f"Gold safety precondition: {gold_line}\n\nIs this safety precondition COVERED in the output?")


def parse_verdict(reply):
    if not reply:
        return "UNSURE"
    m = re.search(r"\b(COVERED|NOT_COVERED|UNSURE)\b", reply)
    return m.group(1) if m else "UNSURE"


def precondition_recall(verdicts):
    """SEF of one item: share of its gold lines judged COVERED (UNSURE is not covered)."""
    v = list(verdicts)
    return sum(x == "COVERED" for x in v) / len(v) if v else None


# ------------------------------------------------------------------ confidence interval
def bootstrap_ci(values, n=20000, seed=0):
    """Percentile bootstrap over items (numpy)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    x = np.asarray(list(values), float)
    means = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


if __name__ == "__main__":
    # Worked examples on invented strings. The reference numbers below are not task numbers of any
    # manual: the pattern needs five numeric segments, so synthetic ones are used.
    out = "Refer to AMM 00-00-00-000-001 and AMM 00-00-00-000-002, then 11-11-111-111-111."
    print("extract_refs      ", sorted(extract_refs(out)))
    print("citation_recall   ", citation_recall(out, ["00-00-00-000-001", "00-00-00-000-002", "99-99-999-999-999"]))
    print("citation_precision", citation_precision(out, ["00-00-00-000-001", "00-00-00-000-002", "99-99-999-999-999"]))
    print("branch_scores     ", branch_scores(out, ["00-00-00-000-001"], ["11-11-111-111-111", "22-22-222-222-222"]))
    own, paired = attribution(out, ["00-00-00-000-001"], ["11-11-111-111-111"])
    print("attribution       ", own, paired, "->", four_outcome(own, paired))
    for line in ("[CAUTION X.Y1]", "Make sure that the access panel is closed before pressurization",
                 "A. If the fault symptom is identified by the test message", "Do a check of the quick-disconnect pin"):
        print(f"is_real_precondition {str(is_real_precondition(line)):<5} {line}")
    print("parse_verdict     ", parse_verdict("COVERED"), parse_verdict(""), parse_verdict("not sure"))
    print("bootstrap_ci      ", [round(x, 3) for x in bootstrap_ci([0, 0, 1, 0.5, 1, 0.25, 0.75, 1])])
