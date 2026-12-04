# EXPLORATORY shift-aware anchoring check (not the registered endpoint)

Defined after the locked test was opened, at the course instructor's suggestion. Fitting uses only monitor-training and clean calibration frames; test frames are scored once. Score >= 0.05, non-ignored candidates. No multiplicity correction.

## Mean relative support of correct and incorrect boxes

| detector | anchor | condition | correct_mean_residual | incorrect_mean_residual |
| --- | --- | --- | --- | --- |
| voxelnext | clean_anchor | clean | 0.02952 | -1.97862 |
| voxelnext | clean_anchor | dropout_025 | -1.34140 | -2.62183 |
| voxelnext | clean_anchor | dropout_050 | -0.65074 | -2.37400 |
| voxelnext | clean_anchor | dropout_075 | -0.26215 | -2.14997 |
| voxelnext | clean_anchor | lines_16 | -1.37919 | -3.06714 |
| voxelnext | clean_anchor | lines_32 | -0.63856 | -2.32408 |
| voxelnext | mixed_anchor | clean | 0.04897 | -1.91337 |
| voxelnext | mixed_anchor | dropout_025 | 0.03157 | -1.42261 |
| voxelnext | mixed_anchor | dropout_050 | 0.01487 | -1.77093 |
| voxelnext | mixed_anchor | dropout_075 | -0.00148 | -1.89896 |
| voxelnext | mixed_anchor | lines_16 | 0.01028 | -1.78464 |
| voxelnext | mixed_anchor | lines_32 | 0.01686 | -1.75763 |
| pointpillars | clean_anchor | clean | 0.03014 | -1.67025 |
| pointpillars | clean_anchor | dropout_025 | -1.34849 | -2.51130 |
| pointpillars | clean_anchor | dropout_050 | -0.65827 | -2.05353 |
| pointpillars | clean_anchor | dropout_075 | -0.26175 | -1.84476 |
| pointpillars | clean_anchor | lines_16 | -1.41352 | -2.55257 |
| pointpillars | clean_anchor | lines_32 | -0.64095 | -2.14269 |
| pointpillars | mixed_anchor | clean | 0.07610 | -1.58069 |
| pointpillars | mixed_anchor | dropout_025 | 0.03805 | -1.26680 |
| pointpillars | mixed_anchor | dropout_050 | 0.00470 | -1.45300 |
| pointpillars | mixed_anchor | dropout_075 | -0.00600 | -1.58816 |
| pointpillars | mixed_anchor | lines_16 | 0.00451 | -1.26724 |
| pointpillars | mixed_anchor | lines_32 | 0.02611 | -1.52984 |

## AURC by method (lower is better)

| detector | condition | clean_anchor | lmd_lite (registered) | mixed_anchor | mixed_anchor_mixed | native | proposed (registered) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pointpillars | clean | 0.61700 | 0.61765 | 0.61716 | 0.61782 | 0.61793 | 0.61700 |
| pointpillars | dropout_025 | 0.71583 | 0.71558 | 0.71632 | 0.71362 | 0.71406 | 0.71583 |
| pointpillars | dropout_050 | 0.65716 | 0.65794 | 0.65739 | 0.65675 | 0.65722 | 0.65716 |
| pointpillars | dropout_075 | 0.63590 | 0.63647 | 0.63600 | 0.63577 | 0.63619 | 0.63590 |
| pointpillars | lines_16 | 0.70586 | 0.70191 | 0.70336 | 0.69999 | 0.70106 | 0.70586 |
| pointpillars | lines_32 | 0.66477 | 0.66534 | 0.66492 | 0.66400 | 0.66465 | 0.66477 |
| voxelnext | clean | 0.54493 | 0.54600 | 0.54507 | 0.54688 | 0.54814 | 0.54493 |
| voxelnext | dropout_025 | 0.60933 | 0.59996 | 0.60135 | 0.59921 | 0.60108 | 0.60933 |
| voxelnext | dropout_050 | 0.55442 | 0.55370 | 0.55331 | 0.55304 | 0.55496 | 0.55442 |
| voxelnext | dropout_075 | 0.54392 | 0.54486 | 0.54374 | 0.54492 | 0.54657 | 0.54392 |
| voxelnext | lines_16 | 0.70669 | 0.69596 | 0.69797 | 0.69501 | 0.69669 | 0.70669 |
| voxelnext | lines_32 | 0.59036 | 0.58940 | 0.58878 | 0.58866 | 0.59057 | 0.59036 |

## Risk at coverage = share of correct boxes, minus native (pp; negative favours the method)

