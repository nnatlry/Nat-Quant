"""Costs, configurations, overfitting checks and risk rules (brief items 4, 6 and 7).

All functions work on quarterly data: ``sig`` (signals_q*.csv: one row per
formation date and member, with ``fwd_return`` over the next quarter) and a
market-cap column for weighting.

* ``portfolio``  top-N weights (equal or cap-weighted), gross and net returns, drift-adjusted turnover
* ``breakeven_cost``  cost per side at which net Sharpe equals a target Sharpe
* ``deflated_sharpe``  Bailey and Lopez de Prado (2014), written from the formula
* ``var_es``  historical Value at Risk and Expected Shortfall
* ``relative_drawdown``  drawdown of portfolio wealth divided by benchmark wealth
* ``apply_kill_rule``  switch to the benchmark once the kill rule fires
"""
from __future__ import annotations

from math import e, sqrt
from statistics import NormalDist

import numpy as np
import pandas as pd

PERIODS_PER_YEAR = 4
EULER_GAMMA = 0.5772156649015329


def portfolio(sig: pd.DataFrame, col: str, n: int, weighting: str, cost_per_side: float,
              mcap: pd.DataFrame | None = None) -> pd.DataFrame:
    """Long-only top-``n`` portfolio by ``col``, rebalanced every formation date.

    weighting: "equal" or "cap" (weights proportional to market cap at formation;
    ``mcap`` needs columns symbol, qend, mcap_m).
    Turnover at each formation = sum |new weight - drifted old weight| (buys plus
    sells; the first date counts the initial purchase, 1.0). Cost charged that
    quarter = turnover x ``cost_per_side``.
    Returns per date: gross, turnover, cost, net, n.
    """
    d = sig.dropna(subset=[col, "fwd_return"])
    picks = d.sort_values(col, ascending=False).groupby("qend").head(n)
    if weighting == "cap":
        picks = picks.merge(mcap[["symbol", "qend", "mcap_m"]], on=["symbol", "qend"], how="left")
        picks["w"] = picks["mcap_m"] / picks.groupby("qend")["mcap_m"].transform("sum")
    elif weighting == "equal":
        picks = picks.assign(w=1.0 / picks.groupby("qend")["symbol"].transform("count"))
    else:
        raise ValueError(weighting)
    rows, drifted = [], pd.Series(dtype=float)
    for q, g in picks.groupby("qend", sort=True):
        w = g.set_index("symbol")["w"]
        r = g.set_index("symbol")["fwd_return"]
        allsym = w.index.union(drifted.index)
        turnover = float((w.reindex(allsym, fill_value=0) - drifted.reindex(allsym, fill_value=0)).abs().sum())
        gross = float((w * r).sum())
        grown = w * (1 + r)
        drifted = grown / grown.sum() if grown.sum() > 0 else grown * 0
        cost = turnover * cost_per_side
        rows.append({"qend": q, "gross": gross, "turnover": turnover, "cost": cost,
                     "net": gross - cost, "n": len(w)})
    return pd.DataFrame(rows).set_index("qend")


def sharpe(r: pd.Series) -> float:
    """Annualised Sharpe ratio, rf = 0."""
    r = r.dropna()
    return float(r.mean() / r.std() * sqrt(PERIODS_PER_YEAR))


def breakeven_cost(port: pd.DataFrame, cost_per_side: float, target_sharpe: float) -> float:
    """Cost per side at which the net Sharpe equals ``target_sharpe``.

    Net return is linear in cost: gross - c x turnover. Returns nan if the
    strategy is below the target even at zero cost.
    """
    gross, to = port["gross"], port["turnover"]
    f = lambda c: sharpe(gross - c * to) - target_sharpe  # noqa: E731
    if f(0.0) <= 0:
        return float("nan")
    lo, hi = 0.0, 1.0
    if f(hi) > 0:
        return float("inf")
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def expected_max_sharpe(var_sr: float, n_trials: int) -> float:
    """Expected maximum of ``n_trials`` per-period Sharpe ratios under the null of no skill."""
    z = NormalDist().inv_cdf
    return sqrt(var_sr) * ((1 - EULER_GAMMA) * z(1 - 1 / n_trials)
                           + EULER_GAMMA * z(1 - 1 / (n_trials * e)))


def deflated_sharpe(r: pd.Series, trial_sharpes: list[float]) -> dict:
    """Deflated Sharpe Ratio (Bailey and Lopez de Prado 2014).

    r: per-period returns of the selected strategy.
    trial_sharpes: per-period (not annualised) Sharpe of every configuration tried.
    DSR = P(true SR > SR0), SR0 = expected max Sharpe of the trials under no skill,
    adjusted for sample length, skewness and kurtosis of r.
    """
    r = r.dropna().to_numpy()
    t = len(r)
    sr = r.mean() / r.std(ddof=1)
    c = r - r.mean()
    m2 = (c ** 2).mean()
    skew = (c ** 3).mean() / m2 ** 1.5
    kurt = (c ** 4).mean() / m2 ** 2          # not excess: normal = 3
    var_sr = float(np.var(trial_sharpes, ddof=1))
    sr0 = expected_max_sharpe(var_sr, len(trial_sharpes))
    denom = sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2)
    z = (sr - sr0) * sqrt(t - 1) / denom
    return {"sr": sr, "sr0": sr0, "n_trials": len(trial_sharpes), "var_sr": var_sr,
            "skew": skew, "kurt": kurt, "T": t, "dsr": NormalDist().cdf(z),
            "psr_vs_zero": NormalDist().cdf(sr * sqrt(t - 1) / denom)}


def var_es(r: pd.Series, level: float = 0.95) -> tuple[float, float]:
    """Historical VaR and ES as positive loss numbers.

    VaR = minus the (1 - level) empirical quantile (linear interpolation);
    ES = minus the mean of returns at or below that quantile.
    """
    x = r.dropna()
    q = float(np.quantile(x, 1 - level))
    tail = x[x <= q]
    return -q, -float(tail.mean())


def relative_drawdown(port: pd.Series, bench: pd.Series) -> pd.Series:
    """Drawdown of (portfolio wealth / benchmark wealth) from its running peak, at each quarter end."""
    rel = (1 + port).cumprod() / (1 + bench.reindex(port.index)).cumprod()
    rel = pd.concat([pd.Series([1.0], index=[pd.NaT]), rel])  # start at 1 before the first quarter
    dd = rel / rel.cummax() - 1
    return dd.iloc[1:]


def max_drawdown(r: pd.Series) -> float:
    w = pd.concat([pd.Series([1.0]), (1 + r.reset_index(drop=True)).cumprod()])
    return float((w / w.cummax() - 1).min())


def apply_kill_rule(port: pd.Series, bench: pd.Series, kill_level: float) -> tuple[pd.Series, object]:
    """Hold the strategy until its relative drawdown is at or below ``kill_level``
    (a negative number) at a quarter end, then hold the benchmark from the next quarter.
    Returns the resulting return series and the quarter-end date the rule fired (or None)."""
    dd = relative_drawdown(port, bench)
    fired = dd[dd <= kill_level]
    if fired.empty:
        return port.copy(), None
    when = fired.index[0]
    out = port.copy()
    after = out.index > when
    out[after] = bench.reindex(out.index)[after]
    return out, when
