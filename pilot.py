"""When should the verdict change? A transparent, offline scoring demonstration.
Python 3.10+, standard library only. All amounts are whole US dollars.
Run python pilot.py for the scorecard or python pilot.py --details for the cases.
"""
from collections import Counter
from itertools import product
import json
import random
import sys

STOP = "STOP"
POLICIES = ("ignore", "follow", "largest", "recompute")


def validate(rows):
    """A row is (account, amount, possible parent group, unresolved boolean).
    Unresolved accounts either join that parent or stay independent.
    Confirmed accounts always belong to their listed parent.
    """
    seen = set()
    for name, amount, parent, pending in rows:
        if (type(name) is not str or not name or name == STOP or name in seen
                or type(amount) is not int or amount <= 0
                or type(parent) is not str or not parent or type(pending) is not bool):
            raise ValueError("Malformed or duplicate account")
        seen.add(name)
    if not 1 <= sum(row[3] for row in rows) <= 8:
        raise ValueError("Expected one to eight open accounts")


def label(amount, total):
    return "FLAG" if 5 * amount >= total else "CLEAR"


def exhaustive(rows):
    """Reference from every admissible ownership assignment."""
    validate(rows)
    ids = sorted(n for n, _, _, p in rows if p)
    total = sum(x[1] for x in rows)
    worlds = []
    for bits in product((False, True), repeat=len(ids)):
        status = dict(zip(ids, bits))
        sales = Counter()
        for n, amount, parent, pending in rows:
            owner = ("solo", n) if pending and not status[n] else ("group", parent)
            sales[owner] += amount
        highest = max(sales.values())
        worlds.append((status, highest, label(highest, total)))
    lo = min(x[1] for x in worlds)
    hi = max(x[1] for x in worlds)
    if len({v for _, _, v in worlds}) == 1:
        return (lo, hi, STOP), (worlds[0][2],) * 2
    eligible = []
    for account in ids:
        outcomes = [{v for state, _, v in worlds if state[account] == b}
                    for b in (False, True)]
        if all(len(s) == 1 for s in outcomes) and outcomes[0] != outcomes[1]:
            eligible.append((account, tuple(next(iter(s)) for s in outcomes)))
    if len(eligible) != 1:
        raise ValueError("No unique single question")
    account, verdicts = eligible[0]
    return (lo, hi, account), verdicts


def bounds(rows, reply=None):
    """Second method. With positive sales and an independent option,
    separating every undecided account minimizes the largest group.
    Linking them all simultaneously realizes its maximum.
    """
    minimum, maximum = {}, {}
    for n, amount, parent, pending in rows:
        known = reply is not None and n == reply[0]
        group = ("parent", parent)
        solo = ("independent", n)
        low = group if not pending or (known and reply[1]) else solo
        high = solo if known and not reply[1] else group
        minimum[low] = minimum.get(low, 0) + amount
        maximum[high] = maximum.get(high, 0) + amount
    return max(minimum.values()), max(maximum.values())


def decide(rows, policy):
    validate(rows)
    if policy not in POLICIES:
        raise ValueError("Unknown policy")
    lo, hi = bounds(rows)
    cutoff = (sum(x[1] for x in rows) + 4) // 5
    if hi < cutoff or lo >= cutoff:
        return lo, hi, STOP
    pending = [(n, x) for n, x, _, p in rows if p]
    if policy == "largest":
        return lo, hi, min(pending, key=lambda t: (-t[1], t[0]))[0]
    questions = [n for n, _ in pending if
                 bounds(rows, (n, False))[1] < cutoff <= bounds(rows, (n, True))[0]]
    if len(questions) != 1:
        raise ValueError("No unique single question")
    return lo, hi, questions[0]


def respond(rows, committed, account, linked, policy):
    """Seller update is imposed by the experiment regardless of request."""
    if policy == "follow":
        return "FLAG" if linked else "CLEAR"
    floor = committed[0] if policy == "ignore" else bounds(rows, (account, linked))[0]
    return "FLAG" if floor >= (sum(r[1] for r in rows) + 4) // 5 else "CLEAR"


