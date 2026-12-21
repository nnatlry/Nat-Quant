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
