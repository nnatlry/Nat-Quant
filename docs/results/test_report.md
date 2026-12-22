# Test-period results (formation 2022-12-31 to 2026-03-31, 14 quarters)

Returns are quarterly total-return proxies (see WORKLOG). Risk-free rate taken as 0.
Long-only portfolio: equal-weight top 20 of the top-100 universe, rebalanced quarterly, no costs.

## Summary

| | quality | quality_roe8med | reversal | universe EW | SET100 TRI (approx) |
|---|---|---|---|---|---|
| Ann. return | -3.50% | -1.13% | -5.79% | -4.76% | 3.14% |
| Ann. excess vs benchmark | -6.64% | -4.26% | -8.93% | -7.90% |  |
| Ann. volatility | 20.33% | 20.16% | 24.86% | 18.23% | 19.99% |
| Sharpe (rf=0) | -0.08 | 0.03 | -0.12 | -0.18 | 0.25 |
| Tracking error | 8.84% | 10.01% | 10.78% | 5.97% |  |
| Information ratio | -0.74 | -0.42 | -0.74 | -1.38 |  |
| Hit rate vs benchmark | 42.86% | 50.00% | 35.71% | 28.57% |  |
| Max drawdown | -30.17% | -25.04% | -37.74% | -34.85% | -25.24% |
| Avg one-way turnover / quarter | 20.00% | 16.15% | 77.31% |  |  |
| Mean rank IC | 0.01 | 0.01 | -0.00 |  |  |
| IC t-stat | 0.29 | 0.39 | -0.05 |  |  |
| Q5-Q1 spread, annualised | -2.18% | 0.47% | 0.73% |  |  |
| Q5-Q1 t-stat | -0.43 | 0.07 | 0.11 |  |  |

## Quintile mean returns (annualised, Q1 = lowest signal)

| signal | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| quality | 0.54% | -3.58% | -8.09% | -3.92% | -1.64% |
| quality_roe8med | 0.37% | -1.70% | -9.49% | -7.31% | 0.84% |
| reversal | -3.79% | -3.70% | -5.32% | -0.08% | -3.06% |

## Factor regression of active return (portfolio minus benchmark)

Active_t = alpha + b1 SMB + b2 HML + b3 MOM + b4 MKT + e. Newey-West SE, 1 lag.
HML uses dividend yield as the value measure (book value not pulled). Alpha is per quarter.

**quality** (n=14, R²=0.62)

| | coef | t |
|---|---|---|
| alpha | 0.0249 | 2.45 |
| SMB | 0.4636 | 2.27 |
| HML | -0.5231 | -2.07 |
| MOM | -0.2283 | -2.29 |
| MKT | -0.3279 | -4.24 |
| alpha, annualised | 9.97% | |

**quality_roe8med** (n=14, R²=0.57)

| | coef | t |
|---|---|---|
| alpha | 0.0322 | 2.09 |
| SMB | 0.4405 | 1.57 |
| HML | -0.4784 | -1.57 |
| MOM | -0.4454 | -2.92 |
| MKT | -0.4063 | -3.15 |
| alpha, annualised | 12.87% | |

**reversal** (n=14, R²=0.74)

| | coef | t |
|---|---|---|
| alpha | 0.0322 | 2.15 |
| SMB | 0.5081 | 2.15 |
| HML | -0.6737 | -2.13 |
| MOM | -0.4866 | -4.92 |
| MKT | -0.2263 | -2.48 |
| alpha, annualised | 12.88% | |

## Diagnostic: the two halves of quality

Not used to choose the signal (that would be fitting); reported to explain the result.

| component | mean IC | IC t | Q1 | Q5 | Q5-Q1 (ann.) |
|---|---|---|---|---|---|
| ROE (high = high score) | 0.032 | 0.98 | -4.10% | -2.44% | 1.66% |
| D/E (low = high score) | -0.009 | -0.32 | -1.59% | -4.90% | -3.32% |

## Factor returns (quarterly)

| factor | mean | std |
|---|---|---|
| MKT | 1.23% | 9.99% |
| SMB | -1.54% | 4.46% |
| HML | 5.14% | 4.84% |
| MOM | 1.42% | 5.70% |

Correlation of top-20 returns: quality vs reversal 0.99

