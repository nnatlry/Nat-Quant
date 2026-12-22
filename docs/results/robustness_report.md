# Costs, configurations, overfitting checks and risk rules

Cost assumption: 0.20% per side of traded value (commission and fees about 0.10%, half-spread and market impact about 0.10%). Turnover = sum of |new weight - drifted old weight|, including the first purchase. Benchmark (SET100 TRI) carries no cost.

Configurations: 2 dimensions x 2 values = 4 quality configurations (quality, quality_roe8med) x (equal, cap-weighted top 20). The comparison signal (reversal) is run with the same two weightings.

## 1. Train: every configuration net of costs (selection data)

| configuration | ann. return net | ann. excess vs TRI | Sharpe net | Sharpe gross | IR | max DD | turnover / qtr |
|---|---|---|---|---|---|---|---|
| quality / equal | 3.34% | -1.15% | 0.27 | 0.29 | -0.14 | -26.22% | 55.19% |
| quality / cap | 5.28% | 0.78% | 0.38 | 0.41 | 0.03 | -22.64% | 50.02% |
| quality_roe8med / equal | 3.80% | -0.69% | 0.29 | 0.30 | -0.09 | -26.06% | 42.18% |
| quality_roe8med / cap | 5.43% | 0.94% | 0.39 | 0.41 | 0.05 | -22.84% | 38.32% |
| reversal / equal | 8.46% | 3.97% | 0.41 | 0.46 | 0.39 | -37.19% | 168.97% |
| reversal / cap | 11.77% | 7.28% | 0.56 | 0.62 | 0.62 | -31.60% | 175.54% |
| SET100 TRI | 4.49% |  | 0.33 |  |  | -33.69% |  |
| universe equal-weight (net) | 6.16% | 1.67% | 0.40 |  | 0.34 | -33.56% |  |
| universe cap-weight (net) | 6.21% | 1.72% | 0.42 |  | 0.68 | -32.91% |  |

**Selection rule:** highest train Sharpe net of costs among the 4 quality configurations. **Selected: quality_roe8med / cap** (Sharpe 0.39). Best baseline by train Sharpe: universe cap-weight (net) (0.42).

## 2. Checks on the selected configuration (train)

### Look-ahead test

Signal values are shifted one quarter earlier, so each portfolio is formed with the signal that would only be known at the next formation date.

| signal | Sharpe net, honest | Sharpe net, shifted 1 quarter ahead | change |
|---|---|---|---|
| quality_roe8med / cap | 0.39 | 0.43 | 0.04 |
| reversal / cap | 0.56 | -2.91 | -3.47 |

### Costs

| | Sharpe | ann. return |
|---|---|---|
| zero cost | 0.41 | 5.75% |
| 0.20% per side (base) | 0.39 | 5.43% |
| 0.40% per side (2x) | 0.37 | 5.11% |

Break-even cost vs universe cap-weight (net) (Sharpe 0.42): **none**. The selected configuration has a lower Sharpe than this baseline even at zero cost.

### Deflated Sharpe Ratio

Trials counted: 6 configurations (quality / equal, quality / cap, quality_roe8med / equal, quality_roe8med / cap, reversal / equal, reversal / cap).

| item | value |
|---|---|
| Sharpe per quarter (selected, net) | 0.196 |
| variance of trial Sharpes | 0.00279 |
| expected max Sharpe under no skill, SR0 | 0.069 |
| quarters T, skewness, kurtosis | 26, -0.85, 3.50 |
| Probabilistic Sharpe vs 0 | 0.816 |
| **Deflated Sharpe Ratio** (probability true SR > SR0) | **0.721** |

## 3. Risk measures, limits and kill rule (set from train)

Quarterly data, historical method, 95% level. With 26 quarters the 5% tail holds one or two observations, so these numbers are rough.

| measure (selected, net) | train value | limit for test |
|---|---|---|
| quarterly VaR 95% | 12.75% | a quarter losing more than 12.75% counts as a breach |
| quarterly ES 95% | 17.77% | reported |
| active (vs TRI) quarterly VaR 95% | 6.71% | a quarter trailing the TRI by more than 6.71% counts as a breach |
| active quarterly ES 95% | 6.86% | reported |
| max drawdown | -22.84% | drawdown deeper than -22.84% counts as a breach |
| max relative drawdown vs TRI | -11.09% | **kill rule:** stop when relative drawdown reaches -16.64% (1.5x train), then hold the benchmark |

