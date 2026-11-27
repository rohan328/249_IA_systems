# EXPLORATORY low-coverage selective risk (not the registered endpoint)

**Status:** exploratory, defined after the locked test was opened. It reuses the frozen monitors, fixed candidate sets and labels. It does not change or replace the registered primary result, which did not meet its success criterion.

**Why:** at score >= 0.05 between 83% and 90% of candidates are incorrect, so at 60/80/90% coverage every method already attains the oracle floor `1 - correct/(coverage*N)`. Ranking differences can only appear at coverages below the correct-candidate fraction (about 10-17%).

Regime: `clean` (monitors trained on clean frames). Paired frame bootstrap: 1000 resamples, coverage cut recomputed in each resample. Delta = proposed - baseline in percentage points of accepted-error rate; negative favours the proposed monitor. No multiplicity correction is applied across the many cells below.

## Accepted-error rate at 10% coverage (score >= 0.05)

| detector | condition | lmd_lite | native | proposed | oracle_risk |
| --- | --- | --- | --- | --- | --- |
| pointpillars | clean | 0.08815 | 0.09055 | 0.08655 | 0.00000 |
| pointpillars | dropout_025 | 0.27772 | 0.26239 | 0.27428 | 0.12972 |
| pointpillars | dropout_050 | 0.14850 | 0.13231 | 0.13593 | 0.00000 |
| pointpillars | dropout_075 | 0.11850 | 0.11463 | 0.11161 | 0.00000 |
| pointpillars | lines_16 | 0.27111 | 0.25811 | 0.28111 | 0.04026 |
| pointpillars | lines_32 | 0.17060 | 0.15516 | 0.15589 | 0.00000 |
| voxelnext | clean | 0.04800 | 0.05720 | 0.04902 | 0.00000 |
| voxelnext | dropout_025 | 0.09839 | 0.10310 | 0.16124 | 0.00000 |
| voxelnext | dropout_050 | 0.06457 | 0.07333 | 0.06972 | 0.00000 |
| voxelnext | dropout_075 | 0.05678 | 0.06308 | 0.04626 | 0.00000 |
| voxelnext | lines_16 | 0.24413 | 0.24820 | 0.30204 | 0.01859 |
| voxelnext | lines_32 | 0.08808 | 0.09108 | 0.09909 | 0.00000 |

## Paired intervals (score >= 0.05)

