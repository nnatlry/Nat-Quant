# Theme C extra analyses

Signals tried (backtested) = 3: quality, quality_roe8med, reversal. ESG and NVDR were dropped before any backtest; the ROE and D/E halves were diagnostics only.

## Train (26 quarters, 2016-06-30 to 2022-09-30)

### Overlap with the comparison signal (reversal)

| signal | mean rank corr with reversal | min | max | IC | IC t | IC after removing reversal | t |
|---|---|---|---|---|---|---|---|
| quality | -0.020 | -0.332 | 0.348 | 0.003 | 0.09 | 0.009 | 0.30 |
| quality_roe8med | -0.004 | -0.297 | 0.349 | 0.003 | 0.10 | 0.007 | 0.23 |

### Alpha t-stat against significance hurdles

Hurdles (two-sided 5%): single test 1.96 (normal) / 2.08 (t, df=21); Harvey-Liu-Zhu 3.0; Bonferroni for 3 signals 2.39 (normal) / 2.60 (t, df=21).

| signal | portfolio | alpha (ann.) | t | > 1.96 | > 3.0 | > Bonferroni (t) |
|---|---|---|---|---|---|---|
| quality | top-20 active | 1.38% | 0.45 | no | no | no |
| quality | Q5-Q1 long-short | -1.54% | -0.31 | no | no | no |
| quality_roe8med | top-20 active | 1.51% | 0.49 | no | no | no |
| quality_roe8med | Q5-Q1 long-short | 0.93% | 0.18 | no | no | no |
| reversal | top-20 active | 4.92% | 1.13 | no | no | no |
| reversal | Q5-Q1 long-short | 0.42% | 0.05 | no | no | no |

### Are quintile returns ordered by signal rank? (annualised, Q1 = lowest signal)

| signal | Q1 | Q2 | Q3 | Q4 | Q5 | rank corr (quintile, return) | falls between neighbours | quarters Q5 > Q1 |
|---|---|---|---|---|---|---|---|---|
| quality | 9.23% | 8.90% | 9.28% | 8.17% | 5.51% | -0.70 | 3 of 4 | 12 of 26 |
| quality_roe8med | 7.01% | 13.13% | 9.24% | 5.37% | 6.51% | -0.60 | 2 of 4 | 13 of 26 |
| reversal | 8.47% | 7.23% | 5.96% | 5.89% | 13.18% | 0.00 | 3 of 4 | 13 of 26 |

## Test (14 quarters, 2022-12-31 to 2026-03-31)

### Overlap with the comparison signal (reversal)

| signal | mean rank corr with reversal | min | max | IC | IC t | IC after removing reversal | t |
|---|---|---|---|---|---|---|---|
| quality | -0.010 | -0.169 | 0.129 | 0.008 | 0.29 | 0.014 | 0.50 |
| quality_roe8med | -0.010 | -0.213 | 0.183 | 0.011 | 0.39 | 0.012 | 0.42 |

### Alpha t-stat against significance hurdles

Hurdles (two-sided 5%): single test 1.96 (normal) / 2.26 (t, df=9); Harvey-Liu-Zhu 3.0; Bonferroni for 3 signals 2.39 (normal) / 2.93 (t, df=9).

| signal | portfolio | alpha (ann.) | t | > 1.96 | > 3.0 | > Bonferroni (t) |
|---|---|---|---|---|---|---|
| quality | top-20 active | 9.97% | 2.45 | yes | no | no |
| quality | Q5-Q1 long-short | 3.64% | 0.67 | no | no | no |
| quality_roe8med | top-20 active | 12.87% | 2.09 | yes | no | no |
| quality_roe8med | Q5-Q1 long-short | 9.36% | 0.96 | no | no | no |
| reversal | top-20 active | 12.88% | 2.15 | yes | no | no |
| reversal | Q5-Q1 long-short | 12.00% | 1.61 | no | no | no |

### Are quintile returns ordered by signal rank? (annualised, Q1 = lowest signal)

| signal | Q1 | Q2 | Q3 | Q4 | Q5 | rank corr (quintile, return) | falls between neighbours | quarters Q5 > Q1 |
|---|---|---|---|---|---|---|---|---|
| quality | 0.54% | -3.58% | -8.09% | -3.92% | -1.64% | -0.30 | 2 of 4 | 7 of 14 |
| quality_roe8med | 0.37% | -1.70% | -9.49% | -7.31% | 0.84% | 0.10 | 2 of 4 | 8 of 14 |
| reversal | -3.79% | -3.70% | -5.32% | -0.08% | -3.06% | 0.60 | 2 of 4 | 8 of 14 |

