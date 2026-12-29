"""Reconcile the fictional packet using the contract in room/BRIEF.md."""
import csv
import re
from collections import Counter
from datetime import date
from pathlib import Path

from pilot import validate

ROOM = Path(__file__).parent / "room"


def read_table(path, header):
    with path.open(encoding="utf8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != header.split():
            raise ValueError("Unexpected columns in " + path.name)
        seen = set()
        for row in reader:
            if None in row or any(not v or v.strip() != v for v in row.values()):
                raise ValueError("Missing or malformed field in " + path.name)
            key = row[reader.fieldnames[0]]
            if key in seen:
                raise ValueError("Duplicate key in " + path.name)
            seen.add(key)
            yield tuple(row.values())


def dollars(raw):
    if not re.fullmatch(r"-?(0|[1-9][0-9]{0,10})", raw):
        raise ValueError("Expected whole dollars")
    return int(raw)


def opening(packet, room=ROOM):
    codes, owners = {}, {}
    for code, name, parent, status in read_table(
            room / "register.csv", "billing_code account parent status"):
        if status not in {"known", "open"} or not re.fullmatch(r"AC[0-9]{3}", name):
            raise ValueError("Invalid ownership record")
        owner = (parent, status == "open")
        if owners.setdefault(name, owner) != owner:
            raise ValueError("Conflicting alias")
        codes[code] = name

    amounts, used, excluded = Counter(), [], []
    for line, stamped, status, code, raw in read_table(
            room / "journal.csv", "line_id date status billing_code usd"):
        if code not in codes or status not in {"posted", "draft"}:
            raise ValueError("Unknown billing code or posting status")
        day = date.fromisoformat(stamped)
        value = dollars(raw)
        if status != "posted" or day.year != 2025:
            excluded.append(line)
            continue
        amounts[codes[code]] += value
        used.append(line)
    if (len(used) != 17 or len(owners) != 16 or len(codes) != 17
            or set(owners) != set(amounts) or sum(amounts.values()) != 10_000_000):
        raise ValueError("Control count or sales reconciliation failed")

    schedules = {p: (a, b, dollars(x)) for p, a, b, x in read_table(
        room / "closing.csv", "packet source destination usd")}
    if packet not in schedules:
        raise ValueError("Unknown packet")
    a, b, x = schedules[packet]
    if x == 0:
        if (a, b) != ("NONE", "NONE"):
            raise ValueError("Invalid zero schedule")
    elif a == b or b not in amounts or a not in amounts or not 0 < x < amounts[a]:
        raise ValueError("Invalid closing transfer")
    else:
        amounts[a] -= x
        amounts[b] += x
    rows = tuple((n, amounts[n], *owners[n]) for n in sorted(amounts))
    validate(rows)
    return rows, dict(packet=packet, posted=len(used), excluded=excluded,
                      accounts=len(rows), net_usd=sum(amounts.values()),
                      transfer_usd=x)
