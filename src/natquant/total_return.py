"""Daily total-return series for individual stocks.

Efin prices are adjusted for splits but not for dividends. We add cash
dividends back on the XD date:

    r_t = (P_t + D_t) / P_{t-1} - 1

where D_t is the cash dividend per share that went ex on day t. Stock
dividends (XD paid in shares) and rights issues (XR) change the share
count rather than pay cash; Efin's split adjustment is assumed to cover
stock dividends, and rights are ignored (document this in the report).

If a stock split happens *after* an XD date, Efin's back-adjusted price
before the split is divided by the split ratio but the dividend amount
in the benefit calendar is not. Pass ``adj_factor`` (price adjustment
factor per date, 1.0 = no adjustment) to put dividends on the same
basis; without it, the code checks for implausible yields instead.
"""
import pandas as pd

MAX_PLAUSIBLE_DIV_YIELD = 0.25  # a single cash dividend above 25% of price is flagged


def total_return_index(
    close: pd.Series,
    dividends: pd.Series | None = None,
    adj_factor: pd.Series | None = None,
    base: float = 1.0,
) -> pd.DataFrame:
    """Build a total-return index for one stock.

    close: split-adjusted close, DatetimeIndex, trading days only.
    dividends: cash dividend per share indexed by XD date (may be empty).
    adj_factor: optional split adjustment factor per date to apply to
        dividends (dividend_adjusted = dividend / factor).
    """
    close = close.sort_index().astype(float)
    div = pd.Series(0.0, index=close.index)
    if dividends is not None and len(dividends):
        d = dividends.groupby(level=0).sum()
        if adj_factor is not None:
            d = d / adj_factor.reindex(d.index).fillna(1.0)
        # An XD date on a non-trading day for this stock (e.g. suspended)
        # is moved to the next day it trades.
        pos = close.index.searchsorted(d.index)
        valid = pos < len(close.index)
        moved = pd.Series(d.values[valid], index=close.index[pos[valid]])
        div = div.add(moved.groupby(level=0).sum(), fill_value=0.0)

    prev = close.shift(1)
    ret = (close + div) / prev - 1.0
    ret.iloc[0] = 0.0
    out = pd.DataFrame({"close": close, "dividend": div, "price_return": close.pct_change(), "total_return": ret})
    out["tr_index"] = base * (1.0 + out["total_return"]).cumprod()
    out["div_yield_on_xd"] = (div / prev).where(div > 0)
    return out


def suspicious_dividends(tr: pd.DataFrame) -> pd.DataFrame:
    """Rows where a dividend looks too large relative to the prior close."""
    return tr[tr["div_yield_on_xd"] > MAX_PLAUSIBLE_DIV_YIELD]
