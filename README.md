# AeroProc-Bench: reviewer artifact

Per-item scores behind Tables 3-7 of the manuscript *AeroProc-Bench: ...* (Knowledge-Based Systems,
submission), the per-line judge verdicts of the frozen precondition gold, the copy baselines, and a
script that recomputes the results the released records support from this folder alone (cells released only as archived aggregates are printed as such).

## What is here, and what is not

The maintenance corpus is licensed and cannot be released. Nothing in this folder is text from the
manuals: there are no task prompts, no gold reference numbers, no gold precondition lines, no model
outputs, no task titles and no probe conditions. Every file holds numbers, verdict labels, boolean
flags and counts, keyed by pseudonymous identifiers.

Identifiers are keyed hashes (HMAC-SHA256, first 16 hex characters). The same item carries the same
hash in every file, so rows can be joined across files; a task number cannot be recovered from a
hash. The authors hold the key and can resolve a hash to an item on request.

Two properties of the scores are stated openly. A recall value implies the size of the item's gold
set (its denominator), and a per-item precondition recall implies how many frozen lines the item
carries. Both are counts; neither reveals the content of an item, and without the key neither can be
tied to a task number.

## Files

| File | Content |
| --- | --- |
| `recompute_tables.py` | Recomputes the results the released records support - the per-item cells of Tables 3-7 and the paired differences, per-item association and audit counts (numpy, scipy); aggregate-only cells are printed as such. |
| `evaluate_example.py` | A runnable example of the reusable entry point: a fictional procedure (synthetic reference numbers, no manual text) with two answers of the same citation recall, one drifting into the wrong causal branch and dropping a mandated line. `--mine answers.json` scores your own procedure text and answers the same way. |
| `scoring_rules.py` | The deterministic scoring rules as the evaluation scripts use them: reference extraction, citation recall and precision, causal-branch and attribution scoring, the gold precondition cleaning rule, the judge prompt and verdict parser, the bootstrap interval. Self-contained; no path, endpoint or credential. |
| `per_item/cef_240.json` | Citation recall per item for the 240-row pool (219 identifiers with gold references), one entry per system. |
| `per_item/cef_80_subset.json` | Citation recall per item on the 80-item precondition run, recomputed from the archived outputs (subset of the 240 pool). |
| `per_item/clc_300.json` | Causal-branch recall and confusion for every system as a list of its stored probe rows (292-300 rows; a task number shared by two probes contributes both). The printed value of each system is the mean over these rows. |
| `per_item/xfa_300.json` | Attribution hit and confusion per pair (two sides each), 300 pairs, for the twelve-method grid, SFT and the five frontier subjects; plus the four-outcome decomposition (only-own / both / only-other / neither) for the systems whose outputs are archived and for the copy baseline. |
| `per_item/sef_154_lines.json` | The frozen precondition gold (154 lines on 53 items) and the verdict of every judge on each line: the main judge for 33 systems, the V4.1-Flash re-judge, and two second judges on stratified samples. Lines are grouped by item. |
| `per_item/sef_copy_visibility.json` | Per frozen line: whether its first 60 normalised characters occur verbatim in the prompt the model saw. |
| `per_item/cef_copy_visibility.json` | Per item of the 240 pool: whether every gold reference occurs in the prompt. |
| `per_item/table4_scales.json` | Table 4: the 7B column refers to `cef_240.json` (per item); the 0.5B and 1.5B columns carry per-row records for DoLa and bon and stored aggregates for base, few-shot, CAA, ITI and cc. |
| `per_item/sft_overlap.json` | Per evaluation item: text similarity to the nearest fine-tuning item and whether a training item has the same gold set; per probe and per pair: whether it appears in the fine-tuning data. |
| `expert_audit/aggregate_counts.json` | Counts of the blinded audits: judge validation, precondition gold validation, and the citation audit. No audited sentence is included. |
| `expert_audit/PROTOCOL.md` | What the expert was shown and asked in each audit, and the design of each. |
| `cross_domain_cfr/cfr_probe_set.json` | The public cross-domain probe set (40 items from 21 CFR Parts 800-899, US public regulation text) with per-item citation recall. |

## Running the recompute script

```
python recompute_tables.py
```

