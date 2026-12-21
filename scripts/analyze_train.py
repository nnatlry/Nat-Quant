"""Train-period (2016-2022) evaluation of the quality and reversal signals.

Usage: python scripts/build_quarterly.py [train|test] && python scripts/analyze_train.py [train|test]
Reads data/processed/{signals_q,returns_q}{suffix}.csv and set100_tri_approx.csv.
Writes data/processed/{period}_report.md plus a CSV of the series behind it.
The test period uses exactly the same metrics and parameters (docs/FROZEN_CONFIG.md);
only the input/output file names and the date check differ.
Formation dates stop at 2022-09-30 (held to 2022-12-31): no test data.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from natquant import backtest as B  # noqa: E402
from natquant import quarterly as Q  # noqa: E402
from natquant.config import PROCESSED, TEST_LAST_FORMATION, TRAIN_END  # noqa: E402

TOP_N = 20
SIGNALS = ["quality", "quality_roe8med", "reversal"]

PERIOD = sys.argv[1] if len(sys.argv) > 1 else "train"
assert PERIOD in ("train", "test")
SUFFIX = "" if PERIOD == "train" else "_test"

sig = pd.read_csv(PROCESSED / f"signals_q{SUFFIX}.csv", parse_dates=["qend"])
rets = pd.read_csv(PROCESSED / f"returns_q{SUFFIX}.csv", parse_dates=["qend"])
tri = pd.read_csv(PROCESSED / "set100_tri_approx.csv")
panel = Q.load_panel()

qends = sorted(sig["qend"].unique())
if PERIOD == "train":
    assert (pd.Period(max(qends), "Q") + 1).end_time.normalize() <= pd.Timestamp(TRAIN_END) + pd.offsets.QuarterEnd(0)
else:
    assert min(qends) >= pd.Timestamp(TRAIN_END) and max(qends) <= TEST_LAST_FORMATION
bench = B.quarterly_benchmark(tri, qends)
universe_ew = sig.groupby("qend")["fwd_return"].mean().rename("universe_ew")
factors = B.build_factors(sig, rets, panel, bench)

lines = [f"# {PERIOD.capitalize()}-period results (formation {pd.Timestamp(min(qends)).date()} to "
         f"{pd.Timestamp(max(qends)).date()}, {len(qends)} quarters)", "",
         "Returns are quarterly total-return proxies (see WORKLOG). Risk-free rate taken as 0.",
         f"Long-only portfolio: equal-weight top {TOP_N} of the top-100 universe, rebalanced quarterly, no costs.", ""]


def fmt(x, pct=True):
    return f"{x:.2%}" if pct else f"{x:.2f}"


perf_rows, port_series, ic_series, reg_tables = {}, {}, {}, {}
for col in SIGNALS:
    port = B.top_n_portfolio(sig, col, TOP_N)
    port_series[col] = port["return"]
    p = B.performance(port["return"], bench)
    p["avg_turnover"] = port["turnover"].mean()
    ic = B.information_coefficient(sig, col)
    ic_series[col] = ic
    p["ic_mean"] = ic.mean()
    p["ic_t"] = ic.mean() / ic.std() * len(ic) ** 0.5
    qr = B.quantile_returns(sig, col)
    p["q5_q1_ann"] = qr["Q5-Q1"].mean() * 4
    p["q5_q1_t"] = qr["Q5-Q1"].mean() / qr["Q5-Q1"].std() * len(qr) ** 0.5
    p["quintile_means"] = (qr[[f"Q{i}" for i in range(1, 6)]].mean() * 4).round(4).to_dict()
    perf_rows[col] = p
    reg_tables[col] = B.ols_newey_west(port["return"] - bench, factors.drop(columns="MKT").assign(MKT=factors["MKT"]), lags=1)

ew = B.performance(universe_ew, bench)
lines += ["## Summary", "",
          "| | " + " | ".join(SIGNALS) + " | universe EW | SET100 TRI (approx) |",
          "|---|" + "---|" * (len(SIGNALS) + 2)]
rows = [("Ann. return", "ann_return", True), ("Ann. excess vs benchmark", "ann_excess", True),
        ("Ann. volatility", "ann_vol", True), ("Sharpe (rf=0)", "sharpe", False),
        ("Tracking error", "tracking_error", True), ("Information ratio", "info_ratio", False),
        ("Hit rate vs benchmark", "hit_rate", True), ("Max drawdown", "max_drawdown", True),
        ("Avg one-way turnover / quarter", "avg_turnover", True),
        ("Mean rank IC", "ic_mean", False), ("IC t-stat", "ic_t", False),
        ("Q5-Q1 spread, annualised", "q5_q1_ann", True), ("Q5-Q1 t-stat", "q5_q1_t", False)]
bperf = B.performance(bench)
for label, key, pct in rows:
    vals = [fmt(perf_rows[c][key], pct) if key in perf_rows[c] else "" for c in SIGNALS]
    e = fmt(ew[key], pct) if key in ew else ""
    b = fmt(bperf[key], pct) if key in bperf else ""
    lines.append(f"| {label} | " + " | ".join(vals) + f" | {e} | {b} |")

lines += ["", "## Quintile mean returns (annualised, Q1 = lowest signal)", "",
          "| signal | Q1 | Q2 | Q3 | Q4 | Q5 |", "|---|---|---|---|---|---|"]
for c in SIGNALS:
    qm = perf_rows[c]["quintile_means"]
    lines.append(f"| {c} | " + " | ".join(f"{qm[f'Q{i}']:.2%}" for i in range(1, 6)) + " |")

lines += ["", "## Factor regression of active return (portfolio minus benchmark)", "",
          "Active_t = alpha + b1 SMB + b2 HML + b3 MOM + b4 MKT + e. Newey-West SE, 1 lag.",
          "HML uses dividend yield as the value measure (book value not pulled). Alpha is per quarter.", ""]
for c in SIGNALS:
    t = reg_tables[c]
    lines += [f"**{c}** (n={t.attrs['n']}, R²={t.attrs['r2']:.2f})", "", "| | coef | t |", "|---|---|---|"]
    for name, r in t.iterrows():
        lines.append(f"| {name} | {r['coef']:.4f} | {r['t']:.2f} |")
    lines.append(f"| alpha, annualised | {t.loc['alpha', 'coef'] * 4:.2%} | |")
    lines.append("")

lines += ["## Diagnostic: the two halves of quality", "",
          "Not used to choose the signal (that would be fitting); reported to explain the result.", "",
          "| component | mean IC | IC t | Q1 | Q5 | Q5-Q1 (ann.) |", "|---|---|---|---|---|---|"]
for c, label in [("z_roe", "ROE (high = high score)"), ("z_de", "D/E (low = high score)")]:
    ic = B.information_coefficient(sig, c)
    qm = B.quantile_returns(sig, c).mean() * 4
    lines.append(f"| {label} | {ic.mean():.3f} | {ic.mean() / ic.std() * len(ic) ** 0.5:.2f} | "
                 f"{qm['Q1']:.2%} | {qm['Q5']:.2%} | {qm['Q5-Q1']:.2%} |")
lines.append("")

fstats = factors.agg(["mean", "std"]).T
lines += ["## Factor returns (quarterly)", "", "| factor | mean | std |", "|---|---|---|"]
lines += [f"| {k} | {v['mean']:.2%} | {v['std']:.2%} |" for k, v in fstats.iterrows()]
lines += ["", "Correlation of top-20 returns: quality vs reversal "
          f"{port_series['quality'].corr(port_series['reversal']):.2f}", ""]

(PROCESSED / f"{PERIOD}_report.md").write_text("\n".join(lines) + "\n")
out = pd.DataFrame({**{f"top{TOP_N}_{c}": s for c, s in port_series.items()},
                    **{f"ic_{c}": s for c, s in ic_series.items()},
                    "universe_ew": universe_ew, "benchmark": bench}).join(factors)
out.index.name = "qend"
out.to_csv(PROCESSED / f"{PERIOD}_series_q.csv")
print("\n".join(lines))
