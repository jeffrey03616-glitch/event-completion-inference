# Data dictionary and provenance

[Back to overview](../README.md) · [Primary answers](historical.csv) · [Supplementary answers](variants.csv) · [SHA-256 fingerprints](sources.csv)

## What one row means

One row records the label returned for one benchmark item, in one batch, under one prompt. The combination of `run`, `arm` and `item_id` is unique.

| Column | Meaning |
|:--|:--|
| run | Round and arrangement. R3.2 is the second arrangement in round 3. |
| arm | BASE or STOP in the primary table. OBSTACLE or NARROW in the supplement. See the [stored headers](../prompts/). |
| form | Original batch identifier. Each batch contains 100 rows, 25 from each condition. |
| row | Three-digit position within a form, from 001 through 100. Preserve as text. |
| item_id | Identifier from the published benchmark. The first letter is the condition. |
| target | Published reference label, one of True, False and Unknown. |
| answer | Saved response label using the same three values. |

Join on `run` and `item_id` to compare two prompts. Their form identifiers differ. The complete ordered lists of item IDs within matched forms agree. The primary comparison contains 400 distinct items, 1,600 matched positions and 3,200 answers. The supplement adds one prompt per round for 1,600 further answers on those same 400 items. Two rounds reuse both arrangements. Each series of 100 rows came from one batch, so rows can also share context.

## How the records were obtained

The reference is [imperfectiveNLI.json at a pinned revision](https://github.com/boleima/ImperfectiveParadox/blob/938ef893c3368f3a597e6add2cfebdad02fddebf/data/imperfectiveNLI.json). The local copy used for matching is named `ma.json`. The [manifest](sources.csv) records fingerprints for the external files and the two CSV files and four prompt headers included here.

| Round | Private archive and prefix | Mapping | Inputs and saved outputs |
|:--|:--|:--|:--|
| R3 | Peer_Research_Archive.zip, peer_research/gpt/transfer/ | key.csv | forms/*.txt and forms/*.out |
| R5 | Event_Inference_Round_5.zip, Event_Inference_Round_5/ | full/key.csv | dispatch/*.txt and replies/*.out |

The extraction puts BASE and STOP in the primary table. OBSTACLE in R3 and NARROW in R5 go into a second table with the same columns. It compares every form row with the published premise and hypothesis, checks the target against the reference and matches each response to its row number. It stores each distinct prompt header up to the column heading, with outer whitespace removed and one final newline. It omits the benchmark sentences. Records are sorted by run, arm, form and row and encoded in UTF-8 with LF line endings.

For a source-level check, keep all external files outside this project. Place the two original ZIP files alongside `ma.json` or its original subpath `White_Replication/data/ma.json`. Run `python3 scripts/verify_sources.py DIRECTORY` with that directory. Recomputing the tables and figure does not require those archives.

## Output fields

- [by_condition.csv](../results/historical/by_condition.csv) gives the sample size, matches and label counts for each run, prompt and group.
- [paired_changes.csv](../results/historical/paired_changes.csv) counts gains, losses, unchanged labels and switches between two non-target labels. A two-letter code gives BASE first and STOP second. For example, UF means Unknown became False. The nine codes partition the paired positions.
- [stability.csv](../results/historical/stability.csv) counts unique items per group. An item can have the same answer on every presentation while missing the key every time. Compare `consistent_label` with `correct_all_four`.
- [variants.csv](../results/historical/variants.csv) compares each additional prompt against STOP within its own round. Gains indicate that only the additional prompt matched. Losses indicate that only STOP matched. Rows labeled all sum groups A–D and should be excluded when adding group counts.

## Reproducibility boundary

The analysis can be recreated from the saved labels. The exact original model build and full generation settings remain unverified. The inputs do not support recreating an identical model session. Keep private archives, logs, correspondence and evaluation materials out of Git. Check source permissions before any change in visibility.
