# Event completion inference

**If an event stops, can we infer that it never finished?** This private workspace compares two ways of asking that question on the 400 English items from [Ma and Miyao (2026)](https://aclanthology.org/2026.acl-long.689/).

[Read the study design](docs/study.md) · [Check a number](evidence/claims.csv) · [Inspect the data](data/README.md) · [View the two-page worksheet](report/Event_Inference_Worksheet.pdf)

## What changed in the saved answers?

[BASE](prompts/base.txt) asks what follows from the stated facts in one episode. [STOP](prompts/stop.txt) adds a default. If the premise reports an interruption and says nothing about resuming, assume the event did not resume in that episode.

For interrupted events with a goal (Group A), **158 answers changed from Unknown to False**. The total number of True answers stayed at 20 under each prompt. A higher score can therefore reflect a different assumption about what happens after an interruption. Understanding of the event itself remains an open question.

![Group A. False rose from 211 to 369, Unknown fell from 169 to 11 and True stayed at 20 out of 400 judgments per prompt.](figures/group-a.svg)

## Matches with the published labels

Each cell reads **BASE → STOP**. Each group contains 100 items. R3 and R5 used the same two arrangements of the same items. The four rows are repeated measurements.

| Round and order | A · interrupted goal | B · interrupted activity | C · goal | D · activity | Total / 400 | Gains | Losses |
|:--|--:|--:|--:|--:|--:|--:|--:|
| R3.1 | 59 → 90 | 97 → 99 | 96 → 96 | 99 → 99 | 351 → 384 | 33 | 0 |
| R3.2 | 49 → 91 | 97 → 97 | 96 → 97 | 99 → 99 | 341 → 384 | 43 | 0 |
| R5.1 | 52 → 93 | 98 → 99 | 96 → 96 | 99 → 99 | 345 → 387 | 42 | 0 |
| R5.2 | 51 → 95 | 97 → 98 | 96 → 96 | 99 → 99 | 343 → 388 | 46 | 1 |

C and D do not mention an interruption. A gain means only STOP matched the key. A loss means only BASE matched. Inspect [all label counts](results/historical/by_condition.csv), [paired changes](results/historical/paired_changes.csv) and [consistency across runs](results/historical/stability.csv).

### What if the instruction changes?

A [separate comparison](docs/study.md#wording-sensitivity) keeps 1,600 additional answers visible. When the instruction explicitly excluded obstacles and equipment failures alone as evidence of stopping, matches fell by **53 of 400** in each R5 arrangement relative to STOP. The definition of an interruption matters for interpreting these scores.

**Scope.** The primary comparison and worksheet cover 3,200 saved answers in 32 batches. With the supplementary variants, the repository contains 4,800 answers in 48 batches on the same 400 items. The exact model build is unknown. Prior exposure to the benchmark makes these results exploratory. The [planned cross-model experiment](docs/study.md#the-open-test) still needs a separately developed, fixed prompt.

## Verify the numbers offline

Use Python 3.10 or later from the repository root. Only the standard library is needed. These commands read saved responses and make no network or model calls.

```sh
python3 scripts/check.py
python3 scripts/trace.py A_083
```

The first command checks the input fingerprints, tables, figure, headline counts and tests. The second traces the one loss across all four presentations. Try `A_002` for a gain. To rebuild the tables and figure, run `python3 scripts/replay.py`, `python3 scripts/variants.py` and `python3 scripts/figure.py`.

## Write from the evidence

| For this part of a report | Start here |
|:--|:--|
| Question and experimental controls | [Study design](docs/study.md) and [prompt headers](prompts/) |
| Data source and pairing | [Data dictionary](data/README.md) and [run register](evidence/runs.csv) |
| Results, exceptions and limits | [Evidence index](evidence/claims.csv) and [paired changes](results/historical/paired_changes.csv) |
| Personal interpretation and references | [Two-page worksheet source](report/main.qmd) and [bibliography](report/references.bib) |

To render the worksheet locally, run `quarto render report/main.qmd`. It recomputes the numbers independently in R and leaves room for the author's interpretation. Tested with Quarto 1.8.25, its bundled Typst, R 4.5.2, knitr and rmarkdown. The archived PDF is a snapshot. Fresh renders go to `report/main.pdf` and stay outside Git.

The [input manifest](data/sources.csv) identifies the source files. The original archives, benchmark sentences, private correspondence, credentials and unreleased evaluation material stay outside this repository.
