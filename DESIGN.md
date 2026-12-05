# Design

sipodds answers one question for someone about to start a monthly SIP in an Indian mutual
fund: **if I had started in a different month, what would I have got?** Fund pages show one
trailing return. The result of a real SIP depends on the month you began and the month you
stopped. sipodds replays every possible start month on the fund's real NAV history and shows
the whole spread, including how often a SIP did worse than a bank fixed deposit.

## Principles

1. Real data only. Every figure comes from published daily NAVs (AMFI, served by mfapi.in).
   The data date is printed next to every result.
2. Show the spread, not one number. The headline is "N of M start months beat a 7% FD",
   followed by the worst, median and best case.
3. Say what the numbers are not: past returns, before tax and exit load, not advice.
4. Same maths in Python and in the browser. The page reads per-start-month XIRR values that the
   Python CLI computed and checked with tests; the browser only filters and counts.
5. Works on a phone on a slow connection: one static page, no framework, under 400 KB.

## Tokens

| Role | Light | Dark | Use |
|---|---|---|---|
| paper | `#F4F1EA` | `#15161A` | background |
| paper-2 | `#FBFAF6` | `#1C1D22` | table rows, inputs |
| ink | `#1B1B1F` | `#ECEAE4` | text |
| muted | `#5D5B56` | `#A6A39C` | labels, notes, axis text |
| rule | `#D9D5CB` | `#2E3036` | 1px hairlines, chart grid |
| accent | `#2B40B0` | `#8A9BFF` | the headline count and the bars for start months that beat the FD |
| accent-tint | `#E5E8F6` | `#252B4D` | selected row |

One accent colour. No gradients, shadows, glows, rounded cards or emoji. Bars that did not
beat the FD are drawn in `muted`; the FD line is a 1px ink rule.

## Type

- Titles and the headline figure: **Source Serif 4** SemiBold.
- Body, labels, tables and numbers: **IBM Plex Sans** with tabular figures.
- Both are vendored as woff2 in `docs/fonts/` (SIL Open Font License).

Scale (px): 13 / 15 / 17 / 22 / 30 / 44. Spacing (px): 4 / 8 / 12 / 16 / 24 / 32 / 48.

## Layout

One column, max 880 px. Top to bottom:

1. Name and one plain sentence.
2. Controls: fund, SIP length (3, 5, 7, 10 years), FD rate.
3. Headline: "41 of 96 five-year SIPs beat a 7.0% FD", then worst, median, best XIRR.
4. Chart: one bar per start month (x = start month, y = XIRR), FD rate as a horizontal rule.
5. Table: the five worst and five best start months with amount invested and final value.
6. Method and limits, data date, source links.

## Copy

Plain and factual. Numbers have units. No "unlock", "supercharge" or similar. The page states
that it was built with AI-assisted coding and that it is not investment advice.
