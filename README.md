<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="sipodds: how often a monthly SIP beat a fixed deposit, for every start month" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="pytest: 17 passed" src="https://img.shields.io/badge/pytest-17%20passed-2B40B0">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2B40B0">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-2B40B0">
  <a href="docs/RESULTS.md"><img alt="16 funds, 5 and 10 years" src="https://img.shields.io/badge/results-16%20funds-2B40B0"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2B40B0"></a>
</p>

# sipodds: mutual fund SIP returns for every start month, compared with a fixed deposit

**sipodds** replays a monthly SIP in an Indian mutual fund from every possible start month on the
fund's real daily NAV history, and tells you how many of those start months beat a bank fixed
deposit. A fund page shows one trailing return; your own SIP's return depends on the month you
started and the month you stopped. This shows the whole spread.

**Try it:** [prafullj0shi.github.io/sipodds](https://prafullj0shi.github.io/sipodds/)

![The sipodds page for UTI Nifty 50 Index Fund: 97 of 107 five-year SIPs beat a 7% FD](docs/assets/page-nifty50-5y.png)

## Why

Most SIP calculators assume a fixed 12% a year. Real markets do not move like that. A 5-year SIP
in a Nifty 50 index fund started in April 2015 ended in April 2020, just after the COVID fall, at
-4.8% a year. The same SIP started in October 2019 returned +21.5% a year. First-time investors
are rarely shown that spread, or how often a plain FD would have done better.

## What it found

From [docs/RESULTS.md](docs/RESULTS.md) (NAVs to early December 2026, FD at 7% compounded
quarterly, before tax):

| Fund | 5-year SIPs that beat the FD | Worst | Median | Best |
|---|---:|---:|---:|---:|
| UTI Nifty 50 Index (Direct) | 97 of 107 | -4.8% | +13.7% | +21.5% |
| Parag Parikh Flexi Cap (Direct) | 101 of 103 | +0.9% | +19.5% | +29.3% |
| Nippon India Small Cap (Direct) | 100 of 107 | -7.5% | +25.8% | +44.0% |
| SBI Gold Fund (Direct) | 88 of 107 | +0.5% | +11.9% | +39.5% |

Over 10 years every listed direct-plan fund beat the FD from every start month in its history,
but these are funds that survived, so the picture is kinder than reality.

## Install (Windows, macOS, Linux)

You need Python 3.10 or newer. On Windows, use PowerShell:

```powershell
git clone https://github.com/PrafullJ0shi/sipodds.git
cd sipodds
py -m venv .venv
.venv\Scripts\activate
pip install -e .
```

On macOS or Linux, replace the last three lines with `python3 -m venv .venv`,
`source .venv/bin/activate` and `pip install -e .`. There are no third-party dependencies.

## Use

```text
sipodds search "parag parikh flexi" --direct
 122639  Parag Parikh Flexi Cap Fund - Direct Plan - Growth

sipodds odds 122639 --years 3 --fd 7.5
Parag Parikh Flexi Cap Fund - Direct Plan - Growth
NAV data 2013-05-28 to 2026-12-02 (mfapi.in / AMFI)
3-year SIP of Rs 10,000 a month, every start month Jun 2013 to Dec 2023

  118 of 127 start months beat a 7.5% FD (7.71% effective, compounded quarterly)
  2 of 127 ended below the amount invested
  worst    -7.7%  started Apr 2017, Rs 3,60,000 became Rs 3,19,046
  median  +17.8%
  best    +42.0%  started Nov 2018, Rs 3,60,000 became Rs 6,47,626

Past NAVs, before tax and exit load. Not investment advice.
```

Options: `--years`, `--amount` (monthly rupees), `--fd` (percent), `--all` (print every start
month). `sipodds export` rebuilds the data the web page reads from `funds.json`.

### Plan for a goal

```text
sipodds goal 120716 --target 1000000 --years 5 --sip 12000
UTI Nifty 50 Index Fund - Direct Plan - Growth
Goal: Rs 10,00,000 in 5 years. 107 past start months, Feb 2013 to Dec 2021.

  Rs 18,833 a month would have reached it from every start month (hardest: Apr 2015)
  Rs 11,817 a month was enough for half of them
  Rs 9,772 a month was enough from the best start (Oct 2019)

  With Rs 12,000 a month, 60 of 107 start months reached the goal
```

A SIP's final value grows in proportion to the monthly amount, so each simulated start month
tells you exactly what it would have needed. The page has the same planner below the tables.

<img alt="Goal planner on the page" src="docs/assets/page-goal.png" width="640">

## How it works

Each instalment is bought on the first NAV date of the month, with 0.005% stamp duty from July
2020. The units are valued on the first NAV date after the last instalment and the XIRR of the
dated cash flows is the result for that start month. Start months with data gaps are skipped, not
guessed. Full details in [docs/METHOD.md](docs/METHOD.md).

```text
mfapi.in (AMFI NAVs) -> sipodds export (Python, tested) -> docs/data/*.json -> web page (counts and draws)
```

The browser does not compute returns; it filters and counts the values Python computed, so the
page and the CLI always agree.

## Tests

```powershell
pip install -e ".[dev]"
pytest -q
```

17 tests, including XIRR against the standard spreadsheet example, stamp duty and data gaps.
A GitHub Actions workflow for Windows and Ubuntu is in [ci/](ci/).

## Limits

- Past NAVs only; not a forecast and not investment advice.
- No exit load or tax. Equity funds and FDs are taxed differently.
- Survivorship bias: only funds that exist today are listed.

## Project files

- [DESIGN.md](DESIGN.md): purpose, colour and type rules
- [docs/METHOD.md](docs/METHOD.md), [docs/RESULTS.md](docs/RESULTS.md), [docs/ROADMAP.md](docs/ROADMAP.md)
- [CHANGELOG.md](CHANGELOG.md)

## Credits

NAV data: AMFI, via [mfapi.in](https://www.mfapi.in/). Fonts: Source Serif 4 and IBM Plex Sans
(SIL Open Font License). Built by Prafull Joshi with AI-assisted coding. MIT licence.
