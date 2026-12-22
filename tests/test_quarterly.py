import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from natquant import quarterly as Q  # noqa: E402

T = pd.Timestamp


def test_publication_lag_interim_vs_annual():
    # December year-end: Q4 statement is annual (90 days), Q1 is interim (45 days)
    assert Q.available_date("PTT", T("2020-12-31")) == T("2021-03-31")
    assert Q.available_date("PTT", T("2021-03-31")) == T("2021-05-15")
    # March year-end company: March is the annual statement
    assert Q.available_date("BTS", T("2021-03-31")) == T("2021-06-29")
    assert Q.available_date("BTS", T("2020-12-31")) == T("2021-02-14")


def test_publication_lag_follows_fiscal_year_change():
    # KTIS switched from December to September year-end from 2018-09-30
    assert Q.available_date("KTIS", T("2017-12-31")) == T("2017-12-31") + pd.Timedelta(days=90)
    assert Q.available_date("KTIS", T("2018-12-31")) == T("2018-12-31") + pd.Timedelta(days=45)
    assert Q.available_date("KTIS", T("2019-09-30")) == T("2019-09-30") + pd.Timedelta(days=90)


def test_to_qend_maps_to_quarter_end_on_or_before():
    assert Q.to_qend(T("2020-06-30")) == T("2020-06-30")
    assert Q.to_qend(T("2020-05-31")) == T("2020-03-31")  # AEONTS-style month
    assert Q.to_qend(T("2020-01-31")) == T("2019-12-31")  # KSL-style month


def _panel(rows):
    df = pd.DataFrame(rows, columns=["symbol", "qend", "mcap_m", "dy", "listing_status"])
    df["qend"] = pd.to_datetime(df["qend"])
    return df


QS = ["2020-03-31", "2020-06-30", "2020-09-30"]


def test_jump_flagged_relative_to_market_and_fixed_by_override():
    rows = []
    for i in range(5):  # market rises 10% each quarter
        rows += [(f"S{i}", q, 100 * 1.1 ** k, 4.0, "Listed") for k, q in enumerate(QS)]
    rows += [("BIG", q, m, 0.0, "Listed") for q, m in zip(QS, [100, 300, 330])]  # 3x: share issue?
    p = _panel(rows)
    r = Q.quarter_returns(p).set_index(["symbol", "qend"])
    assert not r.loc[("S0", T(QS[0])), "jump"]
    assert np.isclose(r.loc[("S0", T(QS[0])), "total_return"], 0.10 + 0.01)
    assert r.loc[("BIG", T(QS[0])), "jump"] and np.isnan(r.loc[("BIG", T(QS[0])), "total_return"])

    ovr = pd.DataFrame({"symbol": ["BIG"], "qend": [QS[0]], "close_start": [10.0], "close_end": [12.0],
                        "price_return": [np.nan]})
    r = Q.quarter_returns(p, ovr).set_index(["symbol", "qend"])
    assert not r.loc[("BIG", T(QS[0])), "jump"]
    assert np.isclose(r.loc[("BIG", T(QS[0])), "total_return"], 0.20)


def test_exit_returns_for_delisted_names():
    rows = [("OK", q, 100.0, 0.0, "Listed") for q in QS]
    rows += [("TND", QS[0], 50.0, 4.0, "Delisted"), ("TND", QS[1], 50.0, 4.0, "Delisted")]
    rows += [("GL", QS[0], 50.0, 4.0, "Delisted")]  # in WIPED_OUT
    r = Q.quarter_returns(_panel(rows)).set_index(["symbol", "qend"])
    assert r.loc[("TND", T(QS[1])), "exit"]
    assert np.isclose(r.loc[("TND", T(QS[1])), "total_return"], 0.01)  # 0% price + DY/4
    assert np.isclose(r.loc[("GL", T(QS[0])), "total_return"], -1.0)


def test_membership_holds_two_quarters_and_drops_untradable():
    univ = pd.DataFrame({"review_qend": pd.to_datetime(["2020-06-30", "2020-06-30"]), "symbol": ["A", "B"]})
    m = Q.membership(univ)
    assert set(m["qend"]) == {T("2020-06-30"), T("2020-09-30")}
    panel = _panel([("A", "2020-06-30", 1.0, 0, "Listed"), ("A", "2020-09-30", 1.0, 0, "Listed"),
                    ("B", "2020-06-30", 1.0, 0, "Delisted")])
    live = Q.drop_untradable(m, panel)
    assert len(live) == 3 and not ((live["symbol"] == "B") & (live["qend"] == T("2020-09-30"))).any()


