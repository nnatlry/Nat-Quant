# nat-quant: Thai equity alpha (QuantCU Final Project, Theme C)

Reproducible data pipeline for a long-only Thai stock signal benchmarked to SET100 TRI.
Work in progress: the signal (originally NVDR flow) is being re-chosen to fit what Efin can supply.

## Split (fixed before any experiment)
- Train: 2016-01-04 to 2022-12-30
- Test: 2023-01-03 onward (not analysed until a configuration is chosen on train)

See `src/natquant/config.py`.

## Data
| Data | Source | Location |
|---|---|---|
| SET100 price index, daily, 2014-2026, with dividend yield | SETSMART "Historical Indices" export | `data/raw/setsmart/` |
| Stock prices, market cap, fundamentals, XD calendar | Efin MCP connector, raw JSON pages saved verbatim | `data/raw/efin/` |

Efin prices are split-adjusted but not dividend-adjusted; cash dividends are added back on XD dates (`total_return.py`).

## Benchmark
SETSMART gives the SET100 *price* index, not the TRI. `benchmark.py` approximates the TRI by
accruing the index's trailing dividend yield daily. Annual dividend contribution is about right
(2.5-5% a year); monthly timing of dividends is smoothed. Swap in the official TRI if obtained.

## Run
```
pip install -r requirements.txt
python scripts/build_benchmark.py
pytest -q
```
