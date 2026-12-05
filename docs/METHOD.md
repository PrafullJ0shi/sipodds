# Method

## Data

Daily NAVs for each scheme come from `https://api.mfapi.in/mf/<scheme code>`, which republishes
the NAVs that AMFI (Association of Mutual Funds in India) publishes every business day.
`sipodds export` downloads the full history of each fund listed in `funds.json` and writes one
JSON file per fund to `docs/data/`. The web page only reads those files.

## One SIP

For a start month `m` and a length of `Y` years:

1. For each of the `12 * Y` months from `m`, invest Rs 10,000 on the first date on or after the
   1st of that month that has a NAV. From 1 July 2020, 0.005% stamp duty is taken from each
   instalment before units are bought, as Indian rules require.
2. Value all units at the NAV of the first NAV date on or after the 1st of the month after the
   last instalment.
3. The return is the XIRR of the dated cash flows: each instalment negative, the final value
   positive, discounted with a 365-day year. XIRR is solved by bisection, which cannot diverge.

If any instalment or the valuation date is more than 10 days after the 1st of its month (a gap in
the data), that start month is skipped instead of guessed.

## Every start month

Steps 1 to 3 are repeated for every start month whose whole SIP fits inside the data. The page
shows each result as a bar and counts how many beat the FD.

## The FD comparison

Indian bank FDs usually compound quarterly. A quoted rate `r` gives an effective yearly yield of
`(1 + r/4)^4 - 1`, 7.19% for 7%. A start month beats the FD when its XIRR is higher than that
yield. Both are pre-tax; equity funds and FDs are taxed differently, which is not modelled.

## Tests

`pytest` checks XIRR against the standard spreadsheet example (37.34%), a flat NAV (0%), steady
12% growth (12%), stamp duty, data gaps, the start-month window count, the Indian number format
and the export files.

## Known limits

- Survivorship: only funds that exist today are listed, which flatters past equity returns.
- No exit load, capital gains tax, or changes to the fund's expense ratio or mandate.
- Regular plans are listed only for their longer history; their expense ratio is higher.
