# Relative Point Support under Sparse LiDAR — voxelnext

**KITTI final-test results using the registered frozen detector and monitor.**

## Run status

KITTI final-test results using the registered frozen detector and monitor.

Registered success criterion was not met

## Protocol

VoxelNeXt is the primary detector; PointPillars is the historical comparison. All conditions of a frame share a partition. Models are frozen after clean calibration. The primary endpoint uses score >= 0.05, simulated 32-line inputs, and 80% matched coverage. The paired frame bootstrap recomputes the coverage cut in each resample. Negative delta means relative support improved ranking. Both upper confidence bounds must be below zero.

## Primary endpoint and sensitivity

Differences are proportions; multiply by 100 for percentage points. Synthetic confidence intervals have no scientific interpretation.

| detector | baseline | score_min | condition | delta | delta_percentage_points | ci95_lower | ci95_upper | ci95_percentage_points | n_resamples | valid_resamples | seed | success |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| voxelnext | native | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 623154452 | False |
| voxelnext | lmd_lite | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 623154452 | False |
| voxelnext | native | 0.10000 | lines_32 | 0.00028 | 0.02815 | 0.00000 | 0.00086 | [np.float64(0.0), np.float64(0.08642943466624475)] | 1000 | 1000 | 3517302175 | False |
| voxelnext | lmd_lite | 0.10000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 3517302175 | False |

## Main clean-to-sparse results

Risk and calibration values are proportions. Recall is candidate-label recall at the listed native-score floor; ignored candidates are excluded from the risk denominator. AURC averages risk at every integer acceptance count and tie-averages score plateaus.

