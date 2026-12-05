"""Replay a monthly SIP from every possible start month."""
from __future__ import annotations

import bisect
import statistics
from dataclasses import dataclass
from datetime import date

from .xirr import xirr

STAMP_DUTY = 0.00005          # 0.005% on mutual fund purchases in India
STAMP_DUTY_FROM = date(2020, 7, 1)


def add_months(d: date, n: int) -> date:
    y, m = divmod(d.month - 1 + n, 12)
    return date(d.year + y, m + 1, 1)


def fd_effective(rate_pct: float, per_year: int = 4) -> float:
    """Effective annual yield of an FD quoted at rate_pct, compounded per_year times."""
    return (1 + rate_pct / 100 / per_year) ** per_year - 1


@dataclass
class Run:
    start: date            # month the SIP began (first of month)
    first_buy: date        # actual NAV date of the first instalment
    value_date: date       # NAV date used for the final value
    invested: float
    value: float
    xirr: float


class Navs:
    def __init__(self, navs: list[tuple[date, float]]):
        self.dates = [d for d, _ in navs]
        self.values = [v for _, v in navs]

    def on_or_after(self, d: date) -> tuple[date, float] | None:
        i = bisect.bisect_left(self.dates, d)
        if i >= len(self.dates):
            return None
        return self.dates[i], self.values[i]


def run_sip(navs: Navs, start: date, months: int, amount: float = 10_000.0,
            max_gap_days: int = 10) -> Run | None:
    """Buy `amount` on the first NAV date of each month for `months` months, then value
    the units on the first NAV date of the following month. Returns None if any
    instalment or the valuation falls outside the data or after a gap > max_gap_days."""
    units = 0.0
    flows = []
    first_buy = None
    for k in range(months):
        target = add_months(start, k)
        hit = navs.on_or_after(target)
        if hit is None or (hit[0] - target).days > max_gap_days:
            return None
        d, nav = hit
        first_buy = first_buy or d
        net = amount * (1 - STAMP_DUTY) if d >= STAMP_DUTY_FROM else amount
        units += net / nav
        flows.append((d, -amount))
    target = add_months(start, months)
    hit = navs.on_or_after(target)
    if hit is None or (hit[0] - target).days > max_gap_days:
        return None
    vd, vnav = hit
    value = units * vnav
    flows.append((vd, value))
    return Run(start, first_buy, vd, amount * months, value, xirr(flows))


def every_start(navs_list: list[tuple[date, float]], years: int,
                amount: float = 10_000.0) -> list[Run]:
    """One Run per start month for which the whole SIP fits inside the data."""
    navs = Navs(navs_list)
    first = navs.dates[0]
    start = date(first.year, first.month, 1)
    if first.day > 1:
        start = add_months(start, 1)
    runs = []
    while True:
        if add_months(start, years * 12) > navs.dates[-1]:
            break
        r = run_sip(navs, start, years * 12, amount)
        if r is not None:
            runs.append(r)
        start = add_months(start, 1)
    return runs


@dataclass
class Summary:
    years: int
    count: int
    beat_fd: int
    lost_money: int
    fd_rate: float
    worst: Run
    median_xirr: float
    best: Run


def summarise(runs: list[Run], years: int, fd_rate_pct: float = 7.0) -> Summary:
    if not runs:
        raise ValueError(f"not enough NAV history for a {years}-year SIP")
    hurdle = fd_effective(fd_rate_pct)
    xs = [r.xirr for r in runs]
    return Summary(
        years=years,
        count=len(runs),
        beat_fd=sum(1 for x in xs if x > hurdle),
        lost_money=sum(1 for r in runs if r.value < r.invested),
        fd_rate=fd_rate_pct,
        worst=min(runs, key=lambda r: r.xirr),
        median_xirr=statistics.median(xs),
        best=max(runs, key=lambda r: r.xirr),
    )
