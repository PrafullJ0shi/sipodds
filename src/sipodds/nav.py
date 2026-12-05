"""Fetch and parse daily NAV history from mfapi.in (which republishes AMFI data)."""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

API = "https://api.mfapi.in/mf"
UA = {"User-Agent": "sipodds/0.1 (+https://github.com/PrafullJ0shi/sipodds)"}


@dataclass
class Fund:
    code: int
    name: str
    house: str
    category: str
    navs: list[tuple[date, float]]  # oldest first

    @property
    def last_date(self) -> date:
        return self.navs[-1][0]


def parse(payload: dict) -> Fund:
    """Turn an mfapi.in scheme payload into a Fund with NAVs sorted oldest first."""
    meta = payload.get("meta") or {}
    rows = []
    for row in payload.get("data") or []:
        try:
            d = datetime.strptime(row["date"], "%d-%m-%Y").date()
            v = float(row["nav"])
        except (KeyError, ValueError):
            continue
        if v > 0:
            rows.append((d, v))
    rows.sort()
    dedup: list[tuple[date, float]] = []
    for d, v in rows:
        if dedup and dedup[-1][0] == d:
            dedup[-1] = (d, v)
        else:
            dedup.append((d, v))
    if not dedup:
        raise ValueError("no NAV rows in payload")
    return Fund(
        code=int(meta.get("scheme_code") or 0),
        name=str(meta.get("scheme_name") or "").strip(),
        house=str(meta.get("fund_house") or "").strip(),
        category=str(meta.get("scheme_category") or "").strip(),
        navs=dedup,
    )


def _get(url: str, timeout: float = 30.0):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def cache_dir() -> Path:
    return Path(os.environ.get("SIPODDS_CACHE", Path.home() / ".cache" / "sipodds"))


def fetch(code: int, use_cache: bool = True) -> Fund:
    """Download one scheme's full NAV history (cached for the current day)."""
    cdir = cache_dir()
    path = cdir / f"{code}-{date.today().isoformat()}.json"
    if use_cache and path.exists():
        return parse(json.loads(path.read_text("utf-8")))
    payload = _get(f"{API}/{int(code)}")
    if payload.get("status") not in (None, "SUCCESS"):
        raise ValueError(f"mfapi.in returned status {payload.get('status')!r} for {code}")
    fund = parse(payload)
    if use_cache:
        cdir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), "utf-8")
    return fund


def search(query: str) -> list[dict]:
    """Search scheme names; returns [{'schemeCode': int, 'schemeName': str}, ...]."""
    return _get(f"{API}/search?q={urllib.parse.quote(query)}")
