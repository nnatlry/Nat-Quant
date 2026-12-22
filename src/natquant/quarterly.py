"""Quarterly panel built from Efin ``efin_valuation_quarter_get`` pulls.

Raw input: ``data/raw/efin/valuation_quarter/<SYMBOL>.csv`` with columns
``fin_state,q,mcap_m,roe,de,dy`` (one row per financial-statement date,
transcribed from the Efin connector; see ``scripts/save_valuation_quarter.py``).

What this module produces, all keyed by calendar quarter end (``qend``):

* ``load_panel``      tidy table of every stock-quarter
* ``universe``        top-N by market cap at end-June / end-December,
                      held for the next two quarters
* ``quarter_returns`` next-quarter total-return proxy
* ``quality_signal``  ROE (TTM) and D/E, available only after the
                      financial statements would have been published
* ``reversal_signal`` minus the latest quarter's return

Conventions (see docs/WORKLOG.md for why):

* ``mcap_m`` is Efin's market cap at the statement date, in million THB.
  For the few companies whose quarters do not end on a calendar quarter
  end (AEONTS: Feb/May/Aug/Nov, KSL: Jan/Apr/Jul/Oct) the row is mapped to
  the calendar quarter end on or before the statement date, so their
  market cap is 1-2 months later than everyone else's (caveat).
* ``roe`` is Efin's trailing-four-quarter ROE in percent, ``de`` is total
  liabilities / equity, ``dy`` is the trailing dividend yield in percent.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import RAW_EFIN

VQ_DIR = RAW_EFIN / "valuation_quarter"

# Statements for interim quarters must be filed within 45 days; annual
# (audited) statements within 3 months of the fiscal year end.
INTERIM_LAG_DAYS = 45
ANNUAL_LAG_DAYS = 90

# Fiscal-year-end month by company, when it is not December.  A list of
# (first_fiscal_year_end_date, month) handles companies that changed.
FISCAL_YEAR_END: dict[str, list[tuple[str, int]]] = {
    "BTS": [("1900-01-01", 3)],
    "VGI": [("1900-01-01", 3)],
    "STANLY": [("1900-01-01", 3)],
    "BCT": [("1900-01-01", 3)],
    "EPG": [("1900-01-01", 3)],
    "PTL": [("1900-01-01", 3)],
    "BLAND": [("1900-01-01", 3)],
    "AEONTS": [("1900-01-01", 2)],
    "FPT": [("1900-01-01", 9)],
    "KSL": [("1900-01-01", 10)],
    "KTIS": [("1900-01-01", 12), ("2018-09-30", 9)],
    "OISHI": [("1900-01-01", 12), ("2016-09-30", 9)],
    "GOLD": [("1900-01-01", 12), ("2017-09-30", 9)],
    "SSC": [("1900-01-01", 12), ("2016-09-30", 9)],
}

# Companies whose last trading price before delisting was effectively
# worthless (fraud / default).  Their final holding period is booked at
# -100%; every other delisting (tender offer, merger, share swap) is
# booked at 0% for the quarter it leaves, unless return_overrides.csv gives
# the real move from the last quarter end to the last traded price.
WIPED_OUT = {"STARK", "GL", "EARTH", "IFEC"}

# A quarter-on-quarter market-cap change that differs from that quarter's
# median change by more than this (in log terms) is treated as possibly caused by new shares rather than price.
MCAP_JUMP_LOG = np.log(1.6)
MAX_DY = 15.0  # trailing DY above this is treated as a one-off special dividend


def _fy_end_month(symbol: str, fin_state: pd.Timestamp) -> int:
    month = 12
    for start, m in FISCAL_YEAR_END.get(symbol, []):
        if fin_state >= pd.Timestamp(start):
            month = m
    return month


def available_date(symbol: str, fin_state: pd.Timestamp) -> pd.Timestamp:
    """First date a statement for ``fin_state`` can be used in a signal."""
    annual = fin_state.month == _fy_end_month(symbol, fin_state)
    return fin_state + pd.Timedelta(days=ANNUAL_LAG_DAYS if annual else INTERIM_LAG_DAYS)


def to_qend(d: pd.Timestamp) -> pd.Timestamp:
    """Calendar quarter end on or before ``d`` (``d`` itself if it is one)."""
    q = pd.Timestamp(d).to_period("Q")
    end = q.end_time.normalize()
    return end if end <= d else (q - 1).end_time.normalize()


def load_panel(vq_dir: Path = VQ_DIR, candidates: Path | None = RAW_EFIN / "candidates.csv") -> pd.DataFrame:
    frames = []
    for path in sorted(vq_dir.glob("*.csv")):
        df = pd.read_csv(path, dtype={"q": str})
        df["symbol"] = path.stem
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["fin_state"] = pd.to_datetime(df["fin_state"])
    df["qend"] = df["fin_state"].map(to_qend)
    df["available"] = [available_date(s, f) for s, f in zip(df["symbol"], df["fin_state"])]
    # Efin reports mcap 0 while a stock is suspended; treat it as missing.
    df.loc[df["mcap_m"] <= 0, "mcap_m"] = np.nan
    df = df.drop(columns=["q"]).sort_values(["symbol", "qend", "fin_state"])
    # If two statements map to one calendar quarter, keep the later one.
    df = df.drop_duplicates(["symbol", "qend"], keep="last").reset_index(drop=True)
    if candidates is not None and Path(candidates).exists():
        meta = pd.read_csv(candidates)[["symbol", "sector_code", "listing_status", "delist_date"]]
        df = df.merge(meta, on="symbol", how="left")
    return df


def universe(panel: pd.DataFrame, size: int = 100, review_months=(6, 12)) -> pd.DataFrame:
    """Top ``size`` by market cap on each review quarter end.

    Returns columns review_qend, symbol, rank, mcap_m, and hold_qends: the
    two quarter ends whose *following* quarter the list is used for
    (review at June -> held over Q3 and Q4).
    """
    snap = panel[panel["qend"].dt.month.isin(review_months)].dropna(subset=["mcap_m"])
    snap = snap.assign(rank=snap.groupby("qend")["mcap_m"].rank(ascending=False, method="first"))
    pick = snap[snap["rank"] <= size].rename(columns={"qend": "review_qend"})
    return pick[["review_qend", "symbol", "rank", "mcap_m"]].sort_values(["review_qend", "rank"]).reset_index(drop=True)


def membership(univ: pd.DataFrame) -> pd.DataFrame:
    """(formation qend, symbol) pairs: a stock picked at review R is
    eligible to be bought at R and at the next quarter end."""
    rows = []
    for r, g in univ.groupby("review_qend"):
        for k in (0, 1):
            f = (pd.Period(r, "Q") + k).end_time.normalize()
            rows.append(pd.DataFrame({"qend": f, "symbol": g["symbol"].values}))
    return pd.concat(rows, ignore_index=True).drop_duplicates()


def drop_untradable(members: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Keep only members with an observed market cap at the formation date.

    A stock picked at review R stays eligible for two quarters, but if it
    was delisted (tender, merger, swap) or suspended before the second
    formation date, it cannot be bought then, so it is dropped.
    """
    live = panel.loc[panel["mcap_m"].notna(), ["symbol", "qend"]]
    return members.merge(live, on=["symbol", "qend"], how="inner")


