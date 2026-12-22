"""Turn raw Efin responses saved on disk into tidy tables.

Efin is reached through its MCP connector, which returns JSON pages of at
most 100 rows. Every page pulled is saved verbatim under
``data/raw/efin/<dataset>/<symbol>/<anything>.json`` so the processed
tables can be rebuilt from the repo alone, without Efin access.

Datasets and the Efin tool that produces each:
    prices      efin_market_price_history_get  (split-adjusted OHLCV)
    nvdr        efin_nvdr_trade_get            (daily NVDR buy/sell/net)
    valuation   efin_valuation_daily_get       (market cap, P/BV, P/E, DY)
    benefits    efin_set_stock_benefit_get     (XD calendar)
"""
import json
import re
from pathlib import Path

import pandas as pd

from .config import RAW_EFIN

NVDR_COLS = [
    "date", "symbol", "buy_volume_shares", "sell_volume_shares", "net_volume_shares",
    "buy_value_baht", "sell_value_baht", "net_value_baht", "total_value_baht",
    "summary_value_baht", "nvdr_value_percent",
]
PRICE_COLS = ["date", "symbol", "open", "high", "low", "close", "volume_shares", "value_baht", "prev_close"]
VALUATION_COLS = ["date", "symbol", "market_cap", "pbv", "pe", "dividend_yield", "sector_code"]


def _pages(dataset: str, root: Path = RAW_EFIN):
    for path in sorted((root / dataset).rglob("*.json")):
        yield path, json.loads(path.read_text())


def _rows(payload: dict, dataset: str) -> list[dict]:
    data = payload.get("data", [])
    if dataset in ("prices", "valuation"):
        # These tools nest rows: {"data": {"symbol":..., "data": [...]}}
        symbol = data.get("symbol")
        rows = data.get("data", [])
        return [{"symbol": symbol, **r} for r in rows]
    return data


def load(dataset: str, root: Path = RAW_EFIN) -> pd.DataFrame:
    cols = {"nvdr": NVDR_COLS, "prices": PRICE_COLS, "valuation": VALUATION_COLS}[dataset]
    rows = [r for _, p in _pages(dataset, root) for r in _rows(p, dataset)]
    if not rows:
        return pd.DataFrame(columns=cols)
    df = pd.DataFrame(rows)
    df = df[[c for c in cols if c in df.columns]]
    df["date"] = pd.to_datetime(df["date"])
    # Re-pulled pages overlap; identical rows are dropped, conflicting ones kept for checks.
    return df.drop_duplicates().sort_values(["symbol", "date"]).reset_index(drop=True)


def _baht(text) -> float | None:
    m = re.search(r"[-+]?\d*\.?\d+", str(text or "").replace(",", ""))
    return float(m.group()) if m else None


def load_cash_dividends(root: Path = RAW_EFIN) -> pd.DataFrame:
    """Cash dividends per share by XD date from saved benefit pages.

    Each saved page is an efin_set_stock_benefit_get response: data is a
    list of {"symbol", "XD": [ {date, type_en, dividend_baht_shares_en, ...} ]}.
    Stock dividends (type_en without "Cash") are skipped.
    """
    out = []
    for _, payload in _pages("benefits", root):
        for item in payload.get("data", []):
            for r in item.get("XD") or []:
                if "cash" not in str(r.get("type_en", "")).lower():
                    continue
                dps = _baht(r.get("dividend_baht_shares_en"))
                if dps is None or not r.get("date"):
                    continue
                out.append({"symbol": item["symbol"], "xd_date": pd.Timestamp(r["date"]), "dps": dps})
    return pd.DataFrame(out, columns=["symbol", "xd_date", "dps"]).drop_duplicates()
