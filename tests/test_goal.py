from datetime import date

import pytest

from sipodds.goal import plan
from sipodds.sim import Run


def run(value: float, invested: float = 600_000.0) -> Run:
    d = date(2020, 1, 1)
    return Run(start=d, first_buy=d, value_date=d, invested=invested, value=value, xirr=0.0)


def test_needed_scales_with_value():
    # 5 years of Rs 10,000 = Rs 6,00,000 put in; ended at 12 lakh, so 5,000 a month reaches 6 lakh
    g = plan([run(1_200_000)], years=5, target=600_000)
    assert g.needed[0] == pytest.approx(5_000)


def test_worst_median_and_reached():
    runs = [run(600_000), run(900_000), run(1_200_000)]   # needed 10,000 / 6,667 / 5,000 for 6 lakh
    g = plan(runs, years=5, target=600_000, sip=7_000)
    assert g.worst_needed == pytest.approx(10_000)
    assert g.median_needed == pytest.approx(6_666.67, rel=1e-4)
    assert g.reached == 2


def test_rejects_empty_and_bad_target():
    with pytest.raises(ValueError):
        plan([], years=5, target=1)
    with pytest.raises(ValueError):
        plan([run(1)], years=5, target=0)