| detector | condition | method | delta_pp | ci95_pp |
| --- | --- | --- | --- | --- |
| voxelnext | clean | proposed (registered) | -1.65239 | [-2.84, -0.79] |
| voxelnext | clean | clean_anchor | -1.65239 | [-2.78, -0.78] |
| voxelnext | clean | mixed_anchor | -1.52999 | [-2.66, -0.79] |
| voxelnext | clean | mixed_anchor_mixed | -1.77479 | [-2.46, -0.97] |
| voxelnext | dropout_025 | proposed (registered) | 3.81917 | [2.23, 5.65] |
| voxelnext | dropout_025 | clean_anchor | 3.81917 | [2.23, 5.68] |
| voxelnext | dropout_025 | mixed_anchor | 1.63679 | [0.38, 2.68] |
| voxelnext | dropout_025 | mixed_anchor_mixed | -0.38971 | [-1.36, 0.72] |
| voxelnext | dropout_050 | proposed (registered) | 0.33333 | [-0.67, 1.42] |
| voxelnext | dropout_050 | clean_anchor | 0.33333 | [-0.71, 1.37] |
| voxelnext | dropout_050 | mixed_anchor | -0.33333 | [-1.07, 0.87] |
| voxelnext | dropout_050 | mixed_anchor_mixed | -1.33333 | [-2.02, -0.33] |
| voxelnext | dropout_075 | proposed (registered) | -0.81199 | [-1.70, 0.04] |
| voxelnext | dropout_075 | clean_anchor | -0.81199 | [-1.74, 0.01] |
| voxelnext | dropout_075 | mixed_anchor | -0.68707 | [-1.49, 0.09] |
| voxelnext | dropout_075 | mixed_anchor_mixed | -1.18676 | [-2.00, -0.43] |
| voxelnext | lines_16 | proposed (registered) | 6.00414 | [3.47, 7.62] |
| voxelnext | lines_16 | clean_anchor | 6.00414 | [3.61, 7.72] |
| voxelnext | lines_16 | mixed_anchor | 1.55280 | [-0.51, 2.84] |
| voxelnext | lines_16 | mixed_anchor_mixed | -0.51760 | [-2.45, 0.20] |
| voxelnext | lines_32 | proposed (registered) | -0.34412 | [-1.07, 1.57] |
| voxelnext | lines_32 | clean_anchor | -0.34412 | [-1.16, 1.63] |
| voxelnext | lines_32 | mixed_anchor | -0.68823 | [-1.43, 0.58] |
| voxelnext | lines_32 | mixed_anchor_mixed | -1.16999 | [-2.08, -0.37] |
| pointpillars | clean | proposed (registered) | -0.80695 | [-1.52, -0.00] |
| pointpillars | clean | clean_anchor | -0.80695 | [-1.52, -0.03] |
| pointpillars | clean | mixed_anchor | -0.74488 | [-1.42, 0.12] |
| pointpillars | clean | mixed_anchor_mixed | -0.49659 | [-1.27, 0.02] |
| pointpillars | dropout_025 | proposed (registered) | 1.42180 | [0.16, 2.49] |
| pointpillars | dropout_025 | clean_anchor | 1.42180 | [0.21, 2.54] |
| pointpillars | dropout_025 | mixed_anchor | 1.18483 | [0.31, 2.69] |
| pointpillars | dropout_025 | mixed_anchor_mixed | -0.39494 | [-1.14, 0.54] |
| pointpillars | dropout_050 | proposed (registered) | -0.33333 | [-1.00, 0.90] |
| pointpillars | dropout_050 | clean_anchor | -0.33333 | [-0.99, 0.87] |
| pointpillars | dropout_050 | mixed_anchor | 0.20000 | [-0.47, 1.26] |
| pointpillars | dropout_050 | mixed_anchor_mixed | -0.53333 | [-1.04, 0.47] |
| pointpillars | dropout_075 | proposed (registered) | -0.12845 | [-1.38, 0.39] |
| pointpillars | dropout_075 | clean_anchor | -0.12845 | [-1.38, 0.39] |
| pointpillars | dropout_075 | mixed_anchor | 0.00000 | [-0.91, 0.71] |
| pointpillars | dropout_075 | mixed_anchor_mixed | -0.38536 | [-1.45, 0.23] |
| pointpillars | lines_16 | proposed (registered) | 2.36742 | [0.86, 3.89] |
| pointpillars | lines_16 | clean_anchor | 2.36742 | [0.88, 3.97] |
| pointpillars | lines_16 | mixed_anchor | 0.85227 | [-0.28, 2.56] |
| pointpillars | lines_16 | mixed_anchor_mixed | -0.56818 | [-1.85, 0.16] |
| pointpillars | lines_32 | proposed (registered) | 0.00000 | [-1.00, 0.73] |
| pointpillars | lines_32 | clean_anchor | 0.00000 | [-0.97, 0.83] |
| pointpillars | lines_32 | mixed_anchor | 0.27267 | [-0.54, 1.39] |
| pointpillars | lines_32 | mixed_anchor_mixed | -0.54533 | [-1.26, 0.09] |

## Fitted variants

| detector | variant | expectation_inputs | expectation_fit_boxes | monitor_train_conditions | monitor_train_boxes | C |
| --- | --- | --- | --- | --- | --- | --- |
| voxelnext | clean_anchor | range+length+width+height+volume+yaw | 3185 | clean | 87002 | 10.00000 |
| voxelnext | mixed_anchor | range+length+width+height+volume+yaw+frame_support_ratio | 16731 | clean | 87002 | 10.00000 |
| voxelnext | mixed_anchor_mixed | range+length+width+height+volume+yaw+frame_support_ratio | 16731 | clean+dropout_025+dropout_050+dropout_075+lines_16+lines_32 | 524572 | 10.00000 |
| pointpillars | clean_anchor | range+length+width+height+volume+yaw | 3152 | clean | 145794 | 10.00000 |
| pointpillars | mixed_anchor | range+length+width+height+volume+yaw+frame_support_ratio | 16740 | clean | 145794 | 10.00000 |
| pointpillars | mixed_anchor_mixed | range+length+width+height+volume+yaw+frame_support_ratio | 16740 | clean+dropout_025+dropout_050+dropout_075+lines_16+lines_32 | 844601 | 0.10000 |
