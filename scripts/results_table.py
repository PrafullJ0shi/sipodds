"""Write docs/RESULTS.md from the exported JSON in docs/data (run after `sipodds export`)."""
import json
import statistics
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "docs" / "data"
idx = json.loads((D / "index.json").read_text())
FD = (1 + 0.07 / 4) ** 4 - 1
lines = ["# Results", "",
         f"Generated from NAV data up to {max(f['last'] for f in idx['funds'])} with `sipodds export` "
         "and `python scripts/results_table.py`. SIP of Rs 10,000 on the first NAV date of each month; "
         "FD at 7.0% compounded quarterly (7.19% effective). Before tax and exit load.", ""]
for y in ("5", "10"):
    lines += [f"## {y}-year SIPs", "",
              "| Fund | Start months | Beat 7% FD | Ended below money put in | Worst XIRR | Median XIRR | Best XIRR |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for f in idx["funds"]:
        rec = json.loads((D / f"{f['code']}.json").read_text())
        h = rec["horizons"].get(y)
        if not h:
            continue
        xs = h["xirr"]; n = len(xs)
        beat = sum(x > FD for x in xs); lost = sum(v < h["invested"] for v in h["value"])
        lines.append(f"| {f['short']} | {n} | {beat} ({beat / n:.0%}) | {lost} | {min(xs):+.1%} | "
                     f"{statistics.median(xs):+.1%} | {max(xs):+.1%} |")
    lines.append("")
lines += ["## What this shows", "",
          "- Even for broad index funds, the start month moves a 5-year SIP's XIRR by more than 20 "
          "percentage points. Starts in 2015 that ended in the March-April 2020 fall did worst.",
          "- Over 10 years the spread narrows and almost every start month beat the FD, but not all.",
          "- These are past results for funds that still exist today (survivorship bias), so they "
          "flatter equity funds. They do not predict future returns.", ""]
(D.parent / "RESULTS.md").write_text("\n".join(lines))
print("\n".join(lines))