| condition | method | count | error_prevalence | risk60 | risk80 | risk90 | aurc | error_auroc | error_auprc | ece15 | brier | nll | recall | false_negatives | native_ap3d_easy_r40 | native_ap3d_moderate_r40 | native_ap3d_hard_r40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | native | 9791 | 0.83311 | 0.72202 | 0.79152 | 0.81457 | 0.54814 | 0.98607 | 0.99721 | 0.10821 | 0.05489 | 0.20705 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | temperature | 9791 | 0.83311 | 0.72202 | 0.79152 | 0.81457 | 0.54814 | 0.98607 | 0.99721 | 0.07208 | 0.05435 | 0.18087 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | platt | 9791 | 0.83311 | 0.72202 | 0.79152 | 0.81457 | 0.54814 | 0.98607 | 0.99721 | 0.00792 | 0.03350 | 0.11122 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | isotonic | 9791 | 0.83311 | 0.72211 | 0.79148 | 0.81461 | 0.54836 | 0.98573 | 0.99677 | 0.01111 | 0.03405 | 0.11413 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | confidence_range | 9791 | 0.83311 | 0.72202 | 0.79139 | 0.81457 | 0.54782 | 0.98615 | 0.99723 | 0.00920 | 0.03360 | 0.11146 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | lmd_lite | 9791 | 0.83311 | 0.72185 | 0.79139 | 0.81457 | 0.54600 | 0.98838 | 0.99776 | 0.00638 | 0.03110 | 0.10262 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| clean | proposed | 9791 | 0.83311 | 0.72185 | 0.79139 | 0.81457 | 0.54493 | 0.98956 | 0.99799 | 0.00685 | 0.02960 | 0.09699 | 0.81782 | 364 | 85.40879 | 74.61862 | 72.61395 |
| dropout_025 | native | 9117 | 0.85927 | 0.76564 | 0.82423 | 0.84376 | 0.60108 | 0.98119 | 0.99674 | 0.10281 | 0.05279 | 0.20404 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | temperature | 9117 | 0.85927 | 0.76564 | 0.82423 | 0.84376 | 0.60108 | 0.98119 | 0.99674 | 0.05877 | 0.04903 | 0.16142 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | platt | 9117 | 0.85927 | 0.76564 | 0.82423 | 0.84376 | 0.60108 | 0.98119 | 0.99674 | 0.02886 | 0.03991 | 0.13469 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | isotonic | 9117 | 0.85927 | 0.76573 | 0.82420 | 0.84368 | 0.60134 | 0.98093 | 0.99636 | 0.02918 | 0.04061 | 0.13697 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | confidence_range | 9117 | 0.85927 | 0.76564 | 0.82423 | 0.84376 | 0.60089 | 0.98114 | 0.99666 | 0.02385 | 0.03839 | 0.12942 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | lmd_lite | 9117 | 0.85927 | 0.76564 | 0.82409 | 0.84364 | 0.59996 | 0.98166 | 0.99696 | 0.10547 | 0.09061 | 0.31740 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_025 | proposed | 9117 | 0.85927 | 0.76564 | 0.82409 | 0.84364 | 0.60933 | 0.97372 | 0.99568 | 0.12654 | 0.11934 | 0.47055 | 0.64214 | 715 | 76.35856 | 56.17142 | 51.52173 |
| dropout_050 | native | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55496 | 0.98425 | 0.99700 | 0.10625 | 0.05606 | 0.21059 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | temperature | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55496 | 0.98425 | 0.99700 | 0.07003 | 0.05491 | 0.17999 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | platt | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55496 | 0.98425 | 0.99700 | 0.01443 | 0.03711 | 0.12239 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | isotonic | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55523 | 0.98400 | 0.99661 | 0.01428 | 0.03749 | 0.12293 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | confidence_range | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55473 | 0.98426 | 0.99700 | 0.01362 | 0.03676 | 0.12140 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | lmd_lite | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55370 | 0.98481 | 0.99706 | 0.07109 | 0.05775 | 0.18682 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_050 | proposed | 9137 | 0.83583 | 0.72639 | 0.79479 | 0.81759 | 0.55442 | 0.98475 | 0.99707 | 0.08090 | 0.06607 | 0.20611 | 0.75075 | 498 | 82.52904 | 68.38830 | 64.99104 |
| dropout_075 | native | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54657 | 0.98555 | 0.99718 | 0.10431 | 0.05414 | 0.20574 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | temperature | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54657 | 0.98555 | 0.99718 | 0.06856 | 0.05292 | 0.17655 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | platt | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54657 | 0.98555 | 0.99718 | 0.01180 | 0.03479 | 0.11649 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | isotonic | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54676 | 0.98547 | 0.99684 | 0.01113 | 0.03493 | 0.11648 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | confidence_range | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54632 | 0.98556 | 0.99717 | 0.00967 | 0.03472 | 0.11597 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | lmd_lite | 9511 | 0.83167 | 0.71962 | 0.78959 | 0.81297 | 0.54486 | 0.98677 | 0.99740 | 0.03352 | 0.03786 | 0.12691 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| dropout_075 | proposed | 9511 | 0.83167 | 0.71945 | 0.78959 | 0.81297 | 0.54392 | 0.98784 | 0.99762 | 0.03276 | 0.03751 | 0.12190 | 0.80130 | 397 | 85.39812 | 72.61261 | 72.19841 |
| lines_16 | native | 9843 | 0.90186 | 0.83660 | 0.87732 | 0.89095 | 0.69669 | 0.97779 | 0.99753 | 0.09807 | 0.04781 | 0.19257 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | temperature | 9843 | 0.90186 | 0.83660 | 0.87732 | 0.89095 | 0.69669 | 0.97779 | 0.99753 | 0.04978 | 0.04175 | 0.14156 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | platt | 9843 | 0.90186 | 0.83660 | 0.87732 | 0.89095 | 0.69669 | 0.97779 | 0.99753 | 0.03148 | 0.03954 | 0.13196 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | isotonic | 9843 | 0.90186 | 0.83680 | 0.87746 | 0.89102 | 0.69722 | 0.97671 | 0.99689 | 0.03182 | 0.04003 | 0.13485 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | confidence_range | 9843 | 0.90186 | 0.83643 | 0.87732 | 0.89095 | 0.69656 | 0.97770 | 0.99751 | 0.02419 | 0.03715 | 0.12327 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | lmd_lite | 9843 | 0.90186 | 0.83643 | 0.87732 | 0.89095 | 0.69596 | 0.97882 | 0.99768 | 0.07700 | 0.07004 | 0.25888 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_16 | proposed | 9843 | 0.90186 | 0.83643 | 0.87732 | 0.89095 | 0.70669 | 0.96763 | 0.99639 | 0.09086 | 0.08798 | 0.39847 | 0.48348 | 1032 | 54.26154 | 38.31735 | 35.08934 |
| lines_32 | native | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59057 | 0.98436 | 0.99742 | 0.11190 | 0.05599 | 0.21237 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | temperature | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59057 | 0.98436 | 0.99742 | 0.07203 | 0.05344 | 0.17550 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | platt | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59057 | 0.98436 | 0.99742 | 0.01629 | 0.03556 | 0.11618 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | isotonic | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59082 | 0.98430 | 0.99710 | 0.01846 | 0.03582 | 0.11718 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | confidence_range | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59041 | 0.98438 | 0.99742 | 0.01284 | 0.03495 | 0.11445 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | lmd_lite | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.58940 | 0.98485 | 0.99748 | 0.06390 | 0.05374 | 0.17182 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |
| lines_32 | proposed | 9991 | 0.85457 | 0.75762 | 0.81821 | 0.83841 | 0.59036 | 0.98437 | 0.99740 | 0.07299 | 0.06180 | 0.19089 | 0.72723 | 545 | 80.81259 | 65.39055 | 61.61974 |

