import json
from datetime import date, timedelta

from sipodds import cli
from sipodds.nav import Fund


def fake_fund(code=1):
    navs = [(date(2010, 1, 1) + timedelta(days=i), 10.0 * 1.1 ** (i / 365)) for i in range(4000)]
    return Fund(code=code, name="Test Fund - Direct Plan - Growth", house="H", category="Equity", navs=navs)


def test_inr_grouping():
    assert cli.inr(1234567) == "Rs 12,34,567"
    assert cli.inr(600000) == "Rs 6,00,000"
    assert cli.inr(999) == "Rs 999"
    assert cli.inr(-150000) == "-Rs 1,50,000"


def test_odds_prints_headline(monkeypatch, capsys):
    monkeypatch.setattr(cli, "fetch", lambda code, use_cache=True: fake_fund(code))
    assert cli.main(["odds", "1", "--years", "3"]) == 0
    out = capsys.readouterr().out
    assert "start months beat a 7.0% FD" in out
    assert "Not investment advice" in out


def test_export_writes_index_and_fund(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "fetch", lambda code, use_cache=True: fake_fund(code))
    spec = tmp_path / "funds.json"
    spec.write_text(json.dumps([{"code": 7, "short": "Seven"}]))
    assert cli.main(["export", "--funds", str(spec), "--out", str(tmp_path / "d")]) == 0
    idx = json.loads((tmp_path / "d" / "index.json").read_text())
    assert idx["funds"][0]["short"] == "Seven"
    rec = json.loads((tmp_path / "d" / "7.json").read_text())
    h = rec["horizons"]["5"]
    assert len(h["start"]) == len(h["xirr"]) == len(h["value"]) > 0
    assert h["invested"] == 600000
