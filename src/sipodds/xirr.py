"""Annualised internal rate of return for dated cash flows (XIRR)."""
from __future__ import annotations

from datetime import date
from typing import Sequence


def _npv(rate: float, flows: Sequence[tuple[date, float]]) -> float:
    t0 = flows[0][0]
    return sum(amount / (1.0 + rate) ** ((d - t0).days / 365.0) for d, amount in flows)


def xirr(flows: Sequence[tuple[date, float]]) -> float:
    """Return the annual rate r with sum(cf / (1 + r) ** (days / 365)) == 0.

    Money paid in is negative, money received is positive. Uses bisection on
    (-0.9999, 100), which is slower than Newton's method but cannot diverge.
    Raises ValueError when the flows do not change sign.
    """
    flows = sorted(flows, key=lambda f: f[0])
    if not (any(a < 0 for _, a in flows) and any(a > 0 for _, a in flows)):
        raise ValueError("cash flows must contain at least one payment and one receipt")
    lo, hi = -0.9999, 100.0
    f_lo, f_hi = _npv(lo, flows), _npv(hi, flows)
    if f_lo * f_hi > 0:
        raise ValueError("no rate found in (-99.99%, 10000%)")
    for _ in range(200):
        mid = (lo + hi) / 2.0
        f_mid = _npv(mid, flows)
        if abs(f_mid) < 1e-9 or hi - lo < 1e-10:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2.0
