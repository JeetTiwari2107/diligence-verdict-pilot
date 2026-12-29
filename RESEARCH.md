# Would you ask the seller the right question?

Suppose an acquisition team can ask the seller for one ownership record. Which record could settle a customer concentration flag? In some deals the team already has enough information to stop.

An evaluator can give two analysts exactly the same evidence and compare how they use it. That design creates a blind spot if the evaluator only scores the final decision. An analyst may benefit from evidence it would never have asked for.

## An example you can check without Python

The fictional buyer flags any customer group with at least $2 million of the seller's $10 million in annual sales. Match the [sales ledger](sample/sales.csv) to the [ownership register](sample/ownership.csv) by account ID. Add together confirmed accounts, then check what each unresolved account could change.

| Parent | Confirmed accounts | Confirmed sales | Possible addition | Maximum |
| --- | --- | ---: | ---: | ---: |
| Alder | AC447 + AC880 | $1,650,000 | AC266 · $450,000 | $2,100,000 |
| Birch | AC986 + AC326 | $1,500,000 | AC597 · $200,000 | $1,700,000 |
| Cedar | AC892 + AC104 | $1,050,000 | AC557 · $600,000 | $1,650,000 |

Each remaining group stays below the cutoff. The largest open account, AC557, cannot settle the decision. **Ask about AC266.** A confirmed link takes Alder over the cutoff. If the account is independent, clear the flag.

Now exchange the dollar amounts on AC266 and AC597. Alder can reach $1.85 million and Birch can reach $1.95 million. The sales total and the list of missing records stay the same. Neither reply can affect the outcome, so stop.

## What the experiment separates

1. **Reconciliation.** Can the analyst calculate the lowest and highest possible sales of the largest group?
2. **Evidence selection.** Can it identify the single question that settles the flag, or stop if the answer is already known?
3. **Evidence use.** Does it give the correct verdict under both possible replies, even when the answer should stay the same?

The [scorer](pilot.py) records the request before supplying the designated evidence to every rule. This isolates the last two skills. It also means that 96 correct verdicts cannot be interpreted as 96 successful end-to-end investigations.

The largest-account rule gets 36 of 48 opening actions right. That includes all 24 stops. Among the 24 openings requiring a question, it chooses the right record only 12 times. A rule that recomputes concentration by parent solves all 24. Both rules then get the same 96 verdicts right. The [case records](pilot-results.json) show the decisions side by side.

## Why this question fits financial agent evaluation

- [DealTrace, definition on page 14](https://aclanthology.org/2026.finnlp-1.52.pdf#page=14) tracks which reconciliation discrepancies reappear by identifier in the recommendation. Here the matched cases establish whether a finding should affect one specified decision.
- [Westworld Finance Diligence Bench](https://www.halluminate.ai/blog/due-diligence-bench) investigates errors across acquisition work, including reconciliation. The [two-file experiment](transfer.py) shows why checking just the sales total can miss a broken account mapping.
- [Custodes](https://www.halluminate.ai/blog/qa-benchmark) studies errors in evaluation tasks and grading. An early version of this pilot had its own shortcut. An amount-only rule found the right account in all 24 decisive openings. Changing the possible parents while pairing identical amounts cut this to 12. The [regression test](test_pilot.py) preserves both results.
- [CheckList](https://aclanthology.org/2020.acl-main.442/) motivates tests of when outputs should stay fixed or change. [Value of Information](https://arxiv.org/abs/2601.06407) studies when an agent should seek clarification. This pilot combines those questions in a narrow setting with an exact answer key.

[RealFin](https://aclanthology.org/2026.findings-acl.1255/) probes missing financial premises. [SAGE-Agent](https://aclanthology.org/2026.findings-acl.2028/) examines how agents choose clarifying questions. My test pairs two deals with the same missing links. Only one needs an answer. I can compute exactly which request would settle that deal under both replies.

## What the agent actually sees

The [scripted replay](episode/replay.json) checks information sufficiency by enumerating possible replies. The proposed model study goes a step further.

1. Save the agent’s sales bounds and request before releasing anything. Hide future replies and answer keys from the file tools.
2. Branch from that saved state. For a request, reveal only the chosen record, confirmed in one copy and denied in the other. After STOP, run two isolated continuations without new facts. Neither sees the other.
3. Score FLAG, CLEAR or DEFER against all ownership assignments still possible. If the evidence cannot settle the flag, DEFER is correct for that step. It cannot rescue a wrong request on the full score.

On 12 development families I will also supply the preselected evidence after the same commitment. This diagnostic asks how many poor choices a fixed-evidence test would hide. It uses the development allowance and sits outside the 10,080 scored runs. If both prompts already solve compact cases, I will test richer records with aliases, credits and dated ownership changes before freezing the evaluation. I will report any remaining ceiling and null results.

## What would change my mind?

The planned follow-up would compare ordinary review with an instruction to test both possible seller replies before making a request. The target is a 10 percentage-point gain in complete-family passes under equal budgets. A family includes both openings and all four verdicts. The planned analysis averages over repetitions and models within each held-out family before comparing conditions.

Of 120 new families, 30 are for development and 90 for the primary evaluation. A second presentation of 20 held-out families would test sensitivity to file layout. Those repeats provide no extra independent deals. If a 95% interval for the paired improvement crosses 10 points, the target remains unresolved. If the upper endpoint is below 10, the target is missed.

These are proposed experiments. The current pilot uses related templates, positive sales, independent ownership links and a fictional policy. Its answer keys are public, so the pilot cases will stay out of the future study. The results cannot establish how often a human or an AI agent makes these mistakes.
