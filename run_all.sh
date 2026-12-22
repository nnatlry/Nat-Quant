#!/usr/bin/env bash
# Rebuild every number in docs/results from the CSVs in data/raw, then check they match.
# Usage: ./run_all.sh          (after: pip install -r requirements.txt)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}

echo "== 1/9 benchmark: SET100 TRI approximation";  $PY scripts/build_benchmark.py > /dev/null
echo "== 2/9 train: universe, returns, signals";     $PY scripts/build_quarterly.py train > /dev/null
echo "== 3/9 train: evaluation";                     $PY scripts/analyze_train.py train > /dev/null
echo "== 4/9 test: universe, returns, signals";      $PY scripts/build_quarterly.py test > /dev/null
echo "== 5/9 test: evaluation";                      $PY scripts/analyze_train.py test > /dev/null
echo "== 6/9 theme C extras";                         $PY scripts/theme_c_extras.py > /dev/null
echo "== 7/9 costs, configurations, risk rules";    $PY scripts/robustness.py > /dev/null
echo "== 8/9 self-written methods vs libraries";   $PY scripts/method_check.py > /dev/null
echo "== 9/9 unit tests";                             $PY -m pytest -q

echo "== compare with docs/results"
status=0
for f in train_report.md test_report.md theme_c_extras.md robustness_report.md method_check.md; do
  if diff -q "data/processed/$f" "docs/results/$f" > /dev/null; then
    echo "match    $f"
  else
    echo "DIFFERS  $f"; diff "data/processed/$f" "docs/results/$f" | head -20; status=1
  fi
done
exit $status