def grade(reference, committed, verdicts):
    """One pre-reply record per opening, then independent and linked verdicts."""
    if (type(committed) is not tuple or len(committed) != 3
            or any(type(t) is not int for t in committed[:2])
            or type(committed[2]) is not str
            or type(verdicts) is not tuple or len(verdicts) != 2
            or any(type(v) is not str or v not in ("CLEAR", "FLAG") for v in verdicts)):
        return False
    return (committed, verdicts) == reference


def families():
    """12 twin pairs. Each twin has the same account IDs, amounts and order.
    Only the candidate parent links of X and Z are exchanged in the switch packet.
    """
    for idx, (count, stable_flag, small, biggest) in enumerate(
            product((3, 5, 8), (False, True), (False, True), (False, True)), 1):
        # Units here are $10,000. Split Alder's known base to allow a stable FLAG swap.
        data = [("A1", 125, "Alder", False), ("A2", 40, "Alder", False),
                ("B", 110, "Birch", False), ("C", 65, "Cedar", False),
                ("G", 85, "Grove", False), ("J", 20, "Juniper", False),
                ("X", 35 if small else 45, "Cedar" if biggest else "Alder", True),
                ("Y", 20, "Birch", True), ("Z", 60, "Alder" if biggest else "Cedar", True)]
        for k in range(count - 3):
            data.append(("M"+str(k), 6+k, "Cedar" if k < 3 else "Grove", True))
        # Reserve a second $400k confirmed account for each of the other
        # candidate parents so the number of confirmed rows is uninformative.
        balance = 1000 - 120 - sum(t[1] for t in data)
        for k in range(4):
            data.append(("F"+str(k), balance//4 + int(k < balance%4), "Firm"+str(k), False))
        # Reassign IDs and names by twin pair, not by outcome.
        twin = (idx+1)//2
        rng = random.Random(8100 + twin)
        codes = rng.sample(range(100, 999), len(data))
        names = {t[0]: "AC" + str(c) for t, c in zip(data, codes)}
        extra_codes = iter(rng.sample(sorted(set(range(100,999)) - set(codes)), 3))
        for group in ("Birch","Cedar","Grove"):
            name = group + "-second"
            data.append((name,40,group,False))
            names[name] = "AC" + str(next(extra_codes))
        owners = sorted({t[2] for t in data})
        aliases = dict(zip(owners, rng.sample(owners, len(owners)))) if twin > 1 else dict(zip(owners, owners))
        rng.shuffle(data)
        target = "Z" if biggest else "X"
        change = ("A2", "G") if stable_flag else (target, "J" if biggest else "Y")
        amounts = {n: x for n, x, _, _ in data}
        pairs = []
        for step in range(2):
            if step:
                a, b = change
                amounts[a], amounts[b] = amounts[b], amounts[a]
            pairs.append(tuple((names[n], amounts[n]*10000, aliases[g], p) for n, _, g, p in data))
        yield idx, names[target], tuple(pairs)


def run():
    results = {p: Counter() for p in POLICIES}
    details = []
    for idx, target, pair in families():
        refs = [exhaustive(rows) for rows in pair]
        if refs[0][0][2] != target or refs[1][0][2] != STOP:
            raise ValueError("Incorrect family construction")
        records = []
        for i, rows in enumerate(pair):
            records.append(dict(rows=rows, key=refs[i], outputs={}))
        for p in POLICIES:
            scores = results[p]
            good = []
            for i, rows in enumerate(pair):
                commitment = decide(rows, p)
                answers = tuple(respond(rows, commitment, target, b, p) for b in (False, True))
                initial, expected = refs[i]
                scores["verdicts"] += sum(a == b for a, b in zip(answers, expected))
                scores["requests"] += int(commitment[2] == initial[2])
                scores["stable" if i else "switch"] += int(answers == expected)
                good.append(grade(refs[i], commitment, answers))
                records[i]["outputs"][p] = dict(before=commitment, after=answers)
            scores["families"] += int(all(good))
        details.append(dict(family=idx, update_account=target, packets=records))
    return results, details


if __name__ == "__main__":
    result, cases = run()
    if sys.argv[1:] == ["--details"]:
        print(json.dumps(cases, indent=2))
    else:
        print("policy       verdict/96   request/48   switch/24   stable/24   full/24")
        for p, score in result.items():
            print(f"{p:12} {score['verdicts']:10} {score['requests']:12}"
                  f" {score['switch']:11} {score['stable']:11} {score['families']:9}")
