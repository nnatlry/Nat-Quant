"""Quarterly backtest tools for the train period.

Everything here works on ``signals_q.csv`` (one row per formation date and
member, with the signal values known at that date and ``fwd_return``, the
total return over the following quarter) plus a benchmark return series.

* ``quantile_returns``  equal-weight return of signal quintiles
* ``information_coefficient``  rank correlation of signal and next return
* ``top_n_portfolio``  long-only, equal-weight top-N, with turnover
* ``build_factors``  market, size, value (dividend-yield proxy), momentum
* ``ols_newey_west``  regression with HAC standard errors
* ``performance``  annualised summary statistics
* ``signal_rank_correlation`` / ``residual_ic``  overlap with a comparison signal
* ``monotonicity``  are quintile returns ordered by signal rank?
* ``t_critical`` / ``bonferroni_threshold``  multiple-testing hurdles
"""
from __future__ import annotations

import numpy as np
import pandas as pd

PERIODS_PER_YEAR = 4


def quarterly_benchmark(tri: pd.DataFrame, qends: list[pd.Timestamp]) -> pd.Series:
    """Benchmark return over the quarter after each ``qend``.

    ``tri`` has columns date and tri_approx (daily).  The level at a quarter
    end is the last trading day on or before it.
    """
    s = tri.set_index(pd.to_datetime(tri["date"]))["tri_approx"].sort_index()
    ends = sorted(set(qends) | {(pd.Period(q, "Q") + 1).end_time.normalize() for q in qends})
    lvl = pd.Series({q: s[:q].iloc[-1] for q in ends})
    nxt = {q: (pd.Period(q, "Q") + 1).end_time.normalize() for q in qends}
    return pd.Series({q: lvl[nxt[q]] / lvl[q] - 1 for q in qends}, name="benchmark").sort_index()


def quantile_returns(sig: pd.DataFrame, col: str, n: int = 5) -> pd.DataFrame:
    """Mean next-quarter return of each signal quantile (Q1 low ... Qn high)."""
    d = sig.dropna(subset=[col, "fwd_return"]).copy()
    d["bucket"] = d.groupby("qend")[col].transform(
        lambda x: pd.qcut(x.rank(method="first"), n, labels=False) + 1)
    out = d.groupby(["qend", "bucket"])["fwd_return"].mean().unstack()
    out.columns = [f"Q{int(c)}" for c in out.columns]
    out[f"Q{n}-Q1"] = out[f"Q{n}"] - out["Q1"]
    return out


def information_coefficient(sig: pd.DataFrame, col: str) -> pd.Series:
    """Spearman rank correlation of the signal with next-quarter return, per date."""
    d = sig.dropna(subset=[col, "fwd_return"])
    return d.groupby("qend").apply(
        lambda g: g[col].rank().corr(g["fwd_return"].rank()), include_groups=False).rename(f"ic_{col}")


def top_n_portfolio(sig: pd.DataFrame, col: str, n: int = 20) -> pd.DataFrame:
    """Equal-weight the ``n`` highest-signal members each quarter.

    Returns per date: portfolio return and one-way turnover (share of the
    portfolio replaced, ignoring drift within the quarter).
    """
    d = sig.dropna(subset=[col, "fwd_return"])
    picks = d.sort_values(col, ascending=False).groupby("qend").head(n)
    ret = picks.groupby("qend")["fwd_return"].mean().rename("return")
    held = picks.groupby("qend")["symbol"].apply(set)
    turnover, prev = [], None
    for q in held.index:
        cur = held[q]
        turnover.append(np.nan if prev is None else 1 - len(cur & prev) / len(cur))
        prev = cur
    return pd.DataFrame({"return": ret, "turnover": pd.Series(turnover, index=held.index), "n": picks.groupby("qend").size()})


