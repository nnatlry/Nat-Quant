import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from natquant import robustness as R  # noqa: E402


def _sig():
    q1, q2 = pd.Timestamp("2020-03-31"), pd.Timestamp("2020-06-30")
    return pd.DataFrame({
        "qend": [q1, q1, q1, q2, q2, q2],
        "symbol": ["A", "B", "C", "A", "B", "C"],
        "s": [3, 2, 1, 3, 1, 2],
        "fwd_return": [0.10, -0.10, 0.0, 0.0, 0.0, 0.0],
    })


def test_portfolio_turnover_and_cost():
    p = R.portfolio(_sig(), "s", 2, "equal", 0.01)
    # first date: buy everything
    assert p["turnover"].iloc[0] == 1.0
    assert abs(p["gross"].iloc[0] - 0.0) < 1e-12
    # after drift A = 0.55/1.0, B = 0.45; new weights A 0.5, C 0.5 -> |0.5-0.55| + |0-0.45| + |0.5-0| = 1.0
    assert abs(p["turnover"].iloc[1] - 1.0) < 1e-12
    assert abs(p["net"].iloc[0] - (-0.01)) < 1e-12


def test_cap_weighting():
    sig = _sig()
    mcap = sig[["symbol", "qend"]].assign(mcap_m=[300, 100, 100, 300, 100, 100])
    p = R.portfolio(sig, "s", 2, "cap", 0.0, mcap)
    assert abs(p["gross"].iloc[0] - (0.75 * 0.10 + 0.25 * -0.10)) < 1e-12


def test_var_es():
    r = pd.Series(np.arange(-10, 10) / 100)   # -10% .. 9%
    var, es = R.var_es(r, 0.95)
    assert abs(var - 0.0905) < 1e-9            # numpy linear quantile at 5%
    assert abs(es - 0.10) < 1e-9


def test_deflated_sharpe_limits():
    rng = np.random.default_rng(1)
    good = pd.Series(rng.normal(0.05, 0.02, 200))
    # many trials with widely spread Sharpes raise the hurdle
    easy = R.deflated_sharpe(good, [0.0, 0.01, -0.01])
    hard = R.deflated_sharpe(good, list(np.linspace(-3, 3, 50)))
    assert easy["dsr"] > 0.99 and hard["dsr"] < easy["dsr"]
    # SR0 grows with the number of trials
    assert R.expected_max_sharpe(0.01, 100) > R.expected_max_sharpe(0.01, 10) > 0


def test_breakeven_and_kill_rule():
    idx = pd.date_range("2020-03-31", periods=8, freq="QE")
    gross = pd.Series([0.05, 0.03, 0.04, 0.06, 0.02, 0.05, 0.03, 0.04], index=idx)
    port = pd.DataFrame({"gross": gross, "turnover": 1.0})
    be = R.breakeven_cost(port, 0.0, R.sharpe(gross) / 2)
    assert 0 < be < 0.05
    assert abs(R.sharpe(gross - be) - R.sharpe(gross) / 2) < 1e-6
    bench = pd.Series(0.0, index=idx)
    strat = pd.Series([0.0, -0.10, -0.10, 0.5, 0.5, 0.5, 0.5, 0.5], index=idx)
    out, when = R.apply_kill_rule(strat, bench, -0.15)
    assert when == idx[2]                       # relative wealth 0.81 after the third quarter
    assert (out[idx > idx[2]] == 0).all()