## Operational threshold transfer

Each threshold was chosen on clean calibration to retain at least 80%, including all boundary ties. The identical threshold was then used on each test condition. Official AP uses native detector scores, never monitor scores. Undefined or inapplicable AP is explicitly marked, not imputed.

| detector | regime | condition | score_min | method | eligible_gt | recall | false_negatives | ignored_count | master_candidate_count | data_kind | native_ap3d_easy_r40 | native_ap3d_moderate_r40 | native_ap3d_hard_r40 | threshold | accepted_count | coverage | accepted_risk | accepted_recall | rematched_object_recall | ap_status | ap3d_easy_r40 | ap3d_moderate_r40 | ap3d_hard_r40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| voxelnext | clean | clean | 0.05000 | native | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.05624 | 7792 | 0.79583 | 0.79043 | 0.81732 | 0.81732 | official_openpcdet | 85.40879 | 74.86556 | 72.89349 |
| voxelnext | clean | clean | 0.05000 | temperature | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00593 | 7792 | 0.79583 | 0.79043 | 0.81732 | 0.81732 | official_openpcdet | 85.40879 | 74.86556 | 72.89349 |
| voxelnext | clean | clean | 0.05000 | platt | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00006 | 7792 | 0.79583 | 0.79043 | 0.81732 | 0.81732 | official_openpcdet | 85.40879 | 74.86556 | 72.89349 |
| voxelnext | clean | clean | 0.05000 | isotonic | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00000 | 9791 | 1.00000 | 0.83311 | 0.81782 | 0.81782 | official_openpcdet | 85.40879 | 74.61862 | 72.61395 |
| voxelnext | clean | clean | 0.05000 | confidence_range | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00036 | 7745 | 0.79103 | 0.78903 | 0.81782 | 0.81782 | official_openpcdet | 85.40879 | 74.66949 | 72.67291 |
| voxelnext | clean | clean | 0.05000 | lmd_lite | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00005 | 7806 | 0.79726 | 0.79067 | 0.81782 | 0.81782 | official_openpcdet | 85.46083 | 74.70269 | 72.71099 |
| voxelnext | clean | clean | 0.05000 | proposed | 1998 | 0.81782 | 364 | 6491 | 73784 | KITTI | 85.40879 | 74.61862 | 72.61395 | 0.00000 | 7790 | 0.79563 | 0.79024 | 0.81782 | 0.81782 | official_openpcdet | 85.48802 | 74.71058 | 72.71972 |
| voxelnext | clean | dropout_025 | 0.05000 | native | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.05624 | 7392 | 0.81079 | 0.82657 | 0.64164 | 0.64164 | official_openpcdet | 76.35856 | 56.49011 | 51.67512 |
| voxelnext | clean | dropout_025 | 0.05000 | temperature | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00593 | 7392 | 0.81079 | 0.82657 | 0.64164 | 0.64164 | official_openpcdet | 76.35856 | 56.49011 | 51.67512 |
| voxelnext | clean | dropout_025 | 0.05000 | platt | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00006 | 7392 | 0.81079 | 0.82657 | 0.64164 | 0.64164 | official_openpcdet | 76.35856 | 56.49011 | 51.67512 |
| voxelnext | clean | dropout_025 | 0.05000 | isotonic | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00000 | 9117 | 1.00000 | 0.85927 | 0.64214 | 0.64214 | official_openpcdet | 76.35856 | 56.17142 | 51.52173 |
| voxelnext | clean | dropout_025 | 0.05000 | confidence_range | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00036 | 6607 | 0.72469 | 0.80596 | 0.64164 | 0.64164 | official_openpcdet | 76.35856 | 56.49011 | 51.68383 |
| voxelnext | clean | dropout_025 | 0.05000 | lmd_lite | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00005 | 3382 | 0.37096 | 0.62212 | 0.63964 | 0.63964 | official_openpcdet | 76.36071 | 56.84219 | 52.25355 |
| voxelnext | clean | dropout_025 | 0.05000 | proposed | 1998 | 0.64214 | 715 | 7046 | 69814 | KITTI | 76.35856 | 56.17142 | 51.52173 | 0.00000 | 6406 | 0.70264 | 0.79972 | 0.64214 | 0.64214 | official_openpcdet | 76.38143 | 56.31774 | 51.69073 |
| voxelnext | clean | dropout_050 | 0.05000 | native | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.05624 | 7284 | 0.79720 | 0.79407 | 0.75075 | 0.75075 | official_openpcdet | 82.52904 | 68.38830 | 64.99104 |
| voxelnext | clean | dropout_050 | 0.05000 | temperature | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00593 | 7284 | 0.79720 | 0.79407 | 0.75075 | 0.75075 | official_openpcdet | 82.52904 | 68.38830 | 64.99104 |
| voxelnext | clean | dropout_050 | 0.05000 | platt | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00006 | 7284 | 0.79720 | 0.79407 | 0.75075 | 0.75075 | official_openpcdet | 82.52904 | 68.38830 | 64.99104 |
| voxelnext | clean | dropout_050 | 0.05000 | isotonic | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00000 | 9137 | 1.00000 | 0.83583 | 0.75075 | 0.75075 | official_openpcdet | 82.52904 | 68.38830 | 64.99104 |
| voxelnext | clean | dropout_050 | 0.05000 | confidence_range | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00036 | 7069 | 0.77367 | 0.78781 | 0.75075 | 0.75075 | official_openpcdet | 82.52904 | 68.38830 | 64.99104 |
| voxelnext | clean | dropout_050 | 0.05000 | lmd_lite | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00005 | 5071 | 0.55500 | 0.70440 | 0.75025 | 0.75025 | official_openpcdet | 82.53112 | 67.42909 | 65.07595 |
| voxelnext | clean | dropout_050 | 0.05000 | proposed | 1998 | 0.75075 | 498 | 6780 | 72190 | KITTI | 82.52904 | 68.38830 | 64.99104 | 0.00000 | 6790 | 0.74313 | 0.77909 | 0.75075 | 0.75075 | official_openpcdet | 82.54058 | 68.45558 | 65.03236 |
| voxelnext | clean | dropout_075 | 0.05000 | native | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.05624 | 7567 | 0.79561 | 0.78842 | 0.80130 | 0.80130 | official_openpcdet | 85.39812 | 72.61261 | 72.19841 |
| voxelnext | clean | dropout_075 | 0.05000 | temperature | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00593 | 7567 | 0.79561 | 0.78842 | 0.80130 | 0.80130 | official_openpcdet | 85.39812 | 72.61261 | 72.19841 |
| voxelnext | clean | dropout_075 | 0.05000 | platt | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00006 | 7567 | 0.79561 | 0.78842 | 0.80130 | 0.80130 | official_openpcdet | 85.39812 | 72.61261 | 72.19841 |
| voxelnext | clean | dropout_075 | 0.05000 | isotonic | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00000 | 9511 | 1.00000 | 0.83167 | 0.80130 | 0.80130 | official_openpcdet | 85.39812 | 72.61261 | 72.19841 |
| voxelnext | clean | dropout_075 | 0.05000 | confidence_range | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00036 | 7442 | 0.78246 | 0.78487 | 0.80130 | 0.80130 | official_openpcdet | 85.39812 | 72.61261 | 72.19841 |
| voxelnext | clean | dropout_075 | 0.05000 | lmd_lite | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00005 | 6534 | 0.68699 | 0.75497 | 0.80130 | 0.80130 | official_openpcdet | 85.40670 | 72.63305 | 72.22001 |
| voxelnext | clean | dropout_075 | 0.05000 | proposed | 1998 | 0.80130 | 397 | 6519 | 73184 | KITTI | 85.39812 | 72.61261 | 72.19841 | 0.00000 | 7315 | 0.76911 | 0.78113 | 0.80130 | 0.80130 | official_openpcdet | 85.42127 | 72.64201 | 72.23301 |
| voxelnext | clean | lines_16 | 0.05000 | native | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.05624 | 7919 | 0.80453 | 0.87801 | 0.48348 | 0.48348 | official_openpcdet | 54.26154 | 38.31735 | 35.08934 |
| voxelnext | clean | lines_16 | 0.05000 | temperature | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00593 | 7919 | 0.80453 | 0.87801 | 0.48348 | 0.48348 | official_openpcdet | 54.26154 | 38.31735 | 35.08934 |
| voxelnext | clean | lines_16 | 0.05000 | platt | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00006 | 7919 | 0.80453 | 0.87801 | 0.48348 | 0.48348 | official_openpcdet | 54.26154 | 38.31735 | 35.08934 |
| voxelnext | clean | lines_16 | 0.05000 | isotonic | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00000 | 9843 | 1.00000 | 0.90186 | 0.48348 | 0.48348 | official_openpcdet | 54.26154 | 38.31735 | 35.08934 |
| voxelnext | clean | lines_16 | 0.05000 | confidence_range | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00036 | 7586 | 0.77070 | 0.87266 | 0.48348 | 0.48348 | official_openpcdet | 54.26154 | 38.31735 | 35.08934 |
| voxelnext | clean | lines_16 | 0.05000 | lmd_lite | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00005 | 3469 | 0.35243 | 0.72211 | 0.48248 | 0.48248 | official_openpcdet | 54.53421 | 38.63844 | 35.44815 |
| voxelnext | clean | lines_16 | 0.05000 | proposed | 1998 | 0.48348 | 1032 | 5353 | 69039 | KITTI | 54.26154 | 38.31735 | 35.08934 | 0.00000 | 5915 | 0.60093 | 0.83669 | 0.48348 | 0.48348 | official_openpcdet | 54.45647 | 38.45214 | 35.22904 |
| voxelnext | clean | lines_32 | 0.05000 | native | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.05624 | 8170 | 0.81774 | 0.82215 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.39055 | 61.61974 |
| voxelnext | clean | lines_32 | 0.05000 | temperature | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00593 | 8170 | 0.81774 | 0.82215 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.39055 | 61.61974 |
| voxelnext | clean | lines_32 | 0.05000 | platt | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00006 | 8170 | 0.81774 | 0.82215 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.39055 | 61.61974 |
| voxelnext | clean | lines_32 | 0.05000 | isotonic | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00000 | 9991 | 1.00000 | 0.85457 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.39055 | 61.61974 |
| voxelnext | clean | lines_32 | 0.05000 | confidence_range | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00036 | 7463 | 0.74697 | 0.80531 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.39055 | 61.61974 |
| voxelnext | clean | lines_32 | 0.05000 | lmd_lite | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00005 | 5416 | 0.54209 | 0.73172 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.41501 | 61.86781 |
| voxelnext | clean | lines_32 | 0.05000 | proposed | 1998 | 0.72723 | 545 | 6487 | 72855 | KITTI | 80.81259 | 65.39055 | 61.61974 | 0.00000 | 7315 | 0.73216 | 0.80137 | 0.72723 | 0.72723 | official_openpcdet | 80.81259 | 65.42742 | 61.67417 |

