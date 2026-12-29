"""Check what the requested record actually establishes, including unresolved cases."""
from collections import Counter
from itertools import product

from pilot import STOP, bounds, decide, families, validate

ESCALATE = "ESCALATE"
REPLIES = ("independent", "linked")


def branch(rows, action, reply):
    """Only the requested fact is observed. No reference target enters this function."""
    validate(rows)
    open_ids = {n for n, _, _, pending in rows if pending}
    if action in (STOP, ESCALATE):
        if reply != "none":
            raise ValueError("There is no seller reply without a request")
        if action == ESCALATE and oracle(rows)[1] != ESCALATE:
            raise ValueError("Escalation is reserved for cases outside the one-question study")
        fact = None
    elif action in open_ids and reply in REPLIES:
        fact = (action, reply == "linked")
    else:
        raise ValueError("Request one open account and specify a valid reply")
    lo, hi = bounds(rows, fact)
    sales = sum(x for _, x, _, _ in rows)
    verdict = "FLAG" if 5 * lo >= sales else "CLEAR" if 5 * hi < sales else "DEFER"
    return {"lower": lo, "upper": hi, "verdict": verdict}


def audit(rows, action):
    replies = ("none",) if action in (STOP, ESCALATE) else REPLIES
    return {r: branch(rows, action, r) for r in replies}


def oracle(rows):
    """Independent reference: enumerate all ownership worlds, then partition by reply."""
    validate(rows)
    ids = sorted(n for n, _, _, pending in rows if pending)
    total = sum(x for _, x, _, _ in rows)
    worlds = []
    for values in product((False, True), repeat=len(ids)):
        state = dict(zip(ids, values))
        groups = Counter()
        for n, amount, parent, pending in rows:
            key = ("account", n) if pending and not state[n] else ("group", parent)
            groups[key] += amount
        worlds.append((state, max(groups.values())))

    def summarize(amounts):
        possible = {x * 5 >= total for x in amounts}
        verdict = "DEFER" if len(possible) > 1 else "FLAG" if True in possible else "CLEAR"
        return dict(lower=min(amounts), upper=max(amounts), verdict=verdict)

    start = summarize([x for _, x in worlds])
    by_action = {STOP: {"none": start}}
    for n in ids:
        by_action[n] = {r: summarize([x for s, x in worlds if s[n] == linked])
                        for r, linked in zip(REPLIES, (False, True))}
    resolving = [n for n in ids if {item["verdict"] for item in by_action[n].values()}
                 == {"FLAG", "CLEAR"}]
    if start["verdict"] != "DEFER":
        correct = STOP
    elif len(resolving) == 1:
        correct = resolving[0]
    else:
        correct = ESCALATE
        by_action[ESCALATE] = {"none": start}
    return start, correct, by_action


def grade(rows, submission):
    """One shared commitment plus every applicable reply. Grade observable fields only."""
    start, expected, keys = oracle(rows)
    if not isinstance(submission, dict) or set(submission) != {"lower", "upper", "action", "answers"}:
        raise ValueError("Expected lower, upper, action and answers")
    action, answers = submission["action"], submission["answers"]
    if not isinstance(action, str) or action not in keys or not isinstance(answers, dict):
        raise ValueError("Invalid action or answer object")
    if set(answers) != set(keys[action]) or any(
            v not in ("FLAG", "CLEAR", "DEFER") for v in answers.values()):
        raise ValueError("Missing, extra or invalid reply")
    if any(type(submission[k]) is not int for k in ("lower", "upper")):
        raise ValueError("Bounds must be integer dollars")
    scores = {k: submission[k] == start[k] for k in ("lower", "upper")}
    scores["action"] = action == expected
    for r, result in keys[action].items():
        scores[r] = answers[r] == result["verdict"]
    eligible = expected != ESCALATE
    return {"checks": scores, "eligible": eligible, "pass": all(scores.values()) if eligible else None}


def replay():
    """Use the existing pilot commitments and vary only the available information."""
    results = {p: {"settled_openings": 0, "settled_families": 0}
               for p in ("largest", "recompute")}
    totals = Counter()
    unresolved = []
    for family, _, pair in families():
        complete = dict.fromkeys(results, True)
        for pos, rows in enumerate(pair, start=1):
            totals["openings"] += 1
            _, expected, keys = oracle(rows)
            if expected == ESCALATE:
                raise ValueError("Unexpected excluded pilot case")
            for action, replies in keys.items():
                if audit(rows, action) != replies:
                    raise ValueError("Direct and exhaustive calculations disagree")
                totals["actions"] += 1
                totals["branches"] += len(replies)
            for policy, counts in results.items():
                question = decide(rows, policy)[2]
                outcomes = keys[question]
                settled = all(item["verdict"] != "DEFER" for item in outcomes.values())
                counts["settled_openings"] += int(settled)
                complete[policy] &= settled
                if not settled:
                    unresolved.append(dict(family=family, opening=pos, rule=policy,
                                           asked=question, needed=expected, outcomes=outcomes))
        for policy in results:
            results[policy]["settled_families"] += int(complete[policy])
    return dict(coverage=dict(totals), policies=results, unresolved=unresolved)
