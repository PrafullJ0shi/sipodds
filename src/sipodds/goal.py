"""Goal planner: how big a monthly SIP would have reached a target, from every past start month.

A SIP's final value scales linearly with the monthly amount (stamp duty is a fixed share),
so one simulated run per start month gives the amount needed for any target.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .sim import Run


@dataclass
class GoalResult:
    target: float
    needed: list[float]          # per start month, same order as the runs
    worst_needed: float          # the SIP that would have reached the target from every start month
    median_needed: float
    reached: int | None = None   # with the chosen SIP, start months that reached the target
    sip: float | None = None


def needed_per_month(runs: list[Run], years: int, target: float) -> list[float]:
    """Monthly SIP that would have grown to `target` for each start month."""
    if target <= 0:
        raise ValueError("target must be positive")
    months = years * 12
    out = []
    for r in runs:
        amount = r.invested / months
        out.append(math.inf if r.value <= 0 else target * amount / r.value)
    return out


def plan(runs: list[Run], years: int, target: float, sip: float | None = None) -> GoalResult:
    if not runs:
        raise ValueError("no complete SIP windows of this length in the NAV history")
    need = needed_per_month(runs, years, target)
    s = sorted(need)
    n = len(s)
    med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
    res = GoalResult(target=target, needed=need, worst_needed=s[-1], median_needed=med)
    if sip is not None:
        res.sip = sip
        res.reached = sum(1 for x in need if x <= sip)
    return res