def _long_short(d: pd.DataFrame, col: str, q: float = 0.3) -> pd.Series:
    def one(g):
        g = g.dropna(subset=[col, "fwd_return"])
        lo, hi = g[col].quantile(q), g[col].quantile(1 - q)
        return g.loc[g[col] >= hi, "fwd_return"].mean() - g.loc[g[col] <= lo, "fwd_return"].mean()
    return d.groupby("qend").apply(one, include_groups=False)


def build_factors(sig: pd.DataFrame, returns: pd.DataFrame, panel: pd.DataFrame,
                  bench: pd.Series, rf_annual: float = 0.0) -> pd.DataFrame:
    """Factor returns over the quarter after each formation date, from the universe.

    MKT  benchmark minus risk-free (``rf_annual`` per year, default 0)
    SMB  small minus big by market cap (bottom 30% minus top 30%)
    HML  high minus low trailing dividend yield (value proxy: Efin book
         values were not pulled, see WORKLOG)
    MOM  winners minus losers on the return from 4 quarters ago to 1
         quarter ago (the 12-1 month idea at quarterly frequency)
    All long-short legs are equal-weight, 30/40/30 splits.
    """
    d = sig[["qend", "symbol", "fwd_return"]].merge(
        panel[["symbol", "qend", "mcap_m", "dy"]], on=["symbol", "qend"], how="left")
    r = returns.sort_values(["symbol", "qend"]).copy()
    lr = np.log1p(r["total_return"].clip(lower=-0.9999))  # -100% exits stay finite
    # sum of log returns of quarters t-4..t-2 = return earned from 4Q ago to 1Q ago
    r["mom"] = lr.groupby(r["symbol"]).transform(lambda x: x.shift(2).rolling(3, min_periods=3).sum())
    d = d.merge(r[["symbol", "qend", "mom"]], on=["symbol", "qend"], how="left")
    d["neg_mcap"] = -d["mcap_m"]
    f = pd.DataFrame({
        "MKT": bench.reindex(sorted(d["qend"].unique())) - rf_annual / PERIODS_PER_YEAR,
        "SMB": _long_short(d, "neg_mcap"),
        "HML": _long_short(d, "dy"),
        "MOM": _long_short(d, "mom"),
    })
    return f


def ols_newey_west(y: pd.Series, X: pd.DataFrame, lags: int = 1) -> pd.DataFrame:
    """OLS of y on X plus a constant, Newey-West (Bartlett) standard errors."""
    df = pd.concat([y.rename("y"), X], axis=1).dropna()
    Y = df["y"].to_numpy()
    Z = np.column_stack([np.ones(len(df)), df[X.columns].to_numpy()])
    n, k = Z.shape
    ZtZ_inv = np.linalg.inv(Z.T @ Z)
    beta = ZtZ_inv @ Z.T @ Y
    u = Y - Z @ beta
    S = (Z * u[:, None]).T @ (Z * u[:, None])
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        G = (Z[L:] * u[L:, None]).T @ (Z[:-L] * u[:-L, None])
        S += w * (G + G.T)
    cov = ZtZ_inv @ S @ ZtZ_inv * n / (n - k)
    se = np.sqrt(np.diag(cov))
    names = ["alpha"] + list(X.columns)
    out = pd.DataFrame({"coef": beta, "se": se, "t": beta / se}, index=names)
    out.attrs["r2"] = 1 - (u @ u) / ((Y - Y.mean()) @ (Y - Y.mean()))
    out.attrs["n"] = n
    return out


