"""Data-quality checks. Each returns a DataFrame of problem rows (empty = OK)."""
import pandas as pd


def duplicate_keys(df: pd.DataFrame, keys=("symbol", "date")) -> pd.DataFrame:
    return df[df.duplicated(list(keys), keep=False)].sort_values(list(keys))


def nvdr_identities(nvdr: pd.DataFrame, tol_baht: float = 1.0) -> pd.DataFrame:
    """net = buy - sell and total = buy + sell must hold for every row."""
    bad_net = (nvdr["buy_value_baht"] - nvdr["sell_value_baht"] - nvdr["net_value_baht"]).abs() > tol_baht
    bad_tot = (nvdr["buy_value_baht"] + nvdr["sell_value_baht"] - nvdr["total_value_baht"]).abs() > tol_baht
    return nvdr[bad_net | bad_tot]


def missing_days(df: pd.DataFrame, calendar: pd.DatetimeIndex, member: pd.DataFrame | None = None) -> pd.DataFrame:
    """Trading days on which a stock has no row (only while it is a member, if given)."""
    have = df.assign(x=True).pivot_table(index="date", columns="symbol", values="x", aggfunc="any")
    have = have.reindex(calendar).fillna(False).astype(bool)
    need = member.reindex(index=calendar, columns=have.columns).fillna(False).astype(bool) if member is not None else True
    gaps = (~have) & need
    s = gaps.stack()
    s = s[s]
    return s.reset_index().rename(columns={"level_0": "date"})[["date", "symbol"]]


def extreme_returns(tr: pd.DataFrame, threshold: float = 0.35) -> pd.DataFrame:
    """Daily total returns beyond the threshold. SET's daily limit is +/-30%,
    so anything larger is usually a missed corporate action."""
    return tr[tr["total_return"].abs() > threshold]
