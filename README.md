# One question left

A seller has **$10 million in sales**. The buyer flags any customer group at **20% or more**. You can check one ownership record. Which one would you ask for?

[![When should AI ask for more evidence? Only AC266 could lift Alder to 21%. If separate, no group can exceed 17%. When given only their chosen evidence, the two scripted rules could settle 12 versus 24 of 24 pairs.](guide/project-map.png)](guide/project-map.pdf)

[Read the map as text](guide/plan.md) · [Six-month plan](guide/project-map.pdf) · [Real filings](guide/field-notes.md) · [Research question](RESEARCH.md)

## Change one fact. Would you still ask?

<details>
<summary><strong>Swap the sales on AC266 and AC597.</strong> Do you still need a record?</summary>

**Stop and clear.** Alder could reach 18.5%, Birch 19.5% and Cedar 16.5%. Even if the seller confirms every link, the largest group stays below 20%. [Check packet 23](episode/README.md#five-packets-one-policy).

</details>

<details>
<summary><strong>Reduce AC266 to $350,000.</strong> Move the other $100,000 to an unrelated small account.</summary>

**Still ask about AC266.** A confirmed link brings Alder to exactly $2 million. The policy includes 20%, so confirmation means flag. A denial still means clear.

</details>

<details>
<summary><strong>Raise AC557 to $950,000.</strong> Take $350,000 from AC259. Can one record settle the deal?</summary>

**Escalate.** Cedar can now reach 20% and Alder can still reach 21%. Confirmation of either link is enough to flag. A denial leaves the other group unresolved. [Inspect packet 64](episode/README.md#five-packets-one-policy).

</details>

## Why the question matters

The original grader supplied the decisive record no matter what the analyst asked for. Both scripted rules below got every final answer right. I then checked whether each rule’s chosen evidence was enough to settle both ledgers under every possible reply. This second score measures what the evidence proves.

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

Independent research pilot by Jeet Tiwari, prepared for a Halluminate Research Fellowship application with ChatGPT assistance. All deal records are fictional. The map separates a reported [exploratory check](guide/plan.md#exploratory-check) from the reproducible code. Held-out model testing and expert review are proposed work. No affiliation or endorsement is implied.
