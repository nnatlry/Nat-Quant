"""Approximate SET100 Total Return Index from the SET100 price index.

SET computes TRI as

    TRI_t = TRI_{t-1} * (I_t + ID_t) / I_{t-1}

where I is the price index and ID_t the index dividend points that go
ex on day t. SETSMART's price-index export does not give ID_t, but it
does give the index's trailing dividend yield DY (%). We spread that
yield evenly over calendar time:

    ID_t ~= I_{t-1} * DY_{t-1} / 100 * (days between t-1 and t) / 365

This gets the annual dividend contribution right (to within how well
trailing DY tracks the coming year's payouts) but smooths away the
seasonality: Thai dividends cluster around Mar-May and Aug-Sep, so
monthly benchmark returns are slightly too high in other months and too
low in XD-heavy months. Replace with the official SET100 TRI if it
becomes available (``load_official_tri``).
"""
from pathlib import Path

import pandas as pd


def approximate_tri(index_df: pd.DataFrame, base_value: float = 1000.0) -> pd.DataFrame:
    """Return a DataFrame with price index, dividend points and approximate TRI.

    ``index_df`` needs a DatetimeIndex and columns ``close`` and
    ``dividend_yield`` (percent).
    """
    df = index_df[["close", "dividend_yield"]].sort_index().copy()
    if df["close"].isna().any():
        raise ValueError("price index has missing closes")
    dy = df["dividend_yield"].ffill()
    prev_close = df["close"].shift(1)
    gap_days = df.index.to_series().diff().dt.days
    div_points = prev_close * dy.shift(1) / 100.0 * gap_days / 365.0

    gross = (df["close"] + div_points) / prev_close
    gross.iloc[0] = 1.0
    out = pd.DataFrame(
        {
            "price_index": df["close"],
            "dividend_yield": dy,
            "div_points": div_points.fillna(0.0),
            "price_return": df["close"].pct_change().fillna(0.0),
            "total_return": gross - 1.0,
        }
    )
    out["tri_approx"] = base_value * gross.cumprod()
    return out


def load_official_tri(path: Path) -> pd.Series:
    """Load an official TRI series saved as CSV with columns date,tri."""
    s = pd.read_csv(path, parse_dates=["date"]).set_index("date")["tri"].sort_index()
    return s.rename("tri_official")
