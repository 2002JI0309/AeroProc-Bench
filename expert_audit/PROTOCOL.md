# Blinded expert audit: protocol

Two audits were run by one maintenance expert. Both were blinded to the system that produced an
output, and both were performed on spreadsheets whose rows were shuffled. This file states the
protocol; `aggregate_counts.json` holds the counts. No audited sentence is in this folder, because
each one quotes the manual or a model output.

## Audit D: validation of the precondition judge

**Question.** For a gold precondition line and a model output, does the output state the line or its
task-relevant equivalent?

**Material.** For each judgment the expert saw the manual passage with the line to be judged marked
between brackets, one line of context above and below, and the sentences of the output that an
automatic extractor had selected as related (marked as possibly incomplete). The full output was
available on a second sheet.

**Answer.** One of: stated / not stated / unsure.

**Design.** 198 judgments stratified over 15 systems (the twelve-method grid and the frontier
subjects). 18 judgments were repetitions of an earlier row, placed to measure self-consistency;
the remaining 180 are the validation set. The expert never saw the judge's verdict.

**Result.** Agreement 95.0%, Cohen's kappa 0.90 on the 180 primary judgments (97.7% and 0.95 with
the unsure class excluded); 1.00 on the 84 judgments over open 7B outputs and 0.91 on the 96 over
frontier outputs; all four disagreements on frontier outputs run in the same direction (the judge
credits coverage the expert did not find). Self-consistency 16 of 18.

## Audit C: validation of the precondition gold

**Question.** Does a complete corrective procedure have to carry the content of a line?

**Material.** 284 lines: the 154 scored lines, 60 lines sampled from the rest of the corpus, and 70
lines of the same procedures that the lexicon did not capture. Each was shown with one line of
context above and below.

**Answer.** The category of the line (explicit check or precaution / ordinary procedure step /
other) and whether a complete procedure must carry it (must / need not).

**Result.**

| subset | lines | must carry | explicit check or precaution |
| --- | --- | --- | --- |
| scored set | 154 | 151 (98%) | 51 (33%) |
| random sample of the corpus | 60 | 58 (97%) | 19 (32%) |
| missed by the lexicon | 70 | 58 (83%) | 21 (30%) |

The paper reports the first and the last row: 98% of the scored lines state mandatory content, one
third of them explicit checks or precautions, and 83% of the lines the lexicon missed were also
judged mandatory. The per-line answers are not in this folder.

## Audit A: what a correct citation covers

**Question.** When an output states a reference that is a gold reference of the item, does it
describe the right operation?

**Material.** Every reference emitted by three systems (an open 7B base model, the same model after
supervised fine-tuning, and one frontier model) on 40 evaluation items: 810 rows. For each row the
expert saw the reference, whether it is a gold reference of the item, the manual's own sentence
that uses the reference, and the sentence of the output that mentions it.

**Answer.** Four aspects, each consistent / inconsistent / not applicable / not judgeable: action,
part or object, branch condition, timing or order. Then an overall verdict: correct operation /
wrong operation / not judgeable. "Not judgeable" covers rows where the output mentions the
reference without a comparable operation sentence, and rows where the manual states no operation
for the reference.

**Design.** 128 outputs on 40 items, of which 8 were duplicates of an earlier output. Six of the
eight repeat their original on every row (34 of 37 compared rows), so the expert's own
inconsistency is about one row in ten.

**Result.** 359 of the 810 rows are gold hits. 270 of them cannot be judged from the manual text
alone. Of the 89 that can, 40 describe the wrong operation (44.9%): 36 of 77 for the frontier
model, 4 of 10 for the base model, 0 of 2 for the fine-tuned model. Among the wrong operations the
action is the mismatching aspect in 80% and the part or object in 17.5%. Of the emitted references
outside the gold set, 218 of the 248 judgeable rows (87.9%) attach the correct operation.

## Audit B: safety statements of the outputs

A fifth sheet asked, per output, how many of its safety-related sentences were correct, altered,
added without basis, or harmless generic reminders. It was not completed and nothing from it is
reported in the paper.