It prints, in order: precondition recall for every row of Tables 3, 5, 6 and 7 with item-level
bootstrap intervals (20,000 resamples, seed 0); the three-seed means and standard deviations of the
sampled methods; the paired differences; citation recall for the 240 pool; causal-branch and
attribution scores; the four-outcome decomposition; the per-item association of Section 5.4; the audit
counts; and the public regulation probe.

Bootstrap intervals can differ from the printed ones in the third decimal: the resampling stream
depends on the order of the items, and hashes order the items differently from task numbers. Point
estimates are unaffected.

## Conventions a reader needs

- **Citation recall** of an item is the share of its gold references that the output restates. Items
  without gold references are null and are left out of the mean.
- **Causal-branch recall and confusion** are the share of the correct-branch and of the wrong-branch
  references that the output restates on a conditional probe.
- **Attribution hit** counts a side when the output states at least one of the item's own references,
  whether or not it also states a reference of the paired item. **Confusion** counts a side that
  states a paired reference and none of its own. The four-outcome decomposition separates the
  only-own cases from the both cases.
- **Precondition recall** of an item is the share of its frozen lines the judge marked COVERED;
  UNSURE is not covered. Reported values are means over the 53 items that carry frozen lines.
- **Sampled methods** (bon, SC-union, SC-vote). Table 3 reports the mean over three seeds for
  precondition recall and seed 0 for the other columns; all seeds are in the files.
- **Three task numbers are shared by two different items** in the 240 pool (different title, prompt
  and gold set). A checkpoint keyed by identifier holds one row for the pair, a checkpoint keyed by
  row holds two. Each cell follows its own producing script, so `cef_240.json` has 219 scored
  entries for most systems and 222 for SFT and fs+cc. The difference is below one thousandth.

## Coverage and version

This folder is the artifact of the Knowledge-Based Systems submission; the manuscript's data-availability
statement refers to the repository state tagged v1.0-submission (7 December 2026). The public artifact
provides item-level scores for selected results and archived aggregates for others. The aggregate-only
cells are the small-scale base, few-shot, CAA, ITI and cc cells of Table 4, the de-overlapped SFT row's
CEF/CLC/XFA values (Table 3 robustness row), and the cc-union and cchyb CLC cells and the non-gold-citation
column (computed on the 68-item precondition subset) of Table 7. Each printed value is the mean over that
run's stored rows, under the convention of its producing script; the stored-summaries of some July runs
differ from their final checkpoints by up to 0.005 (resumed appends), and the printed values follow the
checkpoints. `recompute_tables.py` recomputes the results supported by the released records; the
aggregate-only cells are printed as such and sit outside its recomputation.

## Conventions of the rerun cells

The cells that were first stored only as summaries were rerun per item on 2026-12-05 with the
original algorithms (greedy, 400 new tokens, bf16; the intervention run uses the cached probe heads
of the original run): citation recall of few-shot, cc, DoLa and ITI, causal-branch recall and
confusion of the base model and of few-shot, and attribution of the base model and of few-shot.
`per_item/cef_80_subset.json` keeps the earlier per-item records of the 80-item precondition run.

Averages follow each producing script: most citation cells average over the 240 evaluation rows (a
task number shared by two items enters twice; 222 scored rows for few-shot, cc, DoLa, SFT and fs+cc,
219 scored identifiers for the others - Table 3 states n as scored identifiers), the intervention cell
of ITI averages over the 237 identifiers (first row of each), the causal-branch cells over the stored
probe rows (292-300), and the attribution cells as sums over the 600 sides.

## Reusing the evaluation on your own data

`evaluate_example.py --mine answers.json` applies the paper's three separation axes to your own
procedure text. You supply everything: the gold references of your procedure, the references of a
confusable wrong branch, the mandated precondition lines, and the answers to compare. It reports
citation recall, wrong-branch citations, and a LEXICAL hit/miss on the mandated lines - per answer,
item by item, never merged into one score. The lexical hit is not semantic coverage: an answer that
mentions a line but contradicts it still counts as a hit. For precondition coverage in the paper's
sense, supply per-line verdicts (COVERED / NOT_COVERED / UNSURE) from your own judge or annotator
and aggregate them with `precondition_recall` and `bootstrap_ci` from `scoring_rules.py`. The tool
does not build a benchmark from raw source documents - that step needs the licensed manuals and is
not part of this package.

## Licence

Code and data in this folder are released under the MIT licence (see `LICENSE`). The public
regulation text in `cross_domain_cfr/` is US Government material and is not subject to it.