## Required ablations

All ablations and all four training regimes are saved in ablation_results.csv and training_regimes.csv. The corruption-aware regime includes all six training conditions; cross-corruption training uses only the source corruption family. Every regime uses clean-only expected support and clean calibration. Primary transfer comparisons remain the registered clean regime.

| method | risk80 | aurc | brier |
| --- | --- | --- | --- |
| native | 0.81821 | 0.59057 | 0.05599 |
| temperature | 0.81821 | 0.59057 | 0.05344 |
| platt | 0.81821 | 0.59057 | 0.03556 |
| isotonic | 0.81821 | 0.59082 | 0.03582 |
| confidence_range | 0.81821 | 0.59041 | 0.03495 |
| lmd_lite | 0.81821 | 0.58940 | 0.05374 |
| proposed | 0.81821 | 0.59036 | 0.06180 |
| raw_count | 0.81821 | 0.58937 | 0.05411 |
| density_only | 0.81821 | 0.59054 | 0.04836 |
| relative_only | 0.81821 | 0.58955 | 0.05162 |
| support_ratio | 0.81821 | 0.58984 | 0.05596 |
| standardized_residual | 0.81821 | 0.58982 | 0.05952 |
| no_interactions | 0.81821 | 0.58941 | 0.05854 |
| no_global | 0.81821 | 0.59044 | 0.04319 |
| lmd_no_global | 0.81821 | 0.58952 | 0.03609 |

