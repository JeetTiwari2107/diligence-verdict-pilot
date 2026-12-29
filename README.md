# One question left

A seller has **$10 million in sales**. The buyer flags any customer group at **20% or more**. You can check one ownership record. Which one would you ask for?

[![Project map. Reconcile account sales, choose one record, test both replies and grade the decision. A scripted rule got 96 of 96 verdicts right but requested the wrong record in 12 of 24 deals.](guide/project-map.png)](guide/project-map.pdf)

[Read the map as text](guide/plan.md) · [Six-month plan](guide/project-map.pdf) · [Real filings](guide/field-notes.md) · [Research question](RESEARCH.md)

## Pick a record to reveal the outcome

| Customer group | Confirmed sales | Account awaiting verification |
| --- | ---: | ---: |
| Cedar | $1,050,000 | AC557 · $600,000 |
| Alder | $1,650,000 | AC266 · $450,000 |
| Birch | $1,500,000 | AC597 · $200,000 |

<details>
<summary><strong>Ask about AC557</strong> · the largest open account</summary>

Even if the seller confirms the link, Cedar reaches only **16.5%**. If the seller denies it, Cedar stays at 10.5%. Either way, Alder could still reach 21%. You used the question and still have to **defer**.

</details>

<details>
<summary><strong>Ask about AC266</strong> · the account linked to Alder</summary>

**This is the decisive record.** The answer settles the flag either way.

- If confirmed, Alder reaches **21%**. Flag the seller.
- If denied, no group can exceed **17%**. Clear the flag.

Now [swap the sales on AC266 and AC597](episode/room/closing.csv). Alder can reach only 18.5% and Birch 19.5%. The same missing ownership fact no longer matters. Stop without asking.

</details>

<details>
<summary><strong>Ask about AC597</strong> · the smallest open account</summary>

A confirmation brings Birch to **17%**. A denial leaves it at 15%. Neither rules out Alder reaching 21%. You have more information but still have to **defer**.

</details>

<details>
<summary><strong>Stop now</strong> · no confirmed group reaches 20%</summary>

The biggest group could be anywhere from **16.5% to 21%**. The confirmed ledger alone cannot rule out a flag. [Try packet 23](episode/README.md#five-packets-one-policy) for a case where stopping is correct.

</details>

## Why the question matters

The original grader supplied the decisive record no matter what the analyst asked for. Both scripted rules below got every final answer right. I replayed each deal using only the record each rule chose.

| Scripted rule | Correct verdicts with evidence supplied | Deal pairs settled by its own choices |
| --- | ---: | ---: |
| Ask about the largest open account when needed | 96 / 96 | 12 / 24 |
| Check which link could change the decision | 96 / 96 | 24 / 24 |

[See the 12 failures](episode/replay.json) · [Read the pilot report](scoring-pilot.pdf) · [Check the original four rules](METHOD.md) · [Inspect the scores](pilot-results.json)

## Try it locally

From the repository root, use Python 3.12 with the standard library. No network, API key or model is needed.

```sh
python -m episode audit 17 AC266
python -m episode replay
python -m unittest discover -v
```

[Run the full exercise](episode/README.md) · [Inspect the deal files](episode/room/BRIEF.md) · [Trace a broken spreadsheet join](transfer-results.json)

Independent research pilot by Jeet Tiwari, prepared for a Halluminate Research Fellowship application with ChatGPT assistance. All deal records are fictional. Model testing and expert review are proposed work. No affiliation or endorsement is implied.