def performance(ret: pd.Series, bench: pd.Series | None = None) -> dict:
    """Annualised mean (geometric), volatility, Sharpe (rf = 0), max drawdown,
    and against a benchmark: excess return, tracking error, information ratio."""
    r = ret.dropna()
    wealth = (1 + r).cumprod()
    out = {
        "quarters": len(r),
        "ann_return": wealth.iloc[-1] ** (PERIODS_PER_YEAR / len(r)) - 1,
        "ann_vol": r.std() * np.sqrt(PERIODS_PER_YEAR),
        "sharpe": r.mean() / r.std() * np.sqrt(PERIODS_PER_YEAR),
        "max_drawdown": (wealth / wealth.cummax() - 1).min(),
    }
    if bench is not None:
        b = bench.reindex(r.index)
        active = r - b
        bw = (1 + b).cumprod()
        out["bench_ann_return"] = bw.iloc[-1] ** (PERIODS_PER_YEAR / len(b)) - 1
        out["ann_excess"] = out["ann_return"] - out["bench_ann_return"]
        out["tracking_error"] = active.std() * np.sqrt(PERIODS_PER_YEAR)
        out["info_ratio"] = active.mean() / active.std() * np.sqrt(PERIODS_PER_YEAR)
        out["hit_rate"] = (active > 0).mean()
    return out


def signal_rank_correlation(sig: pd.DataFrame, a: str, b: str) -> pd.Series:
    """Spearman correlation between two signals across members, per date."""
    d = sig.dropna(subset=[a, b])
    return d.groupby("qend").apply(
        lambda g: g[a].rank().corr(g[b].rank()), include_groups=False).rename(f"rho_{a}_{b}")


def residual_ic(sig: pd.DataFrame, col: str, control: str) -> pd.Series:
    """IC of the part of ``col`` not explained by ``control``.

    Each date: rank both signals, regress rank(col) on rank(control) by OLS,
    then take the Spearman correlation of the residual with next-quarter return.
    """
    d = sig.dropna(subset=[col, control, "fwd_return"])

    def one(g: pd.DataFrame) -> float:
        y = g[col].rank().to_numpy()
        x = g[control].rank().to_numpy()
        xc = x - x.mean()
        beta = (xc @ (y - y.mean())) / (xc @ xc)
        resid = pd.Series(y - y.mean() - beta * xc, index=g.index)
        return resid.rank().corr(g["fwd_return"].rank())

    return d.groupby("qend").apply(one, include_groups=False).rename(f"ric_{col}_{control}")


def monotonicity(means: pd.Series) -> dict:
    """Summarise whether quintile means (Q1..Qn, in order) rise with the signal.

    rank_corr: Spearman correlation between quintile number and mean return
    (+1 = perfectly increasing). breaks: adjacent pairs where the mean falls.
    """
    m = means.to_numpy()
    q = np.arange(1, len(m) + 1)
    rank_corr = float(pd.Series(q).corr(pd.Series(m).rank()))
    breaks = int((np.diff(m) < 0).sum())
    return {"rank_corr": rank_corr, "breaks": breaks, "monotone_up": breaks == 0,
            "top_minus_bottom": float(m[-1] - m[0])}


def _t_cdf(x: float, df: int) -> float:
    """Student-t CDF by numerical integration of the density (no scipy)."""
    from math import gamma, pi, sqrt
    c = gamma((df + 1) / 2) / (sqrt(df * pi) * gamma(df / 2))
    grid = np.linspace(0.0, abs(x), 20001)
    dens = c * (1 + grid ** 2 / df) ** (-(df + 1) / 2)
    half = float(np.sum((dens[1:] + dens[:-1]) / 2 * np.diff(grid)))
    return 0.5 + half if x >= 0 else 0.5 - half


def t_critical(alpha_two_sided: float, df: int | None = None) -> float:
    """Two-sided critical value: normal if ``df`` is None, otherwise Student t."""
    from statistics import NormalDist
    target = 1 - alpha_two_sided / 2
    if df is None:
        return NormalDist().inv_cdf(target)
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _t_cdf(mid, df) < target else (lo, mid)
    return (lo + hi) / 2


def bonferroni_threshold(n_tests: int, alpha: float = 0.05, df: int | None = None) -> float:
    """|t| needed for family-wise significance ``alpha`` over ``n_tests`` tests."""
    return t_critical(alpha / n_tests, df)