## Confidence and support diagnostics

Compare confidence versus relative support and the correct-candidate residual distribution across conditions. A shift in correct-candidate residuals diagnoses expected-support transfer failure. If LMD-lite matches the proposed monitor, ordinary post-NMS features may already explain the useful support information; this alone does not prove a causal explanation.

| condition | correct | count | mean_score | mean_log_points | mean_relative_support | score_support_spearman |
| --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 8157 | 0.15227 | 2.91783 | -1.97862 | 0.30870 |
| clean | 1 | 1634 | 0.84995 | 5.40927 | 0.02952 | 0.17518 |
| dropout_025 | 0 | 7834 | 0.14613 | 1.61849 | -2.62183 | 0.43066 |
| dropout_025 | 1 | 1283 | 0.78371 | 4.31533 | -1.34140 | 0.19809 |
| dropout_050 | 0 | 7637 | 0.15318 | 2.31500 | -2.37400 | 0.37408 |
| dropout_050 | 1 | 1500 | 0.82780 | 4.83440 | -0.65074 | 0.16611 |
| dropout_075 | 0 | 7910 | 0.15057 | 2.68509 | -2.14997 | 0.31970 |
| dropout_075 | 1 | 1601 | 0.84069 | 5.14393 | -0.26215 | 0.19510 |
| lines_16 | 0 | 8877 | 0.13753 | 1.80974 | -3.06714 | 0.43253 |
| lines_16 | 1 | 966 | 0.72943 | 4.58572 | -1.37919 | 0.19795 |
| lines_32 | 0 | 8538 | 0.15581 | 1.96453 | -2.32408 | 0.46113 |
| lines_32 | 1 | 1453 | 0.81701 | 4.88498 | -0.63856 | 0.11466 |

