# The project, from the ledger to a benchmark

[Download the two-page project map](project-map.pdf) · [Open the worked example](../RESEARCH.md)

## Read the map

The buyer flags a group at 20% or more of $10 million in annual sales. The largest group can account for 16.5% to 21% of sales. The amber band crosses the 20% cutoff. The table gives each group’s maximum.

| Group | Confirmed | Open account | Maximum |
| --- | ---: | --- | ---: |
| Cedar | $1.05m | AC557 adds $600,000 | 16.5% |
| Alder | $1.65m | AC266 adds $450,000 | 21% |
| Birch | $1.50m | AC597 adds $200,000 | 17% |

Verify AC266. If linked to Alder, flag at 21%. If separate, clear because the maximum falls to 17%. Checking the largest open account instead leaves both outcomes possible. The decision-aware rule could settle 24 of 24 pairs.

## What runs today

1. **Reconcile sales.** Combine the journal and ownership register by ID. Apply credits and the reporting cutoff. Verify the $10 million total.
2. **Choose one record.** Bound the largest group's sales. Ask a question if either reply would settle the flag in opposite directions. Stop if the decision is already known. Escalate if one question cannot resolve it.
3. **Test both replies.** Evaluate confirmation and denial on separate copies. Compare the original fixed evidence test with the requested evidence test.
4. **Check the verdict.** Grade the bounds, choice and both replies separately. Identify the first incorrect worksheet field without guessing how an analyst reached it.

The scripted largest-account rule scored 96/96 verdicts with the decisive evidence supplied. When limited to its own choices, it could settle both ledgers in only 12/24 deal pairs. [Inspect every failure](../episode/replay.json).

## Exploratory check

A separate exploratory summary from Dot reported that two tool-assisted models each chose correctly on the same 28 openings under both prompts. Each batch covered 12 pairs and four escalation controls. With no observed errors in either condition, this small comparison could not distinguish the prompts. The raw runs were unavailable for independent review. This observation motivates harder development cases and is excluded from the reproducible pilot and planned estimates.

## What I would build over six months

| Month | Work | Reviewable output |
| --- | --- | --- |
| 1 | Agree on the buyer rule and check boundary cases with two practitioners. | Six hand-checked families, timing measurements and a rulebook. |
| 2 | Build two key calculations, test corrupted submissions and measure replay noise. | 18 development families, working grader and failure report. |
| 3 | Compare two models with and without an instruction to consider both possible replies. | 30 development families × 4 paths × 2 models × 2 prompts × 3 repetitions = 1,440 runs. |
| 4 | Finalize an independent set of 90 families. Reformat 20 of those cases without changing their facts. | 120 families total. Freeze source splits, labels, exclusions, settings and the analysis. |
| 5 | Run three models across original and reformatted files. | 8,640 core runs, including the midpoint, and 1,440 additional format runs. |
| 6 | Reproduce tables from logs and account for missing or malformed outputs. | A replayable grader, model comparisons, failure analysis and a paper draft for review. |

The measured unit is a family, with two openings and four graded decisions. The primary comparison uses only the 90 original held-out families. Alternate layouts are repeated presentations. They do not increase the independent sample size. The target is a 10 percentage-point increase in complete passes with equal budgets. [Analysis and limitations](../RESEARCH.md#what-would-change-my-mind)

All application examples are excluded from the planned evaluation. Baseline model runs and expert review remain future work. In the proposed study each agent will receive only the record it requested. A STOP decision gets two isolated continuations with no new evidence. The [development checks](../RESEARCH.md#what-the-agent-actually-sees) will test how much supplying the decisive record changes the score.
