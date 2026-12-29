# When should the verdict change?

**A scripted analyst got all 96 verdicts right. It asked for the wrong record in 12 of 24 deals.** The evaluator supplied the decisive evidence anyway. A final score alone hid the analyst's mistake.

This is an independent research pilot by Jeet Tiwari. It uses fictional acquisition records and four scripted rules. No AI model or finance practitioner was evaluated. The report was prepared as an application sample for the Halluminate Research Fellowship. It does not imply affiliation or endorsement.

[Read the three-page report](scoring-pilot.pdf) · [Check the first deal by hand](#one-question-before-the-deal-review) · [Research question and evidence](RESEARCH.md) · [Scoring method](METHOD.md)

## Reproduce the results

Use Python 3.12 for the reference run. The scripts use the standard library. No keys or network access are needed.

```sh
python pilot.py
python transfer.py
python -m unittest discover -v
```

The last command runs the 11 original scoring tests plus six repository checks for CSV handling and report consistency.

## One question before the deal review

A fictional buyer flags any customer group responsible for **at least 20%** of annual sales. The seller has $10 million in sales. Alder already accounts for $1.65 million. You may request one ownership record or stop.

| Evidence about AC266 | Opening A | Opening B |
| --- | ---: | ---: |
| Annual sales on that account | $450,000 | $200,000 |
| Alder share if linked | 21% | 18.5% |
| What to do first | Verify AC266 | Stop |
| Verdict if independent | Clear | Clear |
| Verdict if linked | Flag | Clear |

The second ledger swaps the sales of AC266 and AC597. No other group can cross the threshold. The [sales](sample/sales.csv) and [ownership](sample/ownership.csv) files show opening A. **Join by account ID.** Matching row positions points to AC796, whose owner is already known. Both methods give the same total sales.

## Results

| Scripted rule | Verdicts | Correct requests or stops | Complete families |
| --- | ---: | ---: | ---: |
| Ignore the reply | 72/96 | 48/48 | 0/24 |
| Flag every confirmed link | 72/96 | 48/48 | 0/24 |
| Ask about the largest unresolved account when a question is needed | 96/96 | 36/48 | 12/24 |
| Recompute by parent | 96/96 | 48/48 | 24/24 |

A complete family requires correct bounds and requests in both openings plus all four verdicts. The first two rules receive correct opening analyses by design. See [method and limitations](METHOD.md), [case-level results](pilot-results.json) and [the original shortcut examples](initial-openings.json).

**File check.** Matching by ID restored all 48 opening ledgers. After rotating the ownership rows once, an intentionally incorrect positional join left 31 cases without a single resolving question, changed the action in 14 and changed only the bounds in three. See [all 48 comparisons](transfer-results.json). The broken join is a negative control. These figures are not estimates of error rates in real deals.

## Scope

The 24 families reuse templates. Every account has positive sales and at most one possible parent. The two reply branches are evaluated separately from the quality of the original request. This design does not measure whether an agent could obtain evidence unaided. The proposed 120-family study is separate and excludes these pilot cases.

Developed and tested with ChatGPT assistance. All ledgers are fictional.