## Corruption validation

Line reduction is simulated elevation-center selection, not physical laser-ring removal. These aggregate checks include all collected frames, while the centers were fitted exclusively on monitor-training clouds.

| condition | mean_retained_fraction | min_retained_fraction | max_retained_fraction | frames |
| --- | --- | --- | --- | --- |
| clean | 1.00000 | 1.00000 | 1.00000 | 3769 |
| dropout_025 | 0.25001 | 0.24529 | 0.25510 | 3769 |
| dropout_050 | 0.49997 | 0.49509 | 0.50508 | 3769 |
| dropout_075 | 0.74996 | 0.74596 | 0.75466 | 3769 |
| lines_16 | 0.24734 | 0.22541 | 0.27033 | 3769 |
| lines_32 | 0.50110 | 0.48259 | 0.51378 | 3769 |

## Limitations and interpretation

The monitor ranks emitted boxes and cannot recover objects the detector misses. Report detector recall/false negatives alongside selective risk. Simulated resolution shift does not establish real-sensor robustness or a safety guarantee. Frame-random splits follow the proposal and can retain temporal correlation between neighboring KITTI frames. Do not compare these LMD-lite results to full LidarMetaDetect. A negative registered result is valid. The separate per-detector tests do not automatically establish a cross-backbone claim.

![risk_coverage](figures/risk_coverage.png)

![calibration_and_decoupling](figures/calibration_and_decoupling.png)

![corruption_validation](figures/corruption_validation.png)
