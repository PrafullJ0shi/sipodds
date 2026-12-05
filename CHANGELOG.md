# Changelog

All notable changes to this project are listed here. Dates are in IST.

## [0.2.0] - 2026-12-05

### Added
- `sipodds goal`: the monthly SIP that would have reached a target amount from every past start
  month, from half of them and from the best one; with `--sip`, how many start months reached it.
- Goal planner on the page, computed from the same stored values as the chart.

## [0.1.0] - 2026-12-05

### Added
- `sipodds odds`: replay a monthly SIP from every start month on a fund's real NAV history and
  report how many start months beat an FD, how many ended below the money put in, and the worst,
  median and best XIRR.
- `sipodds search` to find a scheme code, and `sipodds export` to write the page data.
- Static web page with a per-start-month chart, worst and best tables, and a shareable URL.
- Results for 16 funds over 5 and 10 years in `docs/RESULTS.md`.
- Tests for XIRR, stamp duty, data gaps, windows, number format and export.
