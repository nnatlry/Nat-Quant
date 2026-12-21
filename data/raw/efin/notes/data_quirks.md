# Data quirks found while pulling (for checks.py)
- SCB: current security listed 2022-04-27; pre-2022 history is under SCBB (delisted). Need to stitch.
- BEM: listed 2015-12-30 (BECL+BMCL merger); 2015-12-31 mcap=975m THB is a listing-day artifact -> treat as missing.
- TTB: 2019Q3->Q4 mcap 68.8bn -> 161.9bn (TMB-TBANK merger/rights issue) -> return must exclude capital raise.
- SCC: 2022Q2 ROE=66.85 (one-off gain); TTM ROE spike, consider winsorising.
- GULF: current security listed 2025-04-01; old history under GULFI.
- PTT 2018Q1 pbv artifact (split) -> pbv not used.
- KTC: 2017Q4->2018Q1 mcap 48bn->79bn and pbv 57-66 in 2018Q1-Q2 (par split artifact in pbv); check returns around 2018.

## BJC
- 2016Q2→2016Q3 mcap 64.9bn→177.3bn and D/E 10.0→1.7: Big C acquisition financed by debt, then rights offering. Real corporate action, not an artifact; return calc must treat the capital raise (mcap jump ≠ price return).

## TLI
- Listed 2022-07-25 (IPO). No market data before 2022Q3 → not investable in train until 2022H2 review.

## SCGP
- Listed 2020-10-22 (IPO). No market data before 2020Q4. 2022Q2 D/E 0.18 looks like an artifact (neighbours ~0.6) — winsorize/flag.