| detector | condition | baseline | coverage | delta_pp | ci95_pp | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| voxelnext | clean | native | 0.05 | -0.40854 | [-2.01, 1.01] | no clear difference |
| voxelnext | clean | native | 0.10 | -0.81708 | [-2.20, 0.10] | no clear difference |
| voxelnext | clean | native | 0.15 | -2.69976 | [-3.72, -1.56] | proposed better |
| voxelnext | clean | native | 0.20 | -0.76601 | [-1.42, -0.34] | proposed better |
| voxelnext | clean | native | 0.167 (=correct fraction) | -1.65236 | [-2.72, -0.79] | proposed better |
| voxelnext | clean | lmd_lite | 0.05 | 0.00000 | [-1.02, 0.82] | no clear difference |
| voxelnext | clean | lmd_lite | 0.10 | 0.10213 | [-0.92, 0.82] | no clear difference |
| voxelnext | clean | lmd_lite | 0.15 | -0.74899 | [-1.31, 0.20] | no clear difference |
| voxelnext | clean | lmd_lite | 0.20 | -0.45961 | [-0.84, 0.00] | no clear difference |
| voxelnext | clean | lmd_lite | 0.167 (=correct fraction) | -0.73437 | [-1.31, -0.10] | proposed better |
| voxelnext | dropout_025 | native | 0.05 | 1.78787 | [-0.67, 4.65] | no clear difference |
| voxelnext | dropout_025 | native | 0.10 | 5.81332 | [3.78, 8.09] | proposed worse |
| voxelnext | dropout_025 | native | 0.15 | 2.85182 | [1.41, 4.72] | proposed worse |
| voxelnext | dropout_025 | native | 0.20 | 1.31622 | [0.51, 2.34] | proposed worse |
| voxelnext | dropout_025 | native | 0.141 (=correct fraction) | 3.81918 | [2.35, 5.51] | proposed worse |
| voxelnext | dropout_025 | lmd_lite | 0.05 | 4.60678 | [2.25, 7.83] | proposed worse |
| voxelnext | dropout_025 | lmd_lite | 0.10 | 6.28496 | [4.16, 8.39] | proposed worse |
| voxelnext | dropout_025 | lmd_lite | 0.15 | 2.63244 | [1.24, 4.30] | proposed worse |
| voxelnext | dropout_025 | lmd_lite | 0.20 | 1.48075 | [0.60, 2.36] | proposed worse |
| voxelnext | dropout_025 | lmd_lite | 0.141 (=correct fraction) | 3.58535 | [1.97, 5.31] | proposed worse |
| voxelnext | dropout_050 | native | 0.05 | -1.53223 | [-2.88, -0.22] | proposed better |
| voxelnext | dropout_050 | native | 0.10 | -0.36117 | [-1.67, 1.20] | no clear difference |
| voxelnext | dropout_050 | native | 0.15 | 0.21889 | [-0.74, 1.46] | no clear difference |
| voxelnext | dropout_050 | native | 0.20 | -0.07661 | [-0.89, 0.54] | no clear difference |
| voxelnext | dropout_050 | native | 0.164 (=correct fraction) | 0.33333 | [-0.74, 1.32] | no clear difference |
| voxelnext | dropout_050 | lmd_lite | 0.05 | -0.87556 | [-2.14, 0.22] | no clear difference |
| voxelnext | dropout_050 | lmd_lite | 0.10 | 0.51439 | [-0.64, 1.96] | no clear difference |
| voxelnext | dropout_050 | lmd_lite | 0.15 | 0.43778 | [-0.44, 1.47] | no clear difference |
| voxelnext | dropout_050 | lmd_lite | 0.20 | 0.19700 | [-0.60, 0.77] | no clear difference |
| voxelnext | dropout_050 | lmd_lite | 0.164 (=correct fraction) | 0.66667 | [-0.14, 1.55] | no clear difference |
| voxelnext | dropout_075 | native | 0.05 | -1.47198 | [-3.17, 0.00] | no clear difference |
| voxelnext | dropout_075 | native | 0.10 | -1.68226 | [-2.88, -0.68] | proposed better |
| voxelnext | dropout_075 | native | 0.15 | -0.98132 | [-2.16, -0.21] | proposed better |
| voxelnext | dropout_075 | native | 0.20 | -0.52571 | [-1.22, 0.17] | no clear difference |
| voxelnext | dropout_075 | native | 0.168 (=correct fraction) | -0.81199 | [-1.67, 0.08] | no clear difference |
| voxelnext | dropout_075 | lmd_lite | 0.05 | 0.00000 | [-1.20, 1.25] | no clear difference |
| voxelnext | dropout_075 | lmd_lite | 0.10 | -1.05141 | [-2.08, -0.21] | proposed better |
| voxelnext | dropout_075 | lmd_lite | 0.15 | -0.02453 | [-0.97, 0.76] | no clear difference |
| voxelnext | dropout_075 | lmd_lite | 0.20 | -0.26285 | [-0.86, 0.32] | no clear difference |
| voxelnext | dropout_075 | lmd_lite | 0.168 (=correct fraction) | -0.12492 | [-0.82, 0.44] | no clear difference |
| voxelnext | lines_16 | native | 0.05 | 5.68932 | [2.26, 9.26] | proposed worse |
| voxelnext | lines_16 | native | 0.10 | 5.38454 | [3.40, 7.52] | proposed worse |
| voxelnext | lines_16 | native | 0.15 | 2.77693 | [1.79, 4.01] | proposed worse |
| voxelnext | lines_16 | native | 0.20 | 1.57472 | [0.96, 2.11] | proposed worse |
| voxelnext | lines_16 | native | 0.098 (=correct fraction) | 6.00394 | [3.49, 7.90] | proposed worse |
| voxelnext | lines_16 | lmd_lite | 0.05 | 5.04927 | [2.17, 8.42] | proposed worse |
| voxelnext | lines_16 | lmd_lite | 0.10 | 5.79092 | [3.62, 7.55] | proposed worse |
| voxelnext | lines_16 | lmd_lite | 0.15 | 3.04785 | [1.98, 4.19] | proposed worse |
| voxelnext | lines_16 | lmd_lite | 0.20 | 1.47313 | [0.93, 2.08] | proposed worse |
| voxelnext | lines_16 | lmd_lite | 0.098 (=correct fraction) | 5.79709 | [3.81, 7.74] | proposed worse |
| voxelnext | lines_32 | native | 0.05 | -1.60144 | [-3.77, 0.80] | no clear difference |
| voxelnext | lines_32 | native | 0.10 | 0.80072 | [-0.96, 1.88] | no clear difference |
| voxelnext | lines_32 | native | 0.15 | 0.20018 | [-1.06, 1.21] | no clear difference |
| voxelnext | lines_32 | native | 0.20 | -0.20018 | [-0.90, 0.25] | no clear difference |
| voxelnext | lines_32 | native | 0.145 (=correct fraction) | -0.34412 | [-1.12, 1.55] | no clear difference |
| voxelnext | lines_32 | lmd_lite | 0.05 | 0.20018 | [-1.74, 2.09] | no clear difference |
| voxelnext | lines_32 | lmd_lite | 0.10 | 1.10099 | [-0.58, 2.19] | no clear difference |
| voxelnext | lines_32 | lmd_lite | 0.15 | 0.53381 | [-0.68, 1.32] | no clear difference |
| voxelnext | lines_32 | lmd_lite | 0.20 | -0.30027 | [-0.71, 0.15] | no clear difference |
| voxelnext | lines_32 | lmd_lite | 0.145 (=correct fraction) | 0.13765 | [-0.40, 1.72] | no clear difference |
| pointpillars | clean | native | 0.05 | 0.16027 | [-0.80, 1.12] | no clear difference |
| pointpillars | clean | native | 0.10 | -0.40067 | [-1.49, 0.40] | no clear difference |
| pointpillars | clean | native | 0.15 | -0.47279 | [-1.41, -0.08] | proposed better |
| pointpillars | clean | native | 0.20 | -0.44074 | [-0.96, -0.20] | proposed better |
| pointpillars | clean | native | 0.129 (=correct fraction) | -0.80704 | [-1.52, -0.06] | proposed better |
| pointpillars | clean | lmd_lite | 0.05 | 0.00000 | [-0.69, 0.80] | no clear difference |
| pointpillars | clean | lmd_lite | 0.10 | -0.16027 | [-1.12, 0.24] | no clear difference |
| pointpillars | clean | lmd_lite | 0.15 | -0.20568 | [-0.71, 0.27] | no clear difference |
| pointpillars | clean | lmd_lite | 0.20 | -0.12020 | [-0.40, 0.04] | no clear difference |
| pointpillars | clean | lmd_lite | 0.129 (=correct fraction) | -0.68290 | [-1.25, 0.02] | no clear difference |
| pointpillars | dropout_025 | native | 0.05 | 0.59806 | [-1.08, 2.03] | no clear difference |
| pointpillars | dropout_025 | native | 0.10 | 1.18925 | [0.07, 2.20] | proposed worse |
| pointpillars | dropout_025 | native | 0.15 | 0.73326 | [0.09, 1.17] | proposed worse |
| pointpillars | dropout_025 | native | 0.20 | 0.13749 | [-0.10, 0.38] | no clear difference |
| pointpillars | dropout_025 | native | 0.087 (=correct fraction) | 1.42181 | [0.11, 2.53] | proposed worse |
| pointpillars | dropout_025 | lmd_lite | 0.05 | -1.05176 | [-2.44, 0.68] | no clear difference |
| pointpillars | dropout_025 | lmd_lite | 0.10 | -0.34371 | [-1.23, 0.70] | no clear difference |
| pointpillars | dropout_025 | lmd_lite | 0.15 | 0.64160 | [0.04, 0.96] | proposed worse |
| pointpillars | dropout_025 | lmd_lite | 0.20 | -0.06874 | [-0.30, 0.10] | no clear difference |
| pointpillars | dropout_025 | lmd_lite | 0.087 (=correct fraction) | -0.07899 | [-1.43, 0.81] | no clear difference |
| pointpillars | dropout_050 | native | 0.05 | -0.51002 | [-1.61, 0.90] | no clear difference |
| pointpillars | dropout_050 | native | 0.10 | 0.36218 | [-0.54, 1.23] | no clear difference |
| pointpillars | dropout_050 | native | 0.15 | -0.04928 | [-0.61, 0.49] | no clear difference |
| pointpillars | dropout_050 | native | 0.20 | -0.29566 | [-0.59, -0.04] | proposed better |
| pointpillars | dropout_050 | native | 0.111 (=correct fraction) | -0.33333 | [-0.99, 0.88] | no clear difference |
| pointpillars | dropout_050 | lmd_lite | 0.05 | -0.29566 | [-1.51, 1.05] | no clear difference |
| pointpillars | dropout_050 | lmd_lite | 0.10 | -1.25656 | [-1.81, -0.03] | proposed better |
| pointpillars | dropout_050 | lmd_lite | 0.15 | -0.42624 | [-0.83, 0.05] | no clear difference |
| pointpillars | dropout_050 | lmd_lite | 0.20 | -0.07392 | [-0.34, 0.19] | no clear difference |
| pointpillars | dropout_050 | lmd_lite | 0.111 (=correct fraction) | -0.79995 | [-1.28, -0.08] | proposed better |
| pointpillars | dropout_075 | native | 0.05 | -0.15491 | [-1.43, 1.08] | no clear difference |
| pointpillars | dropout_075 | native | 0.10 | -0.30207 | [-1.27, 0.58] | no clear difference |
| pointpillars | dropout_075 | native | 0.15 | -0.25818 | [-0.82, 0.28] | no clear difference |
| pointpillars | dropout_075 | native | 0.20 | -0.23236 | [-0.63, 0.00] | no clear difference |
| pointpillars | dropout_075 | native | 0.121 (=correct fraction) | -0.12845 | [-1.30, 0.45] | no clear difference |
| pointpillars | dropout_075 | lmd_lite | 0.05 | -0.61963 | [-1.68, 0.46] | no clear difference |
| pointpillars | dropout_075 | lmd_lite | 0.10 | -0.68933 | [-1.40, 0.31] | no clear difference |
| pointpillars | dropout_075 | lmd_lite | 0.15 | -0.34338 | [-0.85, 0.00] | no clear difference |
| pointpillars | dropout_075 | lmd_lite | 0.20 | 0.03873 | [-0.16, 0.27] | no clear difference |
| pointpillars | dropout_075 | lmd_lite | 0.121 (=correct fraction) | -0.06436 | [-1.20, 0.19] | no clear difference |
| pointpillars | lines_16 | native | 0.05 | 4.54422 | [2.24, 6.33] | proposed worse |
| pointpillars | lines_16 | native | 0.10 | 2.29937 | [0.81, 3.72] | proposed worse |
| pointpillars | lines_16 | native | 0.15 | 1.33297 | [0.53, 2.35] | proposed worse |
| pointpillars | lines_16 | native | 0.20 | 0.63619 | [0.18, 1.01] | proposed worse |
| pointpillars | lines_16 | native | 0.096 (=correct fraction) | 2.36742 | [0.99, 3.92] | proposed worse |
| pointpillars | lines_16 | lmd_lite | 0.05 | 3.99891 | [1.60, 5.45] | proposed worse |
| pointpillars | lines_16 | lmd_lite | 0.10 | 0.99973 | [-0.26, 2.38] | no clear difference |
| pointpillars | lines_16 | lmd_lite | 0.15 | 1.03002 | [0.24, 1.74] | proposed worse |
| pointpillars | lines_16 | lmd_lite | 0.20 | 0.40898 | [0.05, 0.80] | proposed worse |
| pointpillars | lines_16 | lmd_lite | 0.096 (=correct fraction) | 1.42045 | [0.09, 2.96] | proposed worse |
| pointpillars | lines_32 | native | 0.05 | 0.58828 | [-0.74, 1.75] | no clear difference |
| pointpillars | lines_32 | native | 0.10 | 0.07353 | [-0.72, 1.26] | no clear difference |
| pointpillars | lines_32 | native | 0.15 | -0.29414 | [-1.00, 0.34] | no clear difference |
| pointpillars | lines_32 | native | 0.20 | -0.29414 | [-0.61, -0.07] | proposed better |
| pointpillars | lines_32 | native | 0.108 (=correct fraction) | 0.00000 | [-1.03, 0.80] | no clear difference |
| pointpillars | lines_32 | lmd_lite | 0.05 | 0.29414 | [-0.89, 1.35] | no clear difference |
| pointpillars | lines_32 | lmd_lite | 0.10 | -1.47070 | [-2.23, -0.34] | proposed better |
| pointpillars | lines_32 | lmd_lite | 0.15 | -0.24512 | [-0.65, 0.14] | no clear difference |
| pointpillars | lines_32 | lmd_lite | 0.20 | -0.04412 | [-0.22, 0.07] | no clear difference |
| pointpillars | lines_32 | lmd_lite | 0.108 (=correct fraction) | -0.74944 | [-1.56, -0.12] | proposed better |

The 0.10 score-floor sensitivity rows are in `low_coverage_intervals.csv`.