def quarter_returns(panel: pd.DataFrame, overrides: pd.DataFrame | None = None) -> pd.DataFrame:
    """Return earned over the quarter *after* ``qend``.

    total = mcap(q+1) / mcap(q) - 1 + min(dy(q), MAX_DY) / 4 / 100

    Market cap change equals price change only if the share count did not
    move, so a change beyond ``MCAP_JUMP_LOG`` is flagged ``jump`` and
    left out (NaN) unless a price-based override is supplied in
    ``overrides`` (columns symbol, qend and either price_return or
    close_start/close_end, the split-adjusted closes at qend and the next qend).
    Delisting: last quarter is -100% for WIPED_OUT names, else 0%, unless an
    override (last traded price) is supplied for that row.
    """
    p = panel.sort_values(["symbol", "qend"]).copy()
    g = p.groupby("symbol")
    p["next_qend"] = g["qend"].shift(-1)
    p["next_mcap"] = g["mcap_m"].shift(-1)
    consecutive = (p["next_qend"].dt.to_period("Q") - p["qend"].dt.to_period("Q")).map(
        lambda x: getattr(x, "n", np.nan)) == 1
    pr = p["next_mcap"] / p["mcap_m"] - 1
    pr = pr.where(consecutive & p["mcap_m"].notna())
    logchg = np.log1p(pr)
    # Compare with the median move of all stocks that quarter, so a market
    # crash (2020Q1) is not mistaken for share issuance.
    rel = logchg - logchg.groupby(p["qend"]).transform("median")
    p["jump"] = rel.abs() > MCAP_JUMP_LOG
    p["price_return"] = pr.where(~p["jump"])
    p["div_return"] = p["dy"].clip(upper=MAX_DY).fillna(0) / 4 / 100
    p["dy_capped"] = p["dy"] > MAX_DY

    # Delisted: the last row with a market cap gets an exit return.
    delisted = p["listing_status"].eq("Delisted") if "listing_status" in p else False
    last_valid = p["mcap_m"].notna() & p.groupby("symbol")["mcap_m"].transform(
        lambda s: s.notna()[::-1].cumsum()[::-1]).eq(1)
    exit_row = delisted & last_valid
    p["exit"] = exit_row
    p.loc[exit_row, "price_return"] = np.where(p.loc[exit_row, "symbol"].isin(WIPED_OUT), -1.0, 0.0)
    p.loc[exit_row & p["symbol"].isin(WIPED_OUT), "div_return"] = 0.0

    if overrides is not None and len(overrides):
        o = overrides.assign(qend=pd.to_datetime(overrides["qend"]))
        if "close_start" in o.columns:
            # price_return may be left blank in the CSV: derive it from the two closes
            derived = o["close_end"] / o["close_start"] - 1
            o["price_return"] = o.get("price_return", pd.Series(np.nan, index=o.index)).fillna(derived)
        p = p.merge(o[["symbol", "qend", "price_return"]].rename(columns={"price_return": "ovr"}),
                    on=["symbol", "qend"], how="left")
        has = p["ovr"].notna()
        p.loc[has, "price_return"] = p.loc[has, "ovr"]
        p.loc[has, "jump"] = False
        p = p.drop(columns="ovr")

    p["total_return"] = p["price_return"] + p["div_return"]
    cols = ["symbol", "qend", "mcap_m", "price_return", "div_return", "total_return", "jump", "dy_capped", "exit"]
    return p[cols].reset_index(drop=True)


