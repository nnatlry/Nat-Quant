# nat-quant: Thai equity alpha (QuantCU Final Project, Theme C)

Reproducible data pipeline for a long-only Thai stock signal benchmarked to SET100 TRI.
Signal: **Quality** (ROE TTM + sector-relative D/E), with **3-month reversal** as the comparison signal,
rebalanced quarterly on a point-in-time top-100-by-market-cap universe.
Full decision log (Thai): [`docs/WORKLOG.md`](docs/WORKLOG.md).

## Split (fixed before any experiment)
- Train: 2016-01-04 to 2022-12-30
- Test: 2023-01-03 onward (not analysed until a configuration is chosen on train)

See `src/natquant/config.py`.

## Data
| Data | Source | Location |
|---|---|---|
| SET100 price index, daily, 2014-2026, with dividend yield | SETSMART "Historical Indices" export | `data/raw/setsmart/` |
| Quarterly market cap, ROE (TTM), D/E, dividend yield for 212 candidate stocks | Efin `efin_valuation_quarter_get`, transcribed to CSV | `data/raw/efin/valuation_quarter/` |
| Candidate list (incl. delisted since 2016) and screening spot checks | Efin `efin_set_stock_search`, `efin_valuation_scan`, `efin_valuation_daily_get` | `data/raw/efin/candidates.csv`, `screen_mcap_points.csv` |
| Split-adjusted closes for market-cap jumps and delisting exits | Efin `efin_market_price_history_get` | `data/raw/efin/return_overrides.csv` |
| Per-stock quirks, symbol changes | manual notes | `data/raw/efin/notes/data_quirks.md`, `restructure_map.csv` |

Efin cannot be called from code (it is a claude.ai connector), so every pull is logged in
`data/raw/efin/pull_log.csv` and the pipeline runs from the saved CSVs alone.

Quarterly return proxy: market-cap change + DY/4, with real prices where the market cap jumped
(share issues/splits) or the stock was delisted. See `src/natquant/quarterly.py`.

## Benchmark
SETSMART gives the SET100 *price* index, not the TRI. `benchmark.py` approximates the TRI by
accruing the index's trailing dividend yield daily. Annual dividend contribution is about right
(2.5-5% a year); monthly timing of dividends is smoothed. Swap in the official TRI if obtained.

## Run
```
pip install -r requirements.txt
python scripts/build_benchmark.py   # data/processed/set100_tri_approx.csv
python scripts/build_quarterly.py   # data/processed/{universe_q,returns_q,signals_q}.csv + checks_q.txt
python scripts/analyze_train.py     # data/processed/train_report.md
python scripts/build_quarterly.py test   # *_test.csv (formations 2022-12-31 .. 2026-03-31)
python scripts/analyze_train.py test     # data/processed/test_report.md (run once, config frozen in docs/FROZEN_CONFIG.md)
python scripts/theme_c_extras.py         # data/processed/theme_c_extras.md (signal overlap, multiple testing, quintile order)
pytest -q
```

Copies of the reports are kept in `docs/results/` (`data/processed/` is not committed).

## AI assistance
The data pulls, code, analyses and draft documents in this repository were produced with Claude (Anthropic) at the group's request; see `docs/WORKLOG.md`. Group members should review and understand every part before submission.
