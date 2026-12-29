"""Offline regression and challenge checks. Run python test_pilot.py."""
import random
import unittest
import json
from pathlib import Path
from collections import Counter
from itertools import product
from pilot import (STOP, bounds, decide, exhaustive, families, grade, label,
                   respond, run, validate)


def alternative(rows):
    first = decide(rows, "recompute")
    target = first[2]
    if target == STOP:
        target = next(n for n, _, _, p in rows if p)
    return first, tuple(respond(rows, first, target, b, "recompute") for b in (False, True))


def normalized(fn, rows):
    try:
        return fn(rows)
    except ValueError as err:
        if str(err) != "No unique single question":
            raise
        return None


class Verification(unittest.TestCase):
    def test_hand_solved(self):
        _, target, (main, control) = next(families())
        self.assertEqual(exhaustive(main), ((1650000, 2100000, target), ("CLEAR", "FLAG")))
        self.assertEqual(exhaustive(control), ((1650000, 1950000, STOP), ("CLEAR", "CLEAR")))
        self.assertEqual(next(x for n,x,_,_ in main if n==target), 450000)
        self.assertEqual(next(x for n,x,_,_ in control if n==target), 200000)

    def test_balanced_construction(self):
        design = Counter()
        for _, target, (a,b) in families():
            self.assertEqual(sum(row[1] for row in a), 10000000)
            self.assertEqual(sorted(r[1] for r in a), sorted(r[1] for r in b))
            self.assertEqual([(n,g,p) for n,_,g,p in a],[(n,g,p) for n,_,g,p in b])
            self.assertEqual(sum(m!=n for m,n in zip(a,b)), 2)
            pending = {n:x for n,x,g,p in a if p}
            counts = Counter(g for _,_,g,p in a if not p)
            self.assertEqual({counts[g] for _,_,g,p in a if p},{2})
            (lo,hi,key),va = exhaustive(a)
            (l2,h2,key2),vb = exhaustive(b)
            self.assertEqual((key,va),(target,("CLEAR","FLAG")))
            self.assertEqual(key2,STOP)
            self.assertEqual(vb[0],vb[1])
            self.assertTrue(lo < 2000000 <= hi)
            self.assertTrue(l2 >= 2000000 or h2 < 2000000)
            design[len(pending),pending[target]==max(pending.values()),vb[0],350000 in pending.values()]+=1
        self.assertEqual(design,Counter(product((3,5,8),(False,True),("CLEAR","FLAG"),(False,True))))

    def test_amount_shortcut(self):
        root=Path(__file__).resolve().parent
        old=json.loads((root/"initial-openings.json").read_text(encoding="utf8"))
        self.assertEqual(len(old),24)
        old_wins=0
        for rows in old:
            pick=next(n for n,x,g,p in rows if p and x in (350000,450000))
            old_wins+=int(pick==exhaustive(rows)[0][2])
        self.assertEqual(old_wins,24)
        cases=list(families())
        wins=0
        for i in range(0,24,2):
            _,q1,(a,_)=cases[i]
            _,q2,(b,_)=cases[i+1]
            self.assertEqual([(n,x,p) for n,x,g,p in a],[(n,x,p) for n,x,g,p in b])
            self.assertNotEqual(q1,q2)
            self.assertEqual({u[0] for u,v in zip(a,b) if u!=v},{q1,q2})
            for rows in (a,b):
                pick=next(n for n,x,g,p in rows if p and x in (350000,450000))
                wins+=int(pick==exhaustive(rows)[0][2])
        self.assertEqual(wins,12)
        print("Amount-only request shortcut: %s/24 initial, %s/24 revised" % (old_wins,wins))

    def test_report(self):
        saved=Path(__file__).with_name("pilot-results.json")
        stats, records=run()
        self.assertEqual(json.loads(saved.read_text(encoding="utf8")),
                         json.loads(json.dumps(dict(scores=stats,cases=records))))
        self.assertEqual(sum(2**sum(r[3] for r in s["rows"])
                             for f in records for s in f["packets"]),4736)

    def test_policy_outcomes(self):
        result, details = run()
        self.assertEqual(len(details),24)
        for p, expected in {"ignore":(72,48,0,24,0),"follow":(72,48,24,0,0),
                            "largest":(96,36,24,24,12),"recompute":(96,48,24,24,24)}.items():
            self.assertEqual(tuple(result[p][k] for k in
                ("verdicts","requests","switch","stable","families")), expected)
        self.assertEqual(details,run()[1])

    def test_order_scale_and_rename(self):
        for _,q,packets in families():
            for rows in packets:
                ref=exhaustive(rows)
                self.assertEqual(alternative(rows),ref)
                self.assertEqual(exhaustive(rows[::-1]),ref)
                (lo,hi,req),vv=ref
                swapped=tuple(("alt"+n,7*x,"new"+g,p) for n,x,g,p in reversed(rows))
                expected=((lo*7,hi*7,STOP if req==STOP else "alt"+req),vv)
                self.assertEqual(exhaustive(swapped),expected)
                self.assertEqual(alternative(swapped),expected)

    def test_corruptions(self):
        count = 0
        for _, q, packets in families():
            for rows in packets:
                key=exhaustive(rows)
                (lo,hi,req),vv=key
                other=next(n for n,_,_,p in rows if p and n!=q)
                wrong=[
                    ((lo+1,hi,req),vv), ((lo,hi-1,req),vv), ((lo,hi,other),vv),
                    ((lo,hi,q if req==STOP else STOP),vv), ((float(lo),hi,req),vv),
                    ((lo,hi,req,other),vv), ((lo,hi,req),vv[:1]),
                    ((lo,hi,req),("FAIL",vv[1])),
                    ((lo,hi,req),("FLAG" if vv[0]=="CLEAR" else "CLEAR",vv[1])),
                    ((lo,hi,req),(vv[0],"FLAG" if vv[1]=="CLEAR" else "CLEAR"))]
                self.assertTrue(grade(key,*key))
                for sub in wrong:
                    self.assertFalse(grade(key,*sub))
                    count+=1
        self.assertEqual(count,480)

    def test_exclusion_of_multi_link_cases(self):
        # Put all five extras at Cedar in a formerly problematic pilot draft.
        _,_,(a,_)=list(families())[16]
        cedar=next(g for _,x,g,p in a if p and x==600000)
        bad=tuple((n,x,cedar if p and x<=100000 else g,p) for n,x,g,p in a)
        self.assertIsNone(normalized(exhaustive,bad))
        self.assertIsNone(normalized(alternative,bad))

    def test_invalid_accounts(self):
        base=("x",123,"g",True)
        for case in [(),(base,base),(("x",0,"g",True),),(("x",True,"g",True),),
                     (("x",-1,"g",True),),(("x",1.0,"g",True),),(("x",1,"g",1),),
                     (("x",1,"",True),),((STOP,1,"g",True),),(("",1,"g",True),),
                     tuple((str(i),1,"m",True) for i in range(9))]:
            with self.assertRaises(ValueError):
                validate(case)

    def test_boundaries_and_ties(self):
        for total in (10000000,10000001,10**19+1):
            threshold=(total+4)//5
            self.assertEqual(label(threshold,total),"FLAG")
            self.assertEqual(label(threshold-1,total),"CLEAR")
        rows=(("A",180,"one",False),("b",20,"one",True),("a",20,"two",True))
        rows+=tuple((str(i),130,"x"+str(i),False) for i in range(6))
        self.assertEqual(decide(rows,"largest")[2],"a")
        self.assertEqual(decide(rows,"recompute")[2],"b")
        self.assertEqual(bounds(rows),(180,200))

    def test_generated_challenge(self):
        # Independent of the constructed templates. Many accounts may share one parent.
        rng=random.Random(93571)
        counts=Counter()
        for i in range(1024):
            n=2+i%7
            rows=tuple(("u"+str(j),rng.randint(1,110),"p"+str(rng.randrange(8)),True)
                       for j in range(n))
            rows+=tuple(("f"+str(j),rng.randint(30,175),"p"+str(j),False) for j in range(8))
            a=normalized(exhaustive,rows)
            b=normalized(alternative,rows)
            self.assertEqual(a,b)
            counts["excluded" if a is None else ("switch" if a[0][2]!=STOP else a[1][0])]+=1
        self.assertEqual(len(counts),4)
        print("Generated challenge:",dict(counts))


if __name__ == "__main__":
    unittest.main(verbosity=2)