def test_fundamentals_not_used_before_publication():
    p = pd.DataFrame({
        "symbol": ["A", "A"],
        "fin_state": pd.to_datetime(["2020-09-30", "2020-12-31"]),
        "roe": [10.0, 20.0], "de": [1.0, 1.0], "sector_code": ["X", "X"],
    })
    p["available"] = [Q.available_date("A", f) for f in p["fin_state"]]
    got = Q.latest_fundamentals(p, [T("2020-12-31"), T("2021-03-31")]).set_index("qend")
    # At 2020-12-31 the Q4 statement is not out yet (annual: +90 days), so Q3 is used
    assert got.loc[T("2020-12-31"), "roe"] == 10.0
    assert got.loc[T("2021-03-31"), "roe"] == 20.0


def test_top_n_turnover_and_newey_west_ols():
    from natquant import backtest as B
    sig = pd.DataFrame({
        "qend": pd.to_datetime(["2020-03-31"] * 3 + ["2020-06-30"] * 3),
        "symbol": ["A", "B", "C", "A", "B", "C"],
        "s": [3, 2, 1, 1, 2, 3], "fwd_return": [0.1, 0.0, -0.1, 0.2, 0.0, 0.4]})
    port = B.top_n_portfolio(sig, "s", n=2)
    assert np.allclose(port["return"], [0.05, 0.2])
    assert np.isclose(port["turnover"].iloc[1], 0.5)  # A replaced by C
    rng = np.random.default_rng(0)
    x = pd.Series(rng.normal(size=200))
    y = 0.01 + 0.5 * x + pd.Series(rng.normal(scale=0.01, size=200))
    t = B.ols_newey_west(y, x.to_frame("x"))
    assert abs(t.loc["alpha", "coef"] - 0.01) < 0.005 and abs(t.loc["x", "coef"] - 0.5) < 0.01


def test_multiple_testing_thresholds():
    from natquant import backtest as B
    assert abs(B.t_critical(0.05) - 1.95996) < 1e-4
    assert abs(B.t_critical(0.05, df=10) - 2.22814) < 1e-3   # textbook t table
    assert abs(B.bonferroni_threshold(3) - 2.39398) < 1e-4


def test_monotonicity_and_residual_ic():
    import numpy as np
    import pandas as pd
    from natquant import backtest as B
    m = B.monotonicity(pd.Series([0.01, 0.02, 0.015, 0.03, 0.04]))
    assert m["breaks"] == 1 and not m["monotone_up"] and abs(m["rank_corr"] - 0.9) < 1e-9
    rng = np.random.default_rng(0)
    n = 400
    ctrl = rng.normal(size=n)
    sig = pd.DataFrame({"qend": "2020-03-31", "a": ctrl + rng.normal(size=n), "b": ctrl,
                        "fwd_return": ctrl})
    # a predicts returns only through the control, so its residual IC is about zero
    assert B.information_coefficient(sig, "a").iloc[0] > 0.5
    assert abs(B.residual_ic(sig, "a", "b").iloc[0]) < 0.15
    assert abs(B.signal_rank_correlation(sig, "b", "b").iloc[0] - 1) < 1e-9


def test_newey_west_matches_statsmodels():
    import numpy as np
    import pandas as pd
    import statsmodels.api as sm
    from natquant import backtest as B
    rng = np.random.default_rng(3)
    X = pd.DataFrame(rng.normal(size=(40, 3)), columns=["a", "b", "c"])
    y = pd.Series(0.01 + X @ [0.5, -0.2, 0.1] + rng.normal(scale=0.3, size=40))
    mine = B.ols_newey_west(y, X, lags=1)
    lib = sm.OLS(y, sm.add_constant(X)).fit(cov_type="HAC", cov_kwds={"maxlags": 1, "use_correction": True})
    assert np.allclose(mine["coef"].to_numpy(), lib.params.to_numpy(), atol=1e-12)
    assert np.allclose(mine["se"].to_numpy(), lib.bse.to_numpy(), atol=1e-12)
