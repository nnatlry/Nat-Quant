import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from natquant.benchmark import approximate_tri  # noqa: E402
from natquant.total_return import total_return_index  # noqa: E402
from natquant.universe import membership_matrix, review_dates, select_universe  # noqa: E402


def test_total_return_adds_dividend_on_xd_day():
    idx = pd.bdate_range("2020-01-01", periods=4)
    close = pd.Series([100.0, 100.0, 95.0, 95.0], index=idx)
    div = pd.Series([5.0], index=[idx[2]])
    tr = total_return_index(close, div)
    assert np.isclose(tr["total_return"].iloc[2], 0.0)
    assert np.isclose(tr["tr_index"].iloc[-1], 1.0)


def test_dividend_on_non_trading_day_moves_forward():
    idx = pd.DatetimeIndex(["2020-01-01", "2020-01-03"])
    tr = total_return_index(pd.Series([10.0, 9.0], index=idx), pd.Series([1.0], index=[pd.Timestamp("2020-01-02")]))
    assert np.isclose(tr["total_return"].iloc[1], 0.0)


def test_approx_tri_one_year_flat_price_earns_yield():
    idx = pd.date_range("2020-01-01", "2020-12-31", freq="D")
    df = pd.DataFrame({"close": 100.0, "dividend_yield": 3.65}, index=idx)
    tri = approximate_tri(df, base_value=1.0)
    assert abs(tri["tri_approx"].iloc[-1] - 1.0365) < 0.002


def test_universe_is_point_in_time_and_effective_next_day():
    days = pd.bdate_range("2020-06-01", "2021-01-29")
    rd = review_dates(days)
    snaps = pd.DataFrame({
        "review_date": [rd[0], rd[0], rd[1], rd[1]],
        "symbol": ["A", "B", "B", "C"],
        "market_cap": [10, 5, 7, 9],
    })
    sel = select_universe(snaps, size=1)
    assert sel["symbol"].tolist() == ["A", "C"]
    m = membership_matrix(sel, days)
    assert not m.loc[rd[0], "A"] and m.loc[days[days > rd[0]][0], "A"]
    assert not m.loc[days[days > rd[1]][0], "A"] and m.loc[days[-1], "C"]
