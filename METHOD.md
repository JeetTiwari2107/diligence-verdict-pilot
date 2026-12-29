# When should the verdict change?

Two scripted rules got all 96 verdicts right when the evaluator supplied the decisive record. When each rule had to choose its own evidence, asking about the largest account settled 12 of 24 deal pairs. Checking which link could change the verdict settled all 24. This Python pilot uses synthetic ledgers. The proposed 120-family study is separate.

## Reproduce

Extract the folder and run with Python 3.10 or later, using only the standard library.

    python pilot.py
    python test_pilot.py
    python pilot.py --details

The first command prints four policy scores. The second checks the included results and the amount shortcut. The last prints all ledgers, answer keys and decisions. No credentials, network or installation are required. The scripts use fixed random seeds for repeatable examples. The saved data came from the Python version 3.12.14. If a runtime changes random sampling, use that version to compare exact rows.

## Scoring

Each of 24 families contains a decisive and a stable ledger. Each ledger has a saved commitment (lower bound in dollars, upper bound, requested account or STOP) and two verdicts in fixed order (independent, linked). The update is supplied regardless of the request so the experiment can measure these skills separately. Full credit requires two correct commitments and all four correct verdicts. The case IDs and answer keys here are public to the reader. This is a transparent scoring demonstration.

| Scripted policy | Correct verdicts / 96 | Correct requests / 48 | Both decisive answers / 24 | Both stable answers / 24 | Complete families / 24 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ignore | 72 | 48 | 0 | 24 | 0 |
| follow | 72 | 48 | 24 | 0 | 0 |
| largest | 96 | 36 | 24 | 24 | 12 |
| recompute | 96 | 48 | 24 | 24 | 24 |

- **ignore** and **follow** start with exact initial bounds and the correct request. The first keeps the lower-bound decision. The second flags precisely when the seller confirms the link.
- **largest** and **recompute** both recalculate after the forced update. The former requests the largest pending account if the initial verdict is unsettled. The latter checks which account resolves it. Both stop when the bounds already settle the decision.
- Every row is an account ID, a positive integer amount in dollars, a name for the confirmed or possible parent, and a Boolean for unresolved status. An unresolved account can be independent or grouped with the named parent. Flag a group at or above one fifth of sales.

## Checks and limits

The reference exhaustively assigns all unresolved accounts. A second method computes the minimum largest group by keeping unresolved accounts separate, and the maximum by combining each with its possible parent. These bounds are exact because amounts are positive, links are independent and each open account has only one possible parent besides itself. The method does not cover arbitrary ownership graphs.

The initial amount shortcut selects the unresolved $350,000 or $450,000 account. The archived original openings show 24/24 correct requests. The 12 revised pairs have the same IDs, pending flags, dollar amounts and positions within each pair but exchange the candidate parents of two accounts. The two correct requests differ. Any fixed rule reading only those unchanged fields can get at most one request right per pair. The original shortcut now gets 12/24. Every candidate parent has two known accounts to remove a separate clue. Other template shortcuts can exist.

The 24 families deliberately balance three counts of open links (3, 5 or 8), two control outcomes, two smaller candidate amounts and two locations of the decisive link. These are related examples. Scores are descriptive and reveal no real-world failure rates.

The test suite compares exhaustive and direct scoring, checks the 20% equality boundary, relabeling, row order and scaling, and rejects malformed inputs and 480 corrupted submissions. It also checks 1,024 generated ledgers with 2–8 open links. Of these, 289 required one question, 356 always cleared, 28 always flagged and 351 had no single resolving question. The last group is excluded from the intended benchmark by design.

- pilot-results.json contains the revised ledgers, reference keys, policy outputs and aggregates.
- initial-openings.json contains the 24 decisive openings used for the earlier shortcut check.
- pilot.py and test_pilot.py contain the scorer, generators, rules and checks.


## Same sales, different row order

Run `python transfer.py` to repeat the controlled file test in the pilot supplement. It uses the built-in synthetic generator. The sample folder is a copy of its first decisive pair of CSV files, included for manual inspection. Sales rows are unchanged and ownership rows rotate by one. Join on account_id. On the original first opening this reconstructs AC266 as the question. A deliberately broken positional join produces AC796 even though the total remains $10 million.

transfer-results.json records both keys. A null positional result means the broken join made the case impossible to resolve with a single question. Across 48 ledgers the keyed join restores all original rows and keys. The positional join leaves 31 outside scope, changes the action in 14 and changes only the bounds in three. The program also rejects one omitted and one duplicate ownership row per opening. It checks the saved report on replay.

The broken join is an intentional negative control. No AI or practitioner was evaluated. The proposed alternate document layouts preserve all facts in the source files. They will test agent behavior in fresh sessions.