## 4. Test: selected configuration, run once with everything above fixed

Note on order: the test period of the equal-weight portfolios had already been run (see WORKLOG) before costs, the cap-weighted configurations, the selection rule, the limits and the kill rule were added. None of the choices above uses test data, but they were made after the earlier test results were seen.

| configuration | ann. return net | ann. excess vs TRI | Sharpe net | Sharpe gross | IR | max DD | turnover / qtr |
|---|---|---|---|---|---|---|---|
| quality_roe8med / cap (selected) | 19.78% | 16.64% | 0.73 | 0.74 | 1.22 | -29.62% | 42.58% |
| quality_roe8med / cap, killed per rule | 19.78% | 16.64% | 0.73 |  | 1.22 | -29.62% |  |
| SET100 TRI | 3.14% |  | 0.25 |  |  | -25.24% |  |
| universe equal-weight (net) | -4.93% | -8.07% | -0.19 |  | -1.41 | -35.04% |  |
| universe cap-weight (net) | 4.49% | 1.36% | 0.31 |  | 0.83 | -23.84% |  |

At 2x cost the test Sharpe is 0.72 (base 0.73, zero cost 0.74).

| rule | breaches in test (of 14 quarters) |
|---|---|
| quarterly loss beyond train VaR (12.75%) | 1 |
| quarter trailing TRI beyond train active VaR (6.71%) | 1 |
| drawdown deeper than train max drawdown (-22.84%) | 2 quarter-ends |
| kill rule (relative drawdown -16.64%) | did not fire |

Factor regression of the selected configuration's active return, net of costs (Newey-West, 1 lag):

| period | alpha (ann.) | t | SMB | HML | MOM | MKT | R² |
|---|---|---|---|---|---|---|---|
| train | 2.70% | 0.63 | -0.09 | -0.29 | -0.03 | -0.16 | 0.29 |
| test | 23.41% | 1.89 | 0.39 | -0.20 | -0.08 | 0.37 | 0.51 |

Concentration of the selected configuration (diagnostic only):

| period | largest single weight (max over quarters) | biggest contributor | its summed contribution | ann. return net, that stock removed |
|---|---|---|---|---|
| train | 47% (AOT) | AOT | 26.2% | 2.32% |
| test | 48% (DELTA) | DELTA | 77.0% | 4.47% |

## 5. Crisis periods (one quarter each; data are quarterly)

| crisis | holding quarter | selected (net) | SET100 TRI | universe equal-weight | difference vs TRI |
|---|---|---|---|---|---|
| COVID-19 crash, Jan-Mar 2020 (train) | 2020-01-01 to 2020-03-31 | -22.38% | -28.99% | -28.05% | +6.61% |
| US tariff shock, Apr-Jun 2025 (test) | 2025-04-01 to 2025-06-30 | 4.62% | -4.07% | -7.58% | +8.69% |

## Appendix: every configuration in the test period (not used for selection)

| configuration | ann. return net | ann. excess vs TRI | Sharpe net | Sharpe gross | IR | max DD | turnover / qtr |
|---|---|---|---|---|---|---|---|
| quality / equal | -3.91% | -7.04% | -0.10 | -0.08 | -0.79 | -30.82% | 51.13% |
| quality / cap | 13.53% | 10.39% | 0.54 | 0.55 | 0.82 | -31.20% | 35.30% |
| quality_roe8med / equal | -1.49% | -4.63% | 0.02 | 0.03 | -0.46 | -25.63% | 44.83% |
| quality_roe8med / cap | 19.78% | 16.64% | 0.73 | 0.74 | 1.22 | -29.62% | 42.58% |
| reversal / equal | -7.01% | -10.14% | -0.17 | -0.12 | -0.86 | -39.64% | 158.55% |
| reversal / cap | 6.32% | 3.18% | 0.37 | 0.42 | 0.30 | -26.56% | 163.82% |

