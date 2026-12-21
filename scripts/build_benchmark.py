"""Build the approximate SET100 TRI from SETSMART price-index exports.

Usage: python scripts/build_benchmark.py
Writes data/processed/set100_tri_approx.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from natquant.benchmark import approximate_tri  # noqa: E402
from natquant.config import PROCESSED, RAW_SETSMART  # noqa: E402
from natquant.setsmart import read_index_exports  # noqa: E402

files = sorted(RAW_SETSMART.glob("set100_*.xls"))
index = read_index_exports(files)
tri = approximate_tri(index)
PROCESSED.mkdir(parents=True, exist_ok=True)
out = PROCESSED / "set100_tri_approx.csv"
tri.to_csv(out, index_label="date")
print(f"{len(tri)} days, {tri.index.min().date()} to {tri.index.max().date()} -> {out}")
