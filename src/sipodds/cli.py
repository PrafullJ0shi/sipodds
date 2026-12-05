"""Command line interface: sipodds search | odds | goal | export."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .nav import fetch, search
from .goal import plan
from .sim import every_start, fd_effective, summarise

HORIZONS = (3, 5, 7, 10)


def inr(x: float) -> str:
    """Indian digit grouping: 1234567 -> 12,34,567."""
    s = f"{round(x):d}"
    neg = s.startswith("-")
    s = s.lstrip("-")
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return ("-" if neg else "") + "Rs " + s


def pct(x: float) -> str:
    return f"{x * 100:+.1f}%"


def cmd_search(a) -> int:
    hits = search(a.query)
    if a.direct:
        hits = [h for h in hits if "direct" in h["schemeName"].lower()]
    for h in hits[: a.limit]:
        print(f"{h['schemeCode']:>7}  {h['schemeName']}")
    if not hits:
        print("no match", file=sys.stderr)
        return 1
    return 0


def cmd_odds(a) -> int:
    fund = fetch(a.code, use_cache=not a.no_cache)
    runs = every_start(fund.navs, a.years, a.amount)
    try:
        s = summarise(runs, a.years, a.fd)
    except ValueError as e:
        print(f"{fund.name}: {e}", file=sys.stderr)
        return 1
    hurdle = fd_effective(a.fd)
    first, last = runs[0].start, runs[-1].start
    print(fund.name)
    print(f"NAV data {fund.navs[0][0]} to {fund.last_date} (mfapi.in / AMFI)")
    print(f"{a.years}-year SIP of {inr(a.amount)} a month, every start month {first:%b %Y} to {last:%b %Y}")
    print()
    print(f"  {s.beat_fd} of {s.count} start months beat a {a.fd:.1f}% FD "
          f"({hurdle * 100:.2f}% effective, compounded quarterly)")
    print(f"  {s.lost_money} of {s.count} ended below the amount invested")
    print(f"  worst  {pct(s.worst.xirr):>7}  started {s.worst.start:%b %Y}, "
          f"{inr(s.worst.invested)} became {inr(s.worst.value)}")
    print(f"  median {pct(s.median_xirr):>7}")
    print(f"  best   {pct(s.best.xirr):>7}  started {s.best.start:%b %Y}, "
          f"{inr(s.best.invested)} became {inr(s.best.value)}")
    if a.all:
        print()
        print("  start     xirr     invested        value")
        for r in runs:
            print(f"  {r.start:%Y-%m}  {pct(r.xirr):>7}  {inr(r.invested):>12}  {inr(r.value):>12}")
    print()
    print("Past NAVs, before tax and exit load. Not investment advice.")
    return 0


def cmd_goal(a) -> int:
    fund = fetch(a.code, use_cache=not a.no_cache)
    runs = every_start(fund.navs, a.years)
    try:
        g = plan(runs, a.years, a.target, a.sip)
    except ValueError as e:
        print(f"{fund.name}: {e}", file=sys.stderr)
        return 1
    order = sorted(range(len(runs)), key=lambda i: g.needed[i])
    print(fund.name)
    print(f"Goal: {inr(a.target)} in {a.years} years. {len(runs)} past start months, "
          f"{runs[0].start:%b %Y} to {runs[-1].start:%b %Y}.")
    print()
    print(f"  {inr(g.worst_needed)} a month would have reached it from every start month "
          f"(hardest: {runs[order[-1]].start:%b %Y})")
    print(f"  {inr(g.median_needed)} a month was enough for half of them")
    print(f"  {inr(g.needed[order[0]])} a month was enough from the best start ({runs[order[0]].start:%b %Y})")
    if g.sip is not None:
        print()
        print(f"  With {inr(g.sip)} a month, {g.reached} of {len(runs)} start months reached the goal")
    print()
    print("Past NAVs, before tax and exit load. Not investment advice.")
    return 0


def cmd_export(a) -> int:
    spec = json.loads(Path(a.funds).read_text("utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    index = []
    for item in spec:
        fund = fetch(item["code"], use_cache=not a.no_cache)
        rec = {"code": fund.code, "name": fund.name, "short": item.get("short", fund.name),
               "house": fund.house, "category": fund.category,
               "first": fund.navs[0][0].isoformat(), "last": fund.last_date.isoformat(),
               "amount": a.amount, "horizons": {}}
        for y in HORIZONS:
            runs = every_start(fund.navs, y, a.amount)
            if not runs:
                continue
            rec["horizons"][str(y)] = {
                "start": [r.start.strftime("%Y-%m") for r in runs],
                "xirr": [round(r.xirr, 5) for r in runs],
                "value": [round(r.value) for r in runs],
                "invested": round(runs[0].invested),
            }
        (out / f"{fund.code}.json").write_text(json.dumps(rec, separators=(",", ":")), "utf-8")
        index.append({k: rec[k] for k in ("code", "short", "name", "category", "first", "last")}
                     | {"horizons": sorted(int(h) for h in rec["horizons"])})
        print(f"{fund.code:>7}  {fund.name}  ({', '.join(rec['horizons'])} years)")
    (out / "index.json").write_text(json.dumps({"generated": date.today().isoformat(),
                                                "funds": index}, indent=1), "utf-8")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="sipodds", description=__doc__.split("\n")[0])
    p.add_argument("--version", action="version", version=f"sipodds {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="find a scheme code by name")
    s.add_argument("query")
    s.add_argument("--direct", action="store_true", help="only direct plans")
    s.add_argument("--limit", type=int, default=15)
    s.set_defaults(func=cmd_search)

    o = sub.add_parser("odds", help="replay a SIP from every start month")
    o.add_argument("code", type=int, help="AMFI scheme code (see: sipodds search)")
    o.add_argument("--years", type=int, default=5)
    o.add_argument("--amount", type=float, default=10_000.0, help="monthly instalment in rupees")
    o.add_argument("--fd", type=float, default=7.0, help="FD rate in percent, compounded quarterly")
    o.add_argument("--all", action="store_true", help="print every start month")
    o.add_argument("--no-cache", action="store_true")
    o.set_defaults(func=cmd_odds)

    e = sub.add_parser("export", help="write the JSON the web page reads")
    e.add_argument("--funds", default="funds.json")
    e.add_argument("--out", default="docs/data")
    e.add_argument("--amount", type=float, default=10_000.0)
    e.add_argument("--no-cache", action="store_true")
    e.set_defaults(func=cmd_export)

    _goal_parser(sub)
    return p


def _goal_parser(sub) -> None:
    g = sub.add_parser("goal", help="monthly SIP that would have reached a target amount")
    g.add_argument("code", type=int, help="AMFI scheme code (see: sipodds search)")
    g.add_argument("--target", type=float, required=True, help="amount wanted at the end, in rupees")
    g.add_argument("--years", type=int, default=5)
    g.add_argument("--sip", type=float, help="your monthly amount: count start months that reached the goal")
    g.add_argument("--no-cache", action="store_true")
    g.set_defaults(func=cmd_goal)


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return a.func(a)
    except (OSError, TimeoutError) as e:  # URLError is an OSError
        print(f"network error talking to mfapi.in: {e}. Try again in a minute.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
