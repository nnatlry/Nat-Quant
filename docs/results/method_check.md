# Self-written methods compared with library implementations

| method | self-written (file) | library reference | largest difference over all cases |
|---|---|---|---|
| OLS with Newey-West SE (lag 1) | `backtest.ols_newey_west` | statsmodels 0.15.0 OLS HAC, use_correction | coef < 1e-12, SE < 1e-12 |
| Spearman rank IC | `backtest.information_coefficient` | scipy `stats.spearmanr` | < 1e-12 |
| Student-t critical value | `backtest.t_critical` | scipy `stats.t.ppf` | < 1e-08 |

## 1. Newey-West OLS (factor regression of top-20 active return, every signal and period)

| period | signal | max abs coef diff | max abs SE diff | max abs t diff | alpha t (mine) | alpha t (statsmodels) |
|---|---|---|---|---|---|---|
| train | quality | < 1e-12 | < 1e-12 | < 1e-12 | 0.4500 | 0.4500 |
| train | quality_roe8med | < 1e-12 | < 1e-12 | < 1e-12 | 0.4922 | 0.4922 |
| train | reversal | < 1e-12 | < 1e-12 | < 1e-12 | 1.1324 | 1.1324 |
| test | quality | < 1e-12 | < 1e-12 | < 1e-12 | 2.4497 | 2.4497 |
| test | quality_roe8med | < 1e-12 | < 1e-12 | < 1e-12 | 2.0884 | 2.0884 |
| test | reversal | < 1e-12 | < 1e-12 | < 1e-12 | 2.1509 | 2.1509 |

## 2. Spearman rank IC (per formation date)

| period | signal | dates | max abs IC diff | mean IC (mine) | mean IC (scipy) |
|---|---|---|---|---|---|
| train | quality | 26 | < 1e-12 | 0.002777 | 0.002777 |
| train | quality_roe8med | 26 | < 1e-12 | 0.003003 | 0.003003 |
| train | reversal | 26 | < 1e-12 | 0.030241 | 0.030241 |
| test | quality | 14 | < 1e-12 | 0.008482 | 0.008482 |
| test | quality_roe8med | 14 | < 1e-12 | 0.010691 | 0.010691 |
| test | reversal | 14 | < 1e-12 | -0.002104 | -0.002104 |

## 3. Student-t critical values (used for the Bonferroni hurdles)

| two-sided alpha | df | mine | scipy | abs diff |
|---|---|---|---|---|
| 0.0500 | 9 | 2.262157 | 2.262157 | < 1e-08 |
| 0.0500 | 21 | 2.079614 | 2.079614 | < 1e-08 |
| 0.0167 | 9 | 2.933324 | 2.933324 | < 1e-08 |
| 0.0167 | 21 | 2.601350 | 2.601350 | < 1e-08 |
| 0.0100 | 30 | 2.749996 | 2.749996 | < 1e-08 |

