"""Project-wide settings: paths and the train/test split.

The split is fixed here, before any experiment is run, so that every
script reads the same dates. Do not move TRAIN_END after looking at test
results (see brief, section 2).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"
RAW_SETSMART = RAW / "setsmart"
RAW_EFIN = RAW / "efin"
PROCESSED = DATA / "processed"

# NVDR per-stock history in Efin starts on 2016-01-04.
DATA_START = pd.Timestamp("2016-01-04")
TRAIN_START = pd.Timestamp("2016-01-04")
TRAIN_END = pd.Timestamp("2022-12-30")  # last trading day of 2022
TEST_START = pd.Timestamp("2023-01-03")
# Last test formation date: its holding quarter (to 2026-06-30) is the last
# one Efin had market caps for when the data were pulled (Dec 2026).
TEST_LAST_FORMATION = pd.Timestamp("2026-03-31")

# Universe rebuild dates follow SET100's semi-annual review cycle.
# Membership chosen on the last trading day of June / December is used
# from the first trading day of the next half-year.
UNIVERSE_SIZE = 100
UNIVERSE_REVIEW_MONTHS = (6, 12)


def train_mask(index: pd.DatetimeIndex) -> pd.Series:
    """Boolean mask selecting train-period dates only."""
    return (index >= TRAIN_START) & (index <= TRAIN_END)