def _winsor(s: pd.Series, lo=0.05, hi=0.95) -> pd.Series:
    if s.notna().sum() < 5:
        return s
    a, b = s.quantile([lo, hi])
    return s.clip(a, b)


def _z(s: pd.Series) -> pd.Series:
    sd = s.std()
    return (s - s.mean()) / sd if sd and sd > 0 else s * 0


def latest_fundamentals(panel: pd.DataFrame, qends: list[pd.Timestamp]) -> pd.DataFrame:
    """For each formation date, the newest statement already published."""
    out = []
    f = panel.dropna(subset=["roe", "de"], how="all").sort_values("available")
    for t in qends:
        known = f[f["available"] <= t]
        last = known.sort_values("fin_state").groupby("symbol").tail(1)
        # Stale statements (older than ~2 quarters + lag) are dropped.
        last = last[last["fin_state"] >= t - pd.Timedelta(days=300)]
        out.append(last.assign(qend=t)[["qend", "symbol", "fin_state", "roe", "de", "sector_code"]])
    return pd.concat(out, ignore_index=True)


def quality_signal(panel: pd.DataFrame, members: pd.DataFrame, roe_median_quarters: int | None = None) -> pd.DataFrame:
    """Quality = z(ROE) + z(-D/E), within the universe at each date.

    ROE is winsorised at the 5th/95th percentile each date.  D/E is
    ranked within sector (financials and insurers carry structural
    leverage) and turned into a z-score; negative D/E (negative equity)
    gets the worst score.  ``roe_median_quarters`` replaces TTM ROE with
    the median of the last N published TTM values (robustness check
    against one-off gains).
    """
    qends = sorted(members["qend"].unique())
    fund = latest_fundamentals(panel, qends)
    if roe_median_quarters:
        p = panel.sort_values(["symbol", "fin_state"])
        p["roe_med"] = p.groupby("symbol")["roe"].transform(
            lambda s: s.rolling(roe_median_quarters, min_periods=max(2, roe_median_quarters // 2)).median())
        fund = fund.merge(p[["symbol", "fin_state", "roe_med"]], on=["symbol", "fin_state"], how="left")
        fund["roe"] = fund["roe_med"]
    df = members.merge(fund, on=["qend", "symbol"], how="inner")
    df["de_adj"] = df["de"].where(df["de"] >= 0, np.inf)
    df["roe_w"] = df.groupby("qend")["roe"].transform(_winsor)
    df["z_roe"] = df.groupby("qend")["roe_w"].transform(_z)
    # Sector-neutral leverage: percentile within (date, sector), low D/E = high score.
    df["de_pct"] = df.groupby(["qend", "sector_code"])["de_adj"].rank(pct=True, ascending=False)
    df["z_de"] = df.groupby("qend")["de_pct"].transform(_z)
    df["quality"] = df["z_roe"] + df["z_de"]
    return df[["qend", "symbol", "fin_state", "roe", "de", "sector_code", "z_roe", "z_de", "quality"]]


def reversal_signal(returns: pd.DataFrame, members: pd.DataFrame) -> pd.DataFrame:
    """3-month reversal: minus the total return of the quarter ending at qend."""
    r = returns[["symbol", "qend", "total_return"]].copy()
    r["qend"] = r["qend"].map(lambda d: (pd.Period(d, "Q") + 1).end_time.normalize())
    df = members.merge(r, on=["qend", "symbol"], how="inner")
    df["reversal"] = -df["total_return"]
    return df[["qend", "symbol", "reversal"]].dropna()
