# Frozen configuration (locked before any test-period result was computed)

Chosen by Nat on 2026-12-21 after the train evaluation: **Quality as originally specified, unchanged**.
This file was committed before any 2023+ return was computed. Nothing below may change after the test run.

| Item | Value |
|---|---|
| Signal | quality = z(ROE TTM, winsorised 5/95 per date) + z(sector-neutral percentile of D/E, low D/E = high), negative D/E = worst |
| Publication lag | 45 days interim, 90 days annual (fiscal-year table in `quarterly.py`) |
| Universe | top 100 by Efin market cap at end-June / end-December, eligible at the review quarter end and the next; must have a market cap at formation |
| Portfolio | long-only, equal-weight top 20 by quality, rebalanced every calendar quarter end, no costs |
| Benchmark | SET100 TRI approximated from SETSMART price index + daily dividend yield |
| Returns | market-cap change + min(DY,15)/4, with split-adjusted price overrides for flagged jumps (|log chg − median| > log 1.6) and delisting exits (last traded price; -100% for fraud/default names) |
| Comparison | 3-month reversal top 20, quality_roe8med (both reported, not selectable) |
| Metrics | ann. return, excess, Sharpe (rf=0), TE, IR, max DD, turnover, rank IC, Q5-Q1, factor regression (SMB, DY-HML, MOM, MKT; Newey-West lag 1) |
| Test formations | 2022-12-31 onward, as far as Efin data allow (last holding quarter must have market caps) |

The code at this commit is the code used for the test run.
