"""Point-in-time investable universe rebuilt from market-cap snapshots.

Historical SET100 / SET50 constituent lists are not available, so we
rebuild an approximation: on each review date (last trading day of June
and December) rank every stock that was listed *on that date* by market
cap, keep the top N, and hold that list from the next trading day until
the next review. Stocks that later delist stay in the history for the
periods they qualified, which avoids survivorship bias.

SET's real rules also screen on free float and liquidity; add those as
extra filters here if the data allows.
"""
import pandas as pd


def review_dates(trading_days: pd.DatetimeIndex, months=(6, 12)) -> pd.DatetimeIndex:
    """Last trading day of each review month."""
    s = pd.Series(trading_days, index=trading_days)
    last = s.groupby([trading_days.year, trading_days.month]).max()
    return pd.DatetimeIndex([d for (y, m), d in last.items() if m in months])


def select_universe(
    snapshots: pd.DataFrame,
    size: int,
    min_trading_days_listed: int = 0,
) -> pd.DataFrame:
    """Pick the top ``size`` stocks by market cap on each review date.

    snapshots: columns review_date, symbol, market_cap, and optionally
        listed_days (trading days since listing, to drop fresh IPOs).
    Returns columns review_date, symbol, rank, market_cap.
    """
    df = snapshots.dropna(subset=["market_cap"]).copy()
    df = df[df["market_cap"] > 0]
    if min_trading_days_listed and "listed_days" in df:
        df = df[df["listed_days"] >= min_trading_days_listed]
    df["rank"] = df.groupby("review_date")["market_cap"].rank(ascending=False, method="first")
    picked = df[df["rank"] <= size].sort_values(["review_date", "rank"])
    return picked[["review_date", "symbol", "rank", "market_cap"]].reset_index(drop=True)


def membership_matrix(selection: pd.DataFrame, trading_days: pd.DatetimeIndex) -> pd.DataFrame:
    """Daily True/False membership, effective the trading day after review."""
    reviews = sorted(selection["review_date"].unique())
    symbols = sorted(selection["symbol"].unique())
    member = pd.DataFrame(False, index=trading_days, columns=symbols)
    for i, rd in enumerate(reviews):
        start_pos = trading_days.searchsorted(rd, side="right")
        end_pos = trading_days.searchsorted(reviews[i + 1], side="right") if i + 1 < len(reviews) else len(trading_days)
        names = selection.loc[selection["review_date"] == rd, "symbol"]
        member.iloc[start_pos:end_pos, member.columns.get_indexer(names)] = True
    return member
