"""One public, synthetic case. No state, file writes, model access or network."""
import argparse
import csv
import json
import sys

from .records import opening
from .evidence import audit, branch, grade, replay


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError("Duplicate JSON key")
    return dict(items)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    modes.add_parser("replay", help="Reconcile all 48 pilot openings")
    for mode, help_text in [("open", "Show reconciled accounts"), ("ask", "Show one reply and its implications"),
                            ("audit", "Compare both possible replies"), ("grade", "Score a worksheet from stdin")]:
        cmd = modes.add_parser(mode, help=help_text)
        cmd.add_argument("packet", choices=["17", "23", "41", "58", "64"])
        if mode in ("ask", "audit"):
            cmd.add_argument("action")
        if mode == "ask":
            cmd.add_argument("reply", choices=["independent", "linked", "none"])
    args = p.parse_args()
    try:
        if args.mode == "replay":
            result = replay()
        else:
            rows, info = opening(args.packet)
            if args.mode == "open":
                result = dict(info=info, columns=["account", "net_usd", "parent", "open"], rows=rows)
            elif args.mode == "ask":
                result = dict(packet=args.packet, action=args.action, reply=args.reply,
                              implications=branch(rows, args.action, args.reply))
            elif args.mode == "audit":
                result = dict(info=info, action=args.action, outcomes=audit(rows, args.action))
            else:
                raw = sys.stdin.read(8193)
                if len(raw) > 8192:
                    raise ValueError("Worksheet exceeds 8192 characters")
                result = grade(rows, json.loads(raw, object_pairs_hook=unique))
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, csv.Error, RecursionError) as err:
        p.error(str(err))


if __name__ == "__main__":
    main()
