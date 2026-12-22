"""Configurations net of costs, overfitting checks, risk limits and kill rule.

Usage: python scripts/robustness.py   (after build_quarterly.py train and test)
Writes data/processed/robustness_report.md and robustness_series_q.csv.

Everything that is chosen (the configuration, the limits, the kill rule) is computed
from train data only and then applied unchanged to the test period.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from natquant import backtest as B  # noqa: E402
from natquant import quarterly as Q  # noqa: E402
from natquant import robustness as R  # noqa: E402
from natquant.config import PROCESSED  # noqa: E402

# ---- assumptions (fixed before looking at any number below) ----
TOP_N = 20
COST = 0.0020          # per side, share of traded value: commission and fees ~0.10%, half-spread and impact ~0.10%
SIGNALS = ["quality", "quality_roe8med"]          # dimension 1: ROE measure (latest TTM vs 8-quarter median)
WEIGHTINGS = ["equal", "cap"]                     # dimension 2: weighting inside the top 20
COMPARISON = "reversal"                           # comparison signal, run with the same two weightings
KILL_MULTIPLE = 1.5    # kill when relative drawdown is 1.5x the worst seen in train
CRISES = {"COVID-19 crash, Jan-Mar 2020 (train)": pd.Timestamp("2019-12-31"),
          "US tariff shock, Apr-Jun 2025 (test)": pd.Timestamp("2025-03-31")}

tri = pd.read_csv(PROCESSED / "set100_tri_approx.csv")
panel = Q.load_panel()


def load(period: str):
    suffix = "" if period == "train" else "_test"
    sig = pd.read_csv(PROCESSED / f"signals_q{suffix}.csv", parse_dates=["qend"])
    rets = pd.read_csv(PROCESSED / f"returns_q{suffix}.csv", parse_dates=["qend"])
    qends = sorted(sig["qend"].unique())
    bench = B.quarterly_benchmark(tri, qends)
    factors = B.build_factors(sig, rets, panel, bench)
    sig = sig.assign(all_members=1.0)
    return sig, rets, bench, factors


def run_configs(sig, rets, cost):
    out = {}
    for s in SIGNALS + [COMPARISON]:
        for w in WEIGHTINGS:
            out[f"{s} / {w}"] = R.portfolio(sig, s, TOP_N, w, cost, rets)
    return out


def baselines(sig, rets, bench, cost):
    return {"SET100 TRI": bench,
            "universe equal-weight (net)": R.portfolio(sig, "all_members", 1000, "equal", cost, rets)["net"],
            "universe cap-weight (net)": R.portfolio(sig, "all_members", 1000, "cap", cost, rets)["net"]}


def summary_row(name, net, bench, turnover=None, gross=None):
    p = B.performance(net, bench)
    return {"configuration": name,
            "ann. return net": p["ann_return"], "ann. excess vs TRI": p.get("ann_excess", np.nan),
            "Sharpe net": p["sharpe"], "Sharpe gross": (R.sharpe(gross) if gross is not None else np.nan),
            "IR": p.get("info_ratio", np.nan), "max DD": p["max_drawdown"],
            "turnover / qtr": (turnover.mean() if turnover is not None else np.nan)}


def md_table(rows, pct_cols):
    df = pd.DataFrame(rows)
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, str):
                cells.append(v)
            elif pd.isna(v):
                cells.append("")
            else:
                cells.append(f"{v:.2%}" if c in pct_cols else f"{v:.2f}")
        lines.append("| " + " | ".join(cells) + " |")
    return lines


PCT = {"ann. return net", "ann. excess vs TRI", "max DD", "turnover / qtr"}
L = ["# Costs, configurations, overfitting checks and risk rules", "",
     f"Cost assumption: {COST:.2%} per side of traded value (commission and fees about 0.10%, "
     "half-spread and market impact about 0.10%). Turnover = sum of |new weight - drifted old weight|, "
     "including the first purchase. Benchmark (SET100 TRI) carries no cost.", "",
     "Configurations: 2 dimensions x 2 values = 4 quality configurations "
     f"({', '.join(SIGNALS)}) x ({', '.join(WEIGHTINGS)}-weighted top {TOP_N}). "
     f"The comparison signal ({COMPARISON}) is run with the same two weightings.", ""]

# ================= TRAIN =================
sig, rets, bench, factors = load("train")
cfg = run_configs(sig, rets, COST)
base = baselines(sig, rets, bench, COST)

rows = [summary_row(k, v["net"], bench, v["turnover"], v["gross"]) for k, v in cfg.items()]
rows += [summary_row(k, v, bench if k != "SET100 TRI" else None) for k, v in base.items()]
L += ["## 1. Train: every configuration net of costs (selection data)", ""] + md_table(rows, PCT) + [""]

quality_cfgs = [k for k in cfg if not k.startswith(COMPARISON)]
selected = max(quality_cfgs, key=lambda k: R.sharpe(cfg[k]["net"]))
best_base_name = max(base, key=lambda k: R.sharpe(base[k]))
best_base_sr = R.sharpe(base[best_base_name])
L += [f"**Selection rule:** highest train Sharpe net of costs among the 4 quality configurations. "
      f"**Selected: {selected}** (Sharpe {R.sharpe(cfg[selected]['net']):.2f}). "
      f"Best baseline by train Sharpe: {best_base_name} ({best_base_sr:.2f}).", ""]

# ---- checks on the selected configuration (train) ----
sel_sig, sel_w = [s.strip() for s in selected.split("/")]
sel = cfg[selected]

# look-ahead: use the signal value of the next formation date (the code sees one quarter ahead)
peek = sig.sort_values(["symbol", "qend"]).copy()
for c in [sel_sig, COMPARISON]:
    peek[c] = peek.groupby("symbol")[c].shift(-1)
la_rows = []
for c in [sel_sig, COMPARISON]:
    honest = R.portfolio(sig, c, TOP_N, sel_w, COST, rets)
    cheat = R.portfolio(peek, c, TOP_N, sel_w, COST, rets)
    la_rows.append({"signal": f"{c} / {sel_w}", "Sharpe net, honest": R.sharpe(honest["net"]),
                    "Sharpe net, shifted 1 quarter ahead": R.sharpe(cheat["net"]),
                    "change": R.sharpe(cheat["net"]) - R.sharpe(honest["net"])})

# costs: 2x and break-even
sel2x = R.portfolio(sig, sel_sig, TOP_N, sel_w, 2 * COST, rets)
be = R.breakeven_cost(sel, COST, best_base_sr)

# Deflated Sharpe: every configuration tried (4 quality + 2 reversal here, plus the
# equal-weight gross versions reported earlier, which are the same portfolios at zero cost)
trial_sr = [v["net"].mean() / v["net"].std() for v in cfg.values()]
dsr = R.deflated_sharpe(sel["net"], trial_sr)

L += ["## 2. Checks on the selected configuration (train)", "",
      "### Look-ahead test", "",
      "Signal values are shifted one quarter earlier, so each portfolio is formed with the signal "
      "that would only be known at the next formation date.", ""]
L += md_table(la_rows, set()) + [""]
L += ["### Costs", "",
      f"| | Sharpe | ann. return |", "|---|---|---|",
      f"| zero cost | {R.sharpe(sel['gross']):.2f} | {B.performance(sel['gross'])['ann_return']:.2%} |",
      f"| {COST:.2%} per side (base) | {R.sharpe(sel['net']):.2f} | {B.performance(sel['net'])['ann_return']:.2%} |",
      f"| {2 * COST:.2%} per side (2x) | {R.sharpe(sel2x['net']):.2f} | {B.performance(sel2x['net'])['ann_return']:.2%} |",
      ""]
if np.isnan(be):
    L += [f"Break-even cost vs {best_base_name} (Sharpe {best_base_sr:.2f}): **none**. "
          "The selected configuration has a lower Sharpe than this baseline even at zero cost.", ""]
else:
    L += [f"Break-even cost vs {best_base_name} (Sharpe {best_base_sr:.2f}): {be:.2%} per side.", ""]
L += ["### Deflated Sharpe Ratio", "",
      f"Trials counted: {dsr['n_trials']} configurations ({', '.join(cfg)}).", "",
      "| item | value |", "|---|---|",
      f"| Sharpe per quarter (selected, net) | {dsr['sr']:.3f} |",
      f"| variance of trial Sharpes | {dsr['var_sr']:.5f} |",
      f"| expected max Sharpe under no skill, SR0 | {dsr['sr0']:.3f} |",
      f"| quarters T, skewness, kurtosis | {dsr['T']}, {dsr['skew']:.2f}, {dsr['kurt']:.2f} |",
      f"| Probabilistic Sharpe vs 0 | {dsr['psr_vs_zero']:.3f} |",
      f"| **Deflated Sharpe Ratio** (probability true SR > SR0) | **{dsr['dsr']:.3f}** |", ""]

# ---- risk measures and rules from train ----
active_tr = sel["net"] - bench
var_abs, es_abs = R.var_es(sel["net"])
var_act, es_act = R.var_es(active_tr)
mdd_tr = R.max_drawdown(sel["net"])
rdd_tr = float(R.relative_drawdown(sel["net"], bench).min())
kill_level = KILL_MULTIPLE * rdd_tr
L += ["## 3. Risk measures, limits and kill rule (set from train)", "",
      "Quarterly data, historical method, 95% level. With 26 quarters the 5% tail holds one or two observations, "
      "so these numbers are rough.", "",
      "| measure (selected, net) | train value | limit for test |", "|---|---|---|",
      f"| quarterly VaR 95% | {var_abs:.2%} | a quarter losing more than {var_abs:.2%} counts as a breach |",
      f"| quarterly ES 95% | {es_abs:.2%} | reported |",
      f"| active (vs TRI) quarterly VaR 95% | {var_act:.2%} | a quarter trailing the TRI by more than {var_act:.2%} counts as a breach |",
      f"| active quarterly ES 95% | {es_act:.2%} | reported |",
      f"| max drawdown | {mdd_tr:.2%} | drawdown deeper than {mdd_tr:.2%} counts as a breach |",
      f"| max relative drawdown vs TRI | {rdd_tr:.2%} | **kill rule:** stop when relative drawdown reaches {kill_level:.2%} "
      f"({KILL_MULTIPLE}x train), then hold the benchmark |", ""]

# ================= TEST =================
sig_t, rets_t, bench_t, factors_t = load("test")
cfg_t = run_configs(sig_t, rets_t, COST)
base_t = baselines(sig_t, rets_t, bench_t, COST)
sel_t = cfg_t[selected]

net_t = sel_t["net"]
active_t = net_t - bench_t
wealth = (1 + net_t).cumprod()
dd_t = wealth / np.maximum(wealth.cummax(), 1.0) - 1
breach_var = int((net_t < -var_abs).sum())
breach_act = int((active_t < -var_act).sum())
breach_dd = int((dd_t < mdd_tr).sum())
killed, when = R.apply_kill_rule(net_t, bench_t, kill_level)
when_end = (pd.Period(when, "Q") + 1).end_time.date() if when is not None else None

L += ["## 4. Test: selected configuration, run once with everything above fixed", "",
      "Note on order: the test period of the equal-weight portfolios had already been run (see WORKLOG) before "
      "costs, the cap-weighted configurations, the selection rule, the limits and the kill rule were added. "
      "None of the choices above uses test data, but they were made after the earlier test results were seen.", ""]
rows_t = [summary_row(f"{selected} (selected)", net_t, bench_t, sel_t["turnover"], sel_t["gross"])]
rows_t.append(summary_row(f"{selected}, killed per rule", killed, bench_t))
rows_t += [summary_row(k, v, bench_t if k != "SET100 TRI" else None) for k, v in base_t.items()]
L += md_table(rows_t, PCT) + [""]
sel2x_t = R.portfolio(sig_t, sel_sig, TOP_N, sel_w, 2 * COST, rets_t)
L += [f"At 2x cost the test Sharpe is {R.sharpe(sel2x_t['net']):.2f} (base {R.sharpe(net_t):.2f}, zero cost {R.sharpe(sel_t['gross']):.2f}).", "",
      "| rule | breaches in test (of %d quarters) |" % len(net_t), "|---|---|",
      f"| quarterly loss beyond train VaR ({var_abs:.2%}) | {breach_var} |",
      f"| quarter trailing TRI beyond train active VaR ({var_act:.2%}) | {breach_act} |",
      f"| drawdown deeper than train max drawdown ({mdd_tr:.2%}) | {breach_dd} quarter-ends |",
      f"| kill rule (relative drawdown {kill_level:.2%}) | "
      + (f"fired at quarter end {when_end}; benchmark held afterwards |" if when is not None else "did not fire |"), ""]

reg_net = {}
for period, (port, b, f) in {"train": (sel["net"], bench, factors), "test": (net_t, bench_t, factors_t)}.items():
    reg_net[period] = B.ols_newey_west(port - b, f, lags=1)
L += ["Factor regression of the selected configuration's active return, net of costs (Newey-West, 1 lag):", "",
      "| period | alpha (ann.) | t | SMB | HML | MOM | MKT | R² |", "|---|---|---|---|---|---|---|---|"]
for period, t in reg_net.items():
    L.append(f"| {period} | {t.loc['alpha', 'coef'] * 4:.2%} | {t.loc['alpha', 't']:.2f} | "
             + " | ".join(f"{t.loc[c, 'coef']:.2f}" for c in ["SMB", "HML", "MOM", "MKT"])
             + f" | {t.attrs['r2']:.2f} |")
L.append("")

# ---- concentration diagnostic (information only; nothing is changed) ----
def holdings(sg, rt):
    d = sg.dropna(subset=[sel_sig, "fwd_return"]).sort_values(sel_sig, ascending=False).groupby("qend").head(TOP_N)
    d = d.merge(rt[["symbol", "qend", "mcap_m"]], on=["symbol", "qend"], how="left")
    if sel_w == "cap":
        d["w"] = d["mcap_m"] / d.groupby("qend")["mcap_m"].transform("sum")
    else:
        d["w"] = 1.0 / d.groupby("qend")["symbol"].transform("count")
    return d


L += ["Concentration of the selected configuration (diagnostic only):", "",
      "| period | largest single weight (max over quarters) | biggest contributor | its summed contribution | ann. return net, that stock removed |",
      "|---|---|---|---|---|"]
for period, (sg, rt, port) in {"train": (sig, rets, sel), "test": (sig_t, rets_t, sel_t)}.items():
    h = holdings(sg, rt)
    contrib = (h["w"] * h["fwd_return"]).groupby(h["symbol"]).sum().sort_values()
    top = contrib.index[-1]
    rest = h[h["symbol"] != top].copy()
    rest["w"] = rest["w"] / rest.groupby("qend")["w"].transform("sum")
    ex = (rest["w"] * rest["fwd_return"]).groupby(rest["qend"]).sum() - port["cost"]
    L.append(f"| {period} | {h['w'].max():.0%} ({h.loc[h['w'].idxmax(), 'symbol']}) | {top} | {contrib.iloc[-1]:.1%} | "
             f"{B.performance(ex)['ann_return']:.2%} |")
L.append("")

# ---- crisis periods ----
L += ["## 5. Crisis periods (one quarter each; data are quarterly)", "",
      "| crisis | holding quarter | selected (net) | SET100 TRI | universe equal-weight | difference vs TRI |",
      "|---|---|---|---|---|---|"]
for name, q in CRISES.items():
    s_ret = cfg[selected]["net"] if q in cfg[selected].index else sel_t["net"]
    b_ret = bench if q in bench.index else bench_t
    u_ret = base["universe equal-weight (net)"] if q in bench.index else base_t["universe equal-weight (net)"]
    hold = f"{(q + pd.Timedelta(days=1)).date()} to {(pd.Period(q, 'Q') + 1).end_time.date()}"
    L.append(f"| {name} | {hold} | {s_ret[q]:.2%} | {b_ret[q]:.2%} | {u_ret[q]:.2%} | {s_ret[q] - b_ret[q]:+.2%} |")
L.append("")

# ---- appendix: every configuration in test ----
rows_all = [summary_row(k, v["net"], bench_t, v["turnover"], v["gross"]) for k, v in cfg_t.items()]
L += ["## Appendix: every configuration in the test period (not used for selection)", ""] + md_table(rows_all, PCT) + [""]

(PROCESSED / "robustness_report.md").write_text("\n".join(L) + "\n")
series = pd.concat({**{f"train {k}": v["net"] for k, v in cfg.items()},
                    **{f"test {k}": v["net"] for k, v in cfg_t.items()}}, axis=1)
series.index.name = "qend"
series.to_csv(PROCESSED / "robustness_series_q.csv")
print("\n".join(L))
