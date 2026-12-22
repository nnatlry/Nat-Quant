"""Brief item 5: compare the self-written methods with library implementations.

Usage: python scripts/method_check.py   (after build_quarterly.py train and test)
Writes data/processed/method_check.md.

Self-written (src/natquant/backtest.py)          Library reference
1. ols_newey_west: OLS with Newey-West SE        statsmodels OLS, cov_type="HAC", maxlags=1, use_correction=True
2. information_coefficient: Spearman rank IC     scipy.stats.spearmanr
3. t_critical: Student-t critical value          scipy.stats.t.ppf
The comparison runs on the real regressions and signals used in the reports.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.api as sm  # noqa: E402
from scipy import stats  # noqa: E402

from natquant import backtest as B  # noqa: E402
from natquant import quarterly as Q  # noqa: E402
from natquant.config import PROCESSED  # noqa: E402

SIGNALS = ["quality", "quality_roe8med", "reversal"]
TOP_N = 20
tri = pd.read_csv(PROCESSED / "set100_tri_approx.csv")
panel = Q.load_panel()

ols_rows, ic_rows = [], []
for period, suffix in [("train", ""), ("test", "_test")]:
    sig = pd.read_csv(PROCESSED / f"signals_q{suffix}.csv", parse_dates=["qend"])
    rets = pd.read_csv(PROCESSED / f"returns_q{suffix}.csv", parse_dates=["qend"])
    qends = sorted(sig["qend"].unique())
    bench = B.quarterly_benchmark(tri, qends)
    factors = B.build_factors(sig, rets, panel, bench)
    for col in SIGNALS:
        # 1. Newey-West OLS on the active return of the top-20 portfolio
        y = B.top_n_portfolio(sig, col, TOP_N)["return"] - bench
        mine = B.ols_newey_west(y, factors, lags=1)
        df = pd.concat([y.rename("y"), factors], axis=1).dropna()
        lib = sm.OLS(df["y"], sm.add_constant(df[factors.columns])).fit(
            cov_type="HAC", cov_kwds={"maxlags": 1, "use_correction": True})
        lib_coef = lib.params.rename({"const": "alpha"})
        lib_se = lib.bse.rename({"const": "alpha"})
        ols_rows.append({"period": period, "signal": col,
                         "max abs coef diff": float((mine["coef"] - lib_coef[mine.index]).abs().max()),
                         "max abs SE diff": float((mine["se"] - lib_se[mine.index]).abs().max()),
                         "max abs t diff": float((mine["t"] - (lib_coef / lib_se)[mine.index]).abs().max()),
                         "alpha t (mine)": float(mine.loc["alpha", "t"]),
                         "alpha t (statsmodels)": float(lib_coef["alpha"] / lib_se["alpha"])})
        # 2. Spearman IC per date
        ic = B.information_coefficient(sig, col)
        d = sig.dropna(subset=[col, "fwd_return"])
        ref = d.groupby("qend").apply(lambda g: stats.spearmanr(g[col], g["fwd_return"]).statistic,
                                      include_groups=False)
        ic_rows.append({"period": period, "signal": col, "dates": len(ic),
                        "max abs IC diff": float((ic - ref).abs().max()),
                        "mean IC (mine)": float(ic.mean()), "mean IC (scipy)": float(ref.mean())})

t_rows = []
for a, df_ in [(0.05, 9), (0.05, 21), (0.05 / 3, 9), (0.05 / 3, 21), (0.01, 30)]:
    mine = B.t_critical(a, df_)
    ref = float(stats.t.ppf(1 - a / 2, df_))
    t_rows.append({"two-sided alpha": a, "df": df_, "mine": mine, "scipy": ref, "abs diff": abs(mine - ref)})


def table(rows, fmt):
    cols = list(rows[0])
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(fmt.get(c, "{}").format(r[c]) for c in cols) + " |")
    return out


def bound(x: float) -> str:
    """Report a difference as an upper bound, so the report is identical across machines."""
    for b in (1e-12, 1e-10, 1e-8, 1e-6, 1e-4):
        if x < b:
            return f"< {b:.0e}"
    return f"{x:.2e}"


class _Bound:
    def format(self, x):
        return bound(x)


E = _Bound()
L = ["# Self-written methods compared with library implementations", "",
     "| method | self-written (file) | library reference | largest difference over all cases |",
     "|---|---|---|---|",
     f"| OLS with Newey-West SE (lag 1) | `backtest.ols_newey_west` | statsmodels {sm.__version__} OLS HAC, use_correction | "
     f"coef {bound(max(r['max abs coef diff'] for r in ols_rows))}, SE {bound(max(r['max abs SE diff'] for r in ols_rows))} |",
     f"| Spearman rank IC | `backtest.information_coefficient` | scipy `stats.spearmanr` | "
     f"{bound(max(r['max abs IC diff'] for r in ic_rows))} |",
     f"| Student-t critical value | `backtest.t_critical` | scipy `stats.t.ppf` | {bound(max(r['abs diff'] for r in t_rows))} |",
     "",
     "## 1. Newey-West OLS (factor regression of top-20 active return, every signal and period)", ""]
L += table(ols_rows, {"max abs coef diff": E, "max abs SE diff": E, "max abs t diff": E,
                      "alpha t (mine)": "{:.4f}", "alpha t (statsmodels)": "{:.4f}"})
L += ["", "## 2. Spearman rank IC (per formation date)", ""]
L += table(ic_rows, {"max abs IC diff": E, "mean IC (mine)": "{:.6f}", "mean IC (scipy)": "{:.6f}"})
L += ["", "## 3. Student-t critical values (used for the Bonferroni hurdles)", ""]
L += table(t_rows, {"two-sided alpha": "{:.4f}", "mine": "{:.6f}", "scipy": "{:.6f}", "abs diff": E})
L.append("")
(PROCESSED / "method_check.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
