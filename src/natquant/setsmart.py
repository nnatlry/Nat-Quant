"""Read SETSMART "Historical Indices - Trading & Statistics" exports.

SETSMART's ".xls" download is really an HTML page. The data table has two
header rows ("Trading"/"Statistics" groups, then column names) followed by
one row per trading day, newest first.
"""
from pathlib import Path

import numpy as np
import pandas as pd

COLUMNS = {
    "Date": "date",
    "Prior": "prior",
    "Open": "open",
    "High": "high",
    "Low": "low",
    "Close": "close",
    "Chg.": "chg",
    "%Chg.": "pct_chg",
    "Total Volume (Shares)": "volume_shares",
    "Total Value (Baht)": "value_baht",
    "Market Cap (Baht)": "market_cap",
    "P/E* (Times)": "pe",
    "P/BV* (Times)": "pbv",
    "Dividend Yield (%)": "dividend_yield",
    "Turnover Ratio (%)": "turnover_ratio",
    "Index EPS": "index_eps",
    "Beta**": "beta",
}


def read_index_export(path: Path) -> pd.DataFrame:
    """Parse one SETSMART index export into a tidy daily DataFrame."""
    tables = pd.read_html(path)
    raw = max(tables, key=lambda t: t.shape[0])
    header = raw.iloc[1].tolist()
    body = raw.iloc[2:].copy()
    body.columns = header
    body = body.rename(columns=COLUMNS)[list(COLUMNS.values())]
    body["date"] = pd.to_datetime(body["date"], format="%d/%m/%Y")
    for col in body.columns.drop("date"):
        body[col] = pd.to_numeric(body[col].replace("-", np.nan), errors="coerce")
    return body.sort_values("date").reset_index(drop=True)


def read_index_exports(paths) -> pd.DataFrame:
    """Read several exports covering consecutive periods and stitch them.

    Overlapping dates must agree on the close; otherwise we raise rather
    than silently pick one file.
    """
    frames = [read_index_export(Path(p)) for p in paths]
    df = pd.concat(frames, ignore_index=True)
    dup = df[df.duplicated("date", keep=False)]
    if not dup.empty:
        spread = dup.groupby("date")["close"].agg(lambda s: s.max() - s.min())
        if (spread > 1e-6).any():
            raise ValueError(f"Overlapping files disagree on {spread[spread > 0].index.tolist()}")
    df = df.drop_duplicates("date").sort_values("date").set_index("date")
    return df
