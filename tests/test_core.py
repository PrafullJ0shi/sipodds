from datetime import date, timedelta

import pytest

from sipodds.nav import parse
from sipodds.sim import Navs, add_months, every_start, fd_effective, run_sip, summarise
from sipodds.xirr import xirr


def daily(start: date, days: int, f):
    return [(start + timedelta(days=i), f(i)) for i in range(days)]


def test_xirr_one_year_ten_percent():
    r = xirr([(date(2021, 1, 1), -100.0), (date(2022, 1, 1), 110.0)])
    assert r == pytest.approx(0.10, abs=1e-6)


def test_xirr_matches_spreadsheet_example():
    # The standard spreadsheet XIRR example; the published answer is 37.34%.
    flows = [(date(2008, 1, 1), -10000), (date(2008, 3, 1), 2750), (date(2008, 10, 30), 4250),
             (date(2009, 2, 15), 3250), (date(2009, 4, 1), 2750)]
    assert xirr(flows) == pytest.approx(0.373363, abs=1e-5)


def test_xirr_needs_sign_change():
    with pytest.raises(ValueError):
        xirr([(date(2021, 1, 1), -1.0), (date(2022, 1, 1), -1.0)])


def test_flat_nav_returns_zero_before_2020():
    navs = daily(date(2010, 1, 1), 3 * 366, lambda i: 10.0)
    r = run_sip(Navs(navs), date(2010, 1, 1), 12)
    assert r.invested == 120000
    assert r.value == pytest.approx(120000)
    assert r.xirr == pytest.approx(0.0, abs=1e-6)


def test_stamp_duty_applies_after_july_2020():
    navs = daily(date(2021, 1, 1), 2 * 366, lambda i: 10.0)
    r = run_sip(Navs(navs), date(2021, 1, 1), 12)
    assert r.value == pytest.approx(120000 * (1 - 0.00005))
    assert r.xirr < 0


def test_steady_growth_recovers_growth_rate():
    g = 0.12
    navs = daily(date(2005, 1, 1), 4 * 366, lambda i: 10.0 * (1 + g) ** (i / 365.0))
    r = run_sip(Navs(navs), date(2005, 1, 1), 24)
    assert r.xirr == pytest.approx(g, abs=2e-4)


def test_every_start_counts_windows():
    navs = daily(date(2010, 1, 1), 3 * 365 + 40, lambda i: 10.0 + i * 0.01)
    runs = every_start(navs, 1)
    # data spans 1 Jan 2010 .. 9 Feb 2013 -> starts Jan 2010 .. Feb 2012 (26 starts)
    assert runs[0].start == date(2010, 1, 1)
    assert len(runs) == 26
    assert all(r.xirr > 0 for r in runs)


def test_gap_in_data_skips_start():
    navs = [x for x in daily(date(2010, 1, 1), 800, lambda i: 10.0)
            if not (date(2010, 6, 1) <= x[0] <= date(2010, 7, 15))]
    assert run_sip(Navs(navs), date(2010, 1, 1), 12) is None


def test_summary_and_fd():
    assert fd_effective(7.0) == pytest.approx(0.071859, abs=1e-6)
    navs = daily(date(2010, 1, 1), 3 * 365 + 40, lambda i: 10.0 * 1.2 ** (i / 365))
    s = summarise(every_start(navs, 1), 1, 7.0)
    assert s.count == 26 and s.beat_fd == 26 and s.lost_money == 0
    assert s.worst.xirr <= s.median_xirr <= s.best.xirr


def test_add_months():
    assert add_months(date(2020, 11, 15), 3) == date(2021, 2, 1)


def test_parse_mfapi_payload_sorts_and_skips_bad_rows():
    payload = {"meta": {"scheme_code": 1, "scheme_name": "X Fund", "fund_house": "H",
                        "scheme_category": "Equity"},
               "data": [{"date": "02-01-2020", "nav": "11.0"}, {"date": "bad", "nav": "1"},
                        {"date": "01-01-2020", "nav": "10.0"}, {"date": "03-01-2020", "nav": "0"}]}
    f = parse(payload)
    assert [d.day for d, _ in f.navs] == [1, 2]
    assert f.name == "X Fund"
