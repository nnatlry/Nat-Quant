"""Build the quarterly research tables (train period only).

Usage: python scripts/build_quarterly.py
Writes to data/processed/:
    universe_q.csv     top-100 lists at each June / December review
    returns_q.csv      next-quarter total-return proxy per stock
    signals_q.csv      quality and 3M reversal at each formation date
    checks_q.txt       data-quality summary

Only formation dates whose next quarter ends on or before TRAIN_END are
written, so nothing here looks at the 2023+ test period.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd  # noqa: E402

from natquant import quarterly as Q  # noqa: E402
from natquant.config import PROCESSED, RAW_EFIN, TRAIN_END  # noqa: E402

FIRST_FORMATION = pd.Timestamp("2016-06-30")

panel = Q.load_panel()
ovr_path = RAW_EFIN / "return_overrides.csv"
overrides = pd.read_csv(ovr_path) if ovr_path.exists() else None

univ = Q.universe(panel)
members = Q.drop_untradable(Q.membership(univ), panel)
last_formation = (pd.Period(TRAIN_END, "Q") - 1).end_time.normalize()
members = members[(members["qend"] >= FIRST_FORMATION) & (members["qend"] <= last_formation)]
univ = univ[univ["review_qend"] <= last_formation]

rets = Q.quarter_returns(panel, overrides)
rets = rets[rets["qend"] <= last_formation]
qual = Q.quality_signal(panel, members)
qual8 = Q.quality_signal(panel, members, roe_median_quarters=8)[["qend", "symbol", "quality"]].rename(
    columns={"quality": "quality_roe8med"})
rev = Q.reversal_signal(rets, members)

sig = members.merge(qual, on=["qend", "symbol"], how="left").merge(qual8, on=["qend", "symbol"], how="left")
sig = sig.merge(rev, on=["qend", "symbol"], how="left")
sig = sig.merge(rets[["symbol", "qend", "total_return", "jump", "exit"]].rename(
    columns={"total_return": "fwd_return"}), on=["qend", "symbol"], how="left")

PROCESSED.mkdir(parents=True, exist_ok=True)
univ.to_csv(PROCESSED / "universe_q.csv", index=False)
rets.to_csv(PROCESSED / "returns_q.csv", index=False)
sig.sort_values(["qend", "symbol"]).to_csv(PROCESSED / "signals_q.csv", index=False)

by_q = sig.groupby("qend").agg(
    members=("symbol", "size"),
    quality=("quality", "count"),
    reversal=("reversal", "count"),
    fwd_return=("fwd_return", "count"),
    jumps=("jump", "sum"),
    exits=("exit", "sum"),
)
lines = [
    f"panel rows {len(panel)}, symbols {panel['symbol'].nunique()}",
    f"formation dates {by_q.index.min().date()} .. {by_q.index.max().date()} ({len(by_q)})",
    "",
    by_q.to_string(),
    "",
    "flagged market-cap jumps among members (need a price override):",
    sig.loc[sig["jump"].fillna(False).astype(bool), ["qend", "symbol"]].to_string(index=False),
]
(PROCESSED / "checks_q.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:4]))
print(by_q.describe().loc[["min", "mean", "max"]].to_string())
