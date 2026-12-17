# Reading the comparison

[Overview](../README.md) · [Run register](../evidence/runs.csv) · [Data dictionary](../data/README.md)

## Why the wording matters

Consider an invented example. “Rae was drawing a circle when she stopped to answer the door.” Did Rae finish drawing the circle during that episode? A reader could allow a return to the drawing or assume that the stop ended the episode. Now ask whether Rae did any drawing. The premise already supplies evidence for that weaker claim.

The experiment distinguishes events with an endpoint, called **accomplishments**, from **activities** that can be reported as having occurred without reaching a goal. Each has a condition with an interruption and a condition that leaves the outcome open.

| Group | What the hypothesis asks | Interruption mentioned | Published key |
|:--|:--|:--|:--|
| A | Was the goal reached? | Yes | False |
| B | Did the activity occur? | Yes | True |
| C | Was the goal reached? | No | Unknown |
| D | Did the activity occur? | No | True |

The published key defines the score. The score alone cannot tell us how a person would resolve the ambiguity. Read [Ma and Miyao](https://aclanthology.org/2026.acl-long.689/) for the task and the [bibliography](../report/references.bib) for work on the roles of context and world knowledge.

## Reading a paired result

Each comparison uses the same item in the same position in both prompts. In R5.2, Group A rose from 51 to 95 matches. That net gain of 44 combines **45 gains and one loss**. Looking only at the two totals would hide the exception.

| Item | Row | BASE form and answer | STOP form and answer | Key | Change |
|:--|--:|:--|:--|:--|:--|
| A_002 | 072 | a251 · Unknown | a880 · False | False | Gain |
| A_083 | 090 | a445 · False | a914 · True | False | Loss |

Run `python3 scripts/trace.py A_083` to see why this loss depends on the presentation. In the other three presentations both prompts returned True.

Across Group A the equal totals for True conceal one change in each direction between True and False. The other 158 changes all moved from Unknown to False, across 56 distinct items. The same item may contribute several times. The [stability table](../results/historical/stability.csv) counts each item once per prompt. In Group A, BASE matched on all four presentations for 39 of 100 items and STOP for 87.

## Wording sensitivity

The two historical rounds each included one additional instruction. The [supplementary answers](../data/variants.csv) are kept apart from the primary analysis. Each comparison below uses STOP as the starting point within the **same round and arrangement**.

| Run | Variant | A / 100 | Total / 400 | Net matches |
|:--|:--|--:|--:|--:|
| R3.1 | OBSTACLE | 90 → 95 | 384 → 388 | +4 |
| R3.2 | OBSTACLE | 91 → 95 | 384 → 388 | +4 |
| R5.1 | NARROW | 93 → 42 | 387 → 334 | -53 |
| R5.2 | NARROW | 95 → 41 | 388 → 335 | -53 |

[OBSTACLE](../prompts/obstacle.txt) explicitly tells the reader to assume a reported obstacle ended the attempt before an outstanding goal was reached. It also directs the reader to count any activity already performed. This offers substantial guidance about the distinction the benchmark tests.

[NARROW](../prompts/narrow.txt) adds one sentence to STOP. It says that an obstacle or equipment failure alone does not count as a reported stop. Group A accounts for most of the decline. The [full breakdown](../results/historical/variants.csv) gives both gains and losses for every group.

The variants appeared in different rounds. A direct comparison between OBSTACLE and NARROW would mix a change in wording with a change in round. These records are useful for checking sensitivity to the instructions. They cannot identify a best general-purpose prompt.

## The open test

Can a single short clarification preserve the distinction between reaching a goal and performing an activity, across different models, on all four conditions?

The following plan describes future evidence. The current records do not resolve the question.

1. **Develop separately.** Use fresh examples for all four conditions on multiple identified frontier models. Keep related versions of a scenario together. Exclude original benchmark text and answer keys from prompt selection.
2. **Choose and record the wording.** Compare a baseline and candidates under the same conditions. Inspect the weakest group and gains and losses in every group. Decide the selection rule, missing-answer handling and reporting criteria before looking at transfer results.
3. **Keep the choice fixed.** Record the exact prompt, settings, format and model versions. Apply the same text to the original 400 on frontier and small reasoning models. Record any unavoidable model-specific interface differences. Avoid tuning the text on these answers.
4. **Report what moves.** Show counts by model and group, every label transition, item-level consistency, failed requests and exclusions. Keep repeated presentations and related scenarios together when estimating uncertainty. Record earlier exposure to the benchmark.

A separate diagnostic could contrast explicit resumption, explicit non-resumption and silence about resumption. This would help distinguish sensitivity to what the text says from a tendency to choose a particular label. Keep such probes separate from the original benchmark.

## Scope of this release

The main totals cover BASE and STOP. OBSTACLE and NARROW appear only in the supplement. Prompt names identify the stored instructions. They do not designate a final prompt or a winning model. Independent development, cross-model replication and a causal interpretation remain open.
