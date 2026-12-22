"""Theme C extra analyses, for both periods, from the files the main build already wrote.

Usage: python scripts/theme_c_extras.py   (after build_quarterly.py train/test)
Writes data/processed/theme_c_extras.md.

1. Rank correlation between quality and the comparison signal (3-month reversal), per date.
2. Does quality add information beyond reversal? IC of quality after removing its rank overlap with reversal.
3. Alpha t-stats against 1.96, 3.0 and a Bonferroni threshold for the signals tried.
4. Are the five quintile returns ordered by signal rank?

No parameter is changed: same signals, top-20 portfolios and factor model as analyze_train.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from natquant import backtest as B  # noqa: E402
from natquant import quarterly as Q  # noqa: E402
from natquant.config import PROCESSED  # noqa: E402

TOP_N = 20
SIGNALS = ["quality", "quality_roe8med", "reversal"]   # every signal backtested in this project
N_TESTS = len(SIGNALS)
COMPARISON = "reversal"

tri = pd.read_csv(PROCESSED / "set100_tri_approx.csv")
panel = Q.load_panel()
lines = ["# Theme C extra analyses", "",
         f"Signals tried (backtested) = {N_TESTS}: {', '.join(SIGNALS)}. "
         "ESG and NVDR were dropped before any backtest; the ROE and D/E halves were diagnostics only.", ""]

for period, suffix in [("train", ""), ("test", "_test")]:
    sig = pd.read_csv(PROCESSED / f"signals_q{suffix}.csv", parse_dates=["qend"])
    rets = pd.read_csv(PROCESSED / f"returns_q{suffix}.csv", parse_dates=["qend"])
    qends = sorted(sig["qend"].unique())
    bench = B.quarterly_benchmark(tri, qends)
    factors = B.build_factors(sig, rets, panel, bench)
    lines += [f"## {period.capitalize()} ({len(qends)} quarters, "
              f"{pd.Timestamp(qends[0]).date()} to {pd.Timestamp(qends[-1]).date()})", ""]

    # 1-2. overlap with reversal
    lines += ["### Overlap with the comparison signal (reversal)", "",
              "| signal | mean rank corr with reversal | min | max | IC | IC t | IC after removing reversal | t |",
              "|---|---|---|---|---|---|---|---|"]
    for col in ["quality", "quality_roe8med"]:
        rho = B.signal_rank_correlation(sig, col, COMPARISON)
        ic = B.information_coefficient(sig, col)
        ric = B.residual_ic(sig, col, COMPARISON)
        t = lambda s: s.mean() / s.std() * len(s) ** 0.5  # noqa: E731
        lines.append(f"| {col} | {rho.mean():.3f} | {rho.min():.3f} | {rho.max():.3f} | "
                     f"{ic.mean():.3f} | {t(ic):.2f} | {ric.mean():.3f} | {t(ric):.2f} |")
    lines.append("")

    # 3. multiple testing
    rows = []
    for col in SIGNALS:
        port = B.top_n_portfolio(sig, col, TOP_N)
        reg = B.ols_newey_west(port["return"] - bench, factors, lags=1)
        qr = B.quantile_returns(sig, col)
        reg_ls = B.ols_newey_west(qr["Q5-Q1"], factors, lags=1)
        for name, r in [("top-20 active", reg), ("Q5-Q1 long-short", reg_ls)]:
            rows.append((col, name, r.loc["alpha", "coef"] * 4, r.loc["alpha", "t"], r.attrs["n"] - len(r)))
    df_res = rows[0][4]
    z_bonf = B.bonferroni_threshold(N_TESTS)
    t_bonf = B.bonferroni_threshold(N_TESTS, df=df_res)
    t_one = B.t_critical(0.05, df=df_res)
    lines += ["### Alpha t-stat against significance hurdles", "",
              f"Hurdles (two-sided 5%): single test 1.96 (normal) / {t_one:.2f} (t, df={df_res}); "
              f"Harvey-Liu-Zhu 3.0; Bonferroni for {N_TESTS} signals {z_bonf:.2f} (normal) / {t_bonf:.2f} (t, df={df_res}).", "",
              "| signal | portfolio | alpha (ann.) | t | > 1.96 | > 3.0 | > Bonferroni (t) |", "|---|---|---|---|---|---|---|"]
    for col, name, a, t, _ in rows:
        yn = lambda x: "yes" if abs(t) > x else "no"  # noqa: E731
        lines.append(f"| {col} | {name} | {a:.2%} | {t:.2f} | {yn(1.96)} | {yn(3.0)} | {yn(t_bonf)} |")
    lines.append("")

    # 4. monotonicity
    lines += ["### Are quintile returns ordered by signal rank? (annualised, Q1 = lowest signal)", "",
              "| signal | Q1 | Q2 | Q3 | Q4 | Q5 | rank corr (quintile, return) | falls between neighbours | quarters Q5 > Q1 |",
              "|---|---|---|---|---|---|---|---|---|"]
    for col in SIGNALS:
        qr = B.quantile_returns(sig, col)
        means = qr[[f"Q{i}" for i in range(1, 6)]].mean() * 4
        m = B.monotonicity(means)
        wins = int((qr["Q5-Q1"] > 0).sum())
        lines.append(f"| {col} | " + " | ".join(f"{v:.2%}" for v in means) +
                     f" | {m['rank_corr']:.2f} | {m['breaks']} of 4 | {wins} of {len(qr)} |")
    lines.append("")

(PROCESSED / "theme_c_extras.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
