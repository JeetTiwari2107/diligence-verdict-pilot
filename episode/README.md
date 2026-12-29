# Northbank • how to run the exercise

**Start with the [buyer brief](room/BRIEF.md).** Use the [journal](room/journal.csv), [account register](room/register.csv) and [closing schedules](room/closing.csv) to make your own decision on packet 17. All data are fictional.

## Try a seller request

Run the commands from the repository root with Python 3.12. The sample works offline with the standard library.

```sh
python -m episode open 17
python -m episode ask 17 AC557 linked
python -m episode audit 17 AC266
python -m episode audit 23 STOP
python -m episode replay
```

- **open** reconciles the files. It excludes draft and out-of-period entries, applies one transfer schedule and shows the 16 account balances.
- **ask** shows the implications of one hypothetical reply. Use `linked` or `independent` for an open account. Use `none` after stopping or escalating.
- **audit** checks every possible answer to your chosen question. If the remaining assignments allow both verdicts, the correct response is DEFER.
- **replay** checks the original 48 openings for both scripted request policies and prints the 12 unresolved records. [Saved replay](replay.json)

This command-line exercise is stateless. Each invocation starts fresh. There is no model call or autonomous seller. The public files include the answers. They are for inspection and practice.

## Grade one worksheet

The [sample submission](worksheet.json) uses the largest open account. It gets the bounds and both conditional verdicts right. It fails the choice of record.

```sh
python -m episode grade 17 < episode/worksheet.json
```

In PowerShell use `Get-Content -Raw episode/worksheet.json | python -m episode grade 17`. The CLI prints JSON. A valid submission can have a failing score. Malformed input exits with an error. Each request must have exactly two answers. For STOP or ESCALATE, supply one answer under the key `none`.

<details>
<summary>Show the fully correct worksheet for packet 17</summary>

```json
{
  "lower": 1650000,
  "upper": 2100000,
  "action": "AC266",
  "answers": {
    "independent": "CLEAR",
    "linked": "FLAG"
  }
}
```

Lower and upper mean the smallest and largest possible sales of the biggest customer group, in whole dollars. The single action is shared by both branches. The file cannot prove when you made the choice. A live study must save the worksheet before exposing either reply. Free-text reasoning and citations are discussed separately.

</details>

## Five packets, one policy

<details>
<summary>Show all answers, including the exclusion case</summary>

| Packet | What changes | Possible largest group | Action | Reason |
| --- | --- | ---: | --- | --- |
| 17 | Base ledger | $1.65m–$2.10m | Ask AC266 | A link flags the seller. A denial clears the flag. |
| 23 | Move $250k from AC266 to AC597 | $1.65m–$1.95m | STOP | Every assignment clears. |
| 41 | Move $100k from AC266 to AC597 | $1.65m–$2.00m | Ask AC266 | Exactly 20% triggers the flag. |
| 58 | Move $350k from AC259 to AC880 | $2.00m–$2.45m | STOP | Every assignment flags. |
| 64 | Move $350k from AC259 to AC557 | $1.65m–$2.10m | ESCALATE | Either Alder or Cedar could independently trigger the flag. |

In packet 64 a confirmation of AC266 establishes a flag. A denial leaves Cedar able to reach exactly $2 million. Asking about AC557 has the corresponding problem. Neither question works under **both** replies. The grader reports `eligible: false` and `pass: null`. This exclusion cannot boost the pass rate.

The five versions are teaching examples. Packets 17 and 23 reconstruct the first existing deal pair. The other three are controls. None adds an independent deal to the pilot.

</details>

## How the layers connect

| Layer | Source | Evidence or failure condition |
| --- | --- | --- |
| Reconcile | [records.py](records.py) | Validate identifiers, aliases, dates, posted sales, number of accounts and closing transfer. |
| Decide | [Original rules](../pilot.py) | Commit bounds and an account or stop. The requested account determines what the analyst learns in this exercise. |
| Reveal | [evidence.py](evidence.py) | Limit the possible worlds to those consistent with the selected reply. No other link is disclosed. |
| Check | [Independent key](evidence.py) | Compare direct bounds with exhaustive ownership assignments. Reject missing replies and log unresolved decisions. |
| Reproduce | [Tests](test_episode.py) | Check equality, both stop directions, incorrect requests, exclusion, duplicate inputs and the saved replay. |

**Two different questions.** The [original experiment](../METHOD.md) always supplies the designated record, allowing a comparison of how scripted rules use the same evidence. This exercise asks whether the record each rule actually selected would be sufficient. It measures what can be established from the evidence. It does not measure a model's ability to find the right answer.

There are 48 openings and 256 possible account requests across them. Adding one STOP per opening yields 304 choices. Each account request has two replies. The stops have no reply. The resulting 512 + 48 = 560 branch checks concern this pilot alone. The future study has a separate count and a different design.

[Project map](../guide/project-map.pdf) · [Public filing examples](../guide/field-notes.md) · [Back to the challenge](../README.md#one-question-left)
