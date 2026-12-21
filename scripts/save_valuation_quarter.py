"""Save one stock's efin_valuation_quarter_get result as a CSV.

The Efin connector is only reachable through Claude's MCP tools (direct
HTTP returns 403), so each pull was copied from the tool output as
whitespace-separated lines, newest first:

    fin_state  mcap_million_thb  roe_ttm_pct  de_ratio  dividend_yield_pct

with "-" for a missing value (e.g. quarters before listing), and piped in:

    python scripts/save_valuation_quarter.py PTT < ptt.txt

The market cap is rounded to million THB. Every pull is also logged in
data/raw/efin/pull_log.csv (tool, parameters, row count, time).
"""
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data/raw/efin/valuation_quarter"


def convert(lines):
    out = ["fin_state,q,mcap_m,roe,de,dy"]
    for line in lines:
        parts = line.split()
        if not parts:
            continue
        d, m, r, de, dy = parts
        y, mo = int(d[:4]), int(d[5:7])
        f = lambda x: "" if x == "-" else x  # noqa: E731
        out.append(f"{d},{y}Q{(mo - 1) // 3 + 1},{f(m)},{f(r)},{f(de)},{f(dy)}")
    return out


if __name__ == "__main__":
    sym = sys.argv[1]
    rows = convert(sys.stdin)
    (OUT / f"{sym}.csv").write_text("\n".join(rows) + "\n")
    print(sym, len(rows) - 1)
