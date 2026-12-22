# Train-period results (formation 2016-06-30 to 2022-09-30, 26 quarters)

Returns are quarterly total-return proxies (see WORKLOG). Risk-free rate taken as 0.
Long-only portfolio: equal-weight top 20 of the top-100 universe, rebalanced quarterly, no costs.

## Summary

| | quality | quality_roe8med | reversal | universe EW | SET100 TRI (approx) |
|---|---|---|---|---|---|
| Ann. return | 3.80% | 4.16% | 9.92% | 6.33% | 4.49% |
| Ann. excess vs benchmark | -0.70% | -0.34% | 5.43% | 1.84% |  |
| Ann. volatility | 19.07% | 19.53% | 28.62% | 20.27% | 19.38% |
| Sharpe (rf=0) | 0.29 | 0.30 | 0.46 | 0.41 | 0.33 |
| Tracking error | 9.48% | 8.81% | 14.12% | 5.00% |  |
| Information ratio | -0.09 | -0.05 | 0.48 | 0.37 |  |
| Hit rate vs benchmark | 53.85% | 53.85% | 57.69% | 57.69% |  |
| Max drawdown | -25.39% | -25.40% | -35.24% | -33.47% | -33.69% |
| Avg one-way turnover / quarter | 22.80% | 15.60% | 83.60% |  |  |
| Mean rank IC | 0.00 | 0.00 | 0.03 |  |  |
| IC t-stat | 0.09 | 0.10 | 0.72 |  |  |
| Q5-Q1 spread, annualised | -3.72% | -0.49% | 4.72% |  |  |
| Q5-Q1 t-stat | -0.71 | -0.10 | 0.59 |  |  |

## Quintile mean returns (annualised, Q1 = lowest signal)

| signal | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| quality | 9.23% | 8.90% | 9.28% | 8.17% | 5.51% |
| quality_roe8med | 7.01% | 13.13% | 9.24% | 5.37% | 6.51% |
| reversal | 8.47% | 7.23% | 5.96% | 5.89% | 13.18% |

## Factor regression of active return (portfolio minus benchmark)

Active_t = alpha + b1 SMB + b2 HML + b3 MOM + b4 MKT + e. Newey-West SE, 1 lag.
HML uses dividend yield as the value measure (book value not pulled). Alpha is per quarter.

**quality** (n=26, R²=0.57)

| | coef | t |
|---|---|---|
| alpha | 0.0035 | 0.45 |
| SMB | 0.3781 | 6.65 |
| HML | -0.3149 | -3.21 |
| MOM | -0.0154 | -0.14 |
| MKT | -0.1260 | -1.31 |
| alpha, annualised | 1.38% | |

**quality_roe8med** (n=26, R²=0.57)

| | coef | t |
|---|---|---|
| alpha | 0.0038 | 0.49 |
| SMB | 0.3978 | 6.40 |
| HML | -0.2679 | -2.23 |
| MOM | -0.0635 | -0.51 |
| MKT | -0.1033 | -1.52 |
| alpha, annualised | 1.51% | |

**reversal** (n=26, R²=0.55)

| | coef | t |
|---|---|---|
| alpha | 0.0123 | 1.13 |
| SMB | 0.6274 | 3.64 |
| HML | 0.1372 | 0.55 |
| MOM | 0.0131 | 0.05 |
| MKT | 0.2398 | 1.38 |
| alpha, annualised | 4.92% | |

## Diagnostic: the two halves of quality

Not used to choose the signal (that would be fitting); reported to explain the result.

| component | mean IC | IC t | Q1 | Q5 | Q5-Q1 (ann.) |
|---|---|---|---|---|---|
| ROE (high = high score) | 0.008 | 0.23 | 8.90% | 9.29% | 0.40% |
| D/E (low = high score) | -0.012 | -0.59 | 10.86% | 3.97% | -6.89% |

## Factor returns (quarterly)

| factor | mean | std |
|---|---|---|
| MKT | 1.59% | 9.69% |
| SMB | -0.08% | 6.88% |
| HML | 1.03% | 5.66% |
| MOM | 0.18% | 6.34% |

Correlation of top-20 returns: quality vs reversal 0.87

