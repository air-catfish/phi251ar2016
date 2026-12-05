# Comparison on Pre-Socratics

Full note texts for the four lectures. Each file lists the models best first and
keeps the model text unchanged. This folder is for reading and evaluation, not
the main notes tree.

| # | Lecture | Best model | File |
| --- | --- | --- | --- |
| 1 | The Pre-Socratics: Milesians and Pythagoreans | `qwen3:8b` | [01-milesians-pythagoreans.md](01-milesians-pythagoreans.md) |
| 2 | The Pre-Socratics: Xenophanes and Heraclitus | `qwen3:8b` | [02-xenophanes-heraclitus.md](02-xenophanes-heraclitus.md) |
| 3 | The Eleatic Monists: Parmenides and Zeno | `qwen3-8b-16k` | [03-eleatics-parmenides-zeno.md](03-eleatics-parmenides-zeno.md) |
| 4 | The Pluralists and the Sophists | `qwen3:8b` | [04-pluralists-sophists.md](04-pluralists-sophists.md) |

## Model ranking (first four lectures)

Averages are over the first four lectures. The 25-lecture roadmap uses
`qwen3:8b` only.

| Rank | Model | Avg seconds | Avg words | Status | Why |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | `qwen3:8b` | 132.8 | 636 | ok | baseline, most complete overall |
| 2 | `qwen3-8b-16k` | 144.0 | 575 | ok | close second, wins lecture 3 |
| 3 | `llama3.1:8b` | 44.2 | 448 | ok | fastest, thinner notes |
| 4 | `command-r7b` | 51.0 | 401 | dropped | meta-commentary on all four lectures |

`qwen3:8b` is the overall best. `qwen3-8b-16k` is close and takes lecture 3.
`llama3.1:8b` is much faster but thinner. `command-r7b` was dropped.

## Dropped text

The `command-r7b` notes are restored from commit `8a89370` for evaluation only.
The main tree still has no `notes/command-r7b`, `logs/command-r7b` or
`gifs/command-r7b`.

## Method

Ranking uses the check facts and drop rules from the top-level README. The full
texts are unchanged. Only heading levels are shifted down so the note fits under
each model heading.
