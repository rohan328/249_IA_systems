# Relative Point Support under Sparse LiDAR — pointpillars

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
| pointpillars | native | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 2414814537 | False |
| pointpillars | lmd_lite | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 2414814537 | False |
| pointpillars | native | 0.10000 | lines_32 | 0.00000 | 0.00000 | -0.00042 | 0.00000 | [np.float64(-0.04172351634538385), np.float64(0.0)] | 1000 | 1000 | 3956949639 | False |
| pointpillars | lmd_lite | 0.10000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 3956949639 | False |

## Main clean-to-sparse results

Risk and calibration values are proportions. Recall is candidate-label recall at the listed native-score floor; ignored candidates are excluded from the risk denominator. AURC averages risk at every integer acceptance count and tie-averages score plateaus.

| condition | method | count | error_prevalence | risk60 | risk80 | risk90 | aurc | error_auroc | error_auprc | ece15 | brier | nll | recall | false_negatives | native_ap3d_easy_r40 | native_ap3d_moderate_r40 | native_ap3d_hard_r40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | native | 12479 | 0.87090 | 0.78497 | 0.83873 | 0.85656 | 0.61793 | 0.98796 | 0.99814 | 0.12710 | 0.05694 | 0.21623 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | temperature | 12479 | 0.87090 | 0.78497 | 0.83873 | 0.85656 | 0.61793 | 0.98796 | 0.99814 | 0.08073 | 0.05551 | 0.19179 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | platt | 12479 | 0.87090 | 0.78497 | 0.83873 | 0.85656 | 0.61793 | 0.98796 | 0.99814 | 0.00605 | 0.02775 | 0.09260 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | isotonic | 12479 | 0.87090 | 0.78499 | 0.83868 | 0.85658 | 0.61813 | 0.98790 | 0.99790 | 0.00570 | 0.02780 | 0.09472 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | confidence_range | 12479 | 0.87090 | 0.78497 | 0.83873 | 0.85656 | 0.61794 | 0.98796 | 0.99814 | 0.00444 | 0.02762 | 0.09209 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | lmd_lite | 12479 | 0.87090 | 0.78484 | 0.83863 | 0.85656 | 0.61765 | 0.98931 | 0.99845 | 0.00656 | 0.02705 | 0.08872 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| clean | proposed | 12479 | 0.87090 | 0.78484 | 0.83863 | 0.85656 | 0.61700 | 0.98998 | 0.99855 | 0.00606 | 0.02628 | 0.08605 | 0.80631 | 387 | 83.56127 | 73.92427 | 71.35534 |
| dropout_025 | native | 14547 | 0.91297 | 0.85518 | 0.89139 | 0.90345 | 0.71406 | 0.98310 | 0.99792 | 0.11329 | 0.04594 | 0.18764 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | temperature | 14547 | 0.91297 | 0.85518 | 0.89139 | 0.90345 | 0.71406 | 0.98310 | 0.99792 | 0.05787 | 0.04091 | 0.13807 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | platt | 14547 | 0.91297 | 0.85518 | 0.89139 | 0.90345 | 0.71406 | 0.98310 | 0.99792 | 0.01814 | 0.02796 | 0.09578 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | isotonic | 14547 | 0.91297 | 0.85517 | 0.89130 | 0.90334 | 0.71436 | 0.98283 | 0.99788 | 0.01858 | 0.02826 | 0.09695 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | confidence_range | 14547 | 0.91297 | 0.85518 | 0.89139 | 0.90345 | 0.71404 | 0.98314 | 0.99803 | 0.02076 | 0.02884 | 0.09676 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | lmd_lite | 14547 | 0.91297 | 0.85518 | 0.89130 | 0.90330 | 0.71558 | 0.98150 | 0.99808 | 0.06196 | 0.05395 | 0.20077 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_025 | proposed | 14547 | 0.91297 | 0.85518 | 0.89121 | 0.90330 | 0.71583 | 0.98201 | 0.99819 | 0.06643 | 0.05920 | 0.21063 | 0.63363 | 732 | 73.15008 | 54.53878 | 49.58232 |
| dropout_050 | native | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65722 | 0.98717 | 0.99838 | 0.11730 | 0.05033 | 0.19908 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | temperature | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65722 | 0.98717 | 0.99838 | 0.06791 | 0.04683 | 0.15993 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | platt | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65722 | 0.98717 | 0.99838 | 0.01040 | 0.02741 | 0.09225 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | isotonic | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65749 | 0.98699 | 0.99812 | 0.01084 | 0.02779 | 0.09420 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | confidence_range | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65721 | 0.98720 | 0.99838 | 0.01297 | 0.02795 | 0.09278 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | lmd_lite | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65794 | 0.98688 | 0.99836 | 0.04657 | 0.04100 | 0.13568 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_050 | proposed | 13529 | 0.88913 | 0.81521 | 0.86141 | 0.87681 | 0.65716 | 0.98791 | 0.99850 | 0.04505 | 0.04011 | 0.12882 | 0.75075 | 498 | 80.32483 | 67.66030 | 63.61700 |
| dropout_075 | native | 12911 | 0.87941 | 0.79914 | 0.84926 | 0.86601 | 0.63619 | 0.98745 | 0.99826 | 0.12360 | 0.05447 | 0.20979 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | temperature | 12911 | 0.87941 | 0.79914 | 0.84926 | 0.86601 | 0.63619 | 0.98745 | 0.99826 | 0.07611 | 0.05231 | 0.18039 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | platt | 12911 | 0.87941 | 0.79914 | 0.84926 | 0.86601 | 0.63619 | 0.98745 | 0.99826 | 0.00601 | 0.02802 | 0.09265 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | isotonic | 12911 | 0.87941 | 0.79915 | 0.84931 | 0.86603 | 0.63665 | 0.98706 | 0.99794 | 0.00521 | 0.02822 | 0.09483 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | confidence_range | 12911 | 0.87941 | 0.79914 | 0.84926 | 0.86601 | 0.63620 | 0.98746 | 0.99826 | 0.00718 | 0.02814 | 0.09259 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | lmd_lite | 12911 | 0.87941 | 0.79927 | 0.84926 | 0.86601 | 0.63647 | 0.98751 | 0.99826 | 0.02094 | 0.03044 | 0.10036 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| dropout_075 | proposed | 12911 | 0.87941 | 0.79914 | 0.84926 | 0.86601 | 0.63590 | 0.98838 | 0.99840 | 0.01870 | 0.02954 | 0.09602 | 0.77928 | 441 | 80.83746 | 70.79857 | 68.29001 |
| lines_16 | native | 11003 | 0.90403 | 0.84065 | 0.88026 | 0.89346 | 0.70106 | 0.97428 | 0.99680 | 0.12002 | 0.05570 | 0.21540 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | temperature | 11003 | 0.90403 | 0.84065 | 0.88026 | 0.89346 | 0.70106 | 0.97428 | 0.99680 | 0.06810 | 0.05039 | 0.17016 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | platt | 11003 | 0.90403 | 0.84065 | 0.88026 | 0.89346 | 0.70106 | 0.97428 | 0.99680 | 0.02371 | 0.03619 | 0.12431 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | isotonic | 11003 | 0.90403 | 0.84074 | 0.88027 | 0.89347 | 0.70139 | 0.97367 | 0.99627 | 0.02486 | 0.03658 | 0.12660 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | confidence_range | 11003 | 0.90403 | 0.84065 | 0.88037 | 0.89346 | 0.70122 | 0.97414 | 0.99679 | 0.02734 | 0.03762 | 0.12638 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | lmd_lite | 11003 | 0.90403 | 0.84065 | 0.88015 | 0.89336 | 0.70191 | 0.97340 | 0.99688 | 0.07217 | 0.06518 | 0.24219 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_16 | proposed | 11003 | 0.90403 | 0.84035 | 0.88003 | 0.89336 | 0.70586 | 0.97039 | 0.99662 | 0.07909 | 0.07390 | 0.27522 | 0.52853 | 942 | 59.57589 | 42.21266 | 38.51850 |
| lines_32 | native | 13599 | 0.89212 | 0.82033 | 0.86516 | 0.88014 | 0.66465 | 0.98611 | 0.99828 | 0.11770 | 0.05107 | 0.20030 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | temperature | 13599 | 0.89212 | 0.82033 | 0.86516 | 0.88014 | 0.66465 | 0.98611 | 0.99828 | 0.06894 | 0.04808 | 0.16427 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | platt | 13599 | 0.89212 | 0.82033 | 0.86516 | 0.88014 | 0.66465 | 0.98611 | 0.99828 | 0.00890 | 0.02802 | 0.09370 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | isotonic | 13599 | 0.89212 | 0.82032 | 0.86520 | 0.88016 | 0.66493 | 0.98555 | 0.99789 | 0.01033 | 0.02818 | 0.09510 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | confidence_range | 13599 | 0.89212 | 0.82033 | 0.86516 | 0.88014 | 0.66464 | 0.98611 | 0.99828 | 0.01165 | 0.02845 | 0.09412 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | lmd_lite | 13599 | 0.89212 | 0.82021 | 0.86516 | 0.88014 | 0.66534 | 0.98591 | 0.99828 | 0.04359 | 0.03995 | 0.13208 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |
| lines_32 | proposed | 13599 | 0.89212 | 0.82021 | 0.86516 | 0.88014 | 0.66477 | 0.98693 | 0.99842 | 0.04286 | 0.03961 | 0.12701 | 0.73423 | 531 | 79.49958 | 65.45950 | 61.64084 |

## Operational threshold transfer

Each threshold was chosen on clean calibration to retain at least 80%, including all boundary ties. The identical threshold was then used on each test condition. Official AP uses native detector scores, never monitor scores. Undefined or inapplicable AP is explicitly marked, not imputed.

| detector | regime | condition | score_min | method | eligible_gt | recall | false_negatives | ignored_count | master_candidate_count | data_kind | native_ap3d_easy_r40 | native_ap3d_moderate_r40 | native_ap3d_hard_r40 | threshold | accepted_count | coverage | accepted_risk | accepted_recall | rematched_object_recall | ap_status | ap3d_easy_r40 | ap3d_moderate_r40 | ap3d_hard_r40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pointpillars | clean | clean | 0.05000 | native | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.05906 | 9991 | 0.80063 | 0.83885 | 0.80581 | 0.80581 | official_openpcdet | 83.56127 | 74.24177 | 71.72341 |
| pointpillars | clean | clean | 0.05000 | temperature | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00527 | 9991 | 0.80063 | 0.83885 | 0.80581 | 0.80581 | official_openpcdet | 83.56127 | 74.24177 | 71.72341 |
| pointpillars | clean | clean | 0.05000 | platt | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00012 | 9991 | 0.80063 | 0.83885 | 0.80581 | 0.80581 | official_openpcdet | 83.56127 | 74.24177 | 71.72341 |
| pointpillars | clean | clean | 0.05000 | isotonic | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00017 | 12479 | 1.00000 | 0.87090 | 0.80631 | 0.80631 | official_openpcdet | 83.56127 | 73.92427 | 71.35534 |
| pointpillars | clean | clean | 0.05000 | confidence_range | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00013 | 9971 | 0.79902 | 0.83853 | 0.80581 | 0.80581 | official_openpcdet | 83.56127 | 74.24177 | 71.72341 |
| pointpillars | clean | clean | 0.05000 | lmd_lite | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00006 | 9941 | 0.79662 | 0.83794 | 0.80631 | 0.80631 | official_openpcdet | 83.57342 | 73.98866 | 71.43219 |
| pointpillars | clean | clean | 0.05000 | proposed | 1998 | 0.80631 | 387 | 7648 | 126693 | KITTI | 83.56127 | 73.92427 | 71.35534 | 0.00004 | 9911 | 0.79421 | 0.83745 | 0.80631 | 0.80631 | official_openpcdet | 83.57981 | 73.99260 | 71.43686 |
| pointpillars | clean | dropout_025 | 0.05000 | native | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.05906 | 11263 | 0.77425 | 0.88777 | 0.63263 | 0.63263 | official_openpcdet | 73.15008 | 54.71613 | 49.77423 |
| pointpillars | clean | dropout_025 | 0.05000 | temperature | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00527 | 11263 | 0.77425 | 0.88777 | 0.63263 | 0.63263 | official_openpcdet | 73.15008 | 54.71613 | 49.77423 |
| pointpillars | clean | dropout_025 | 0.05000 | platt | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00012 | 11263 | 0.77425 | 0.88777 | 0.63263 | 0.63263 | official_openpcdet | 73.15008 | 54.71613 | 49.77423 |
| pointpillars | clean | dropout_025 | 0.05000 | isotonic | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00017 | 14547 | 1.00000 | 0.91297 | 0.63363 | 0.63363 | official_openpcdet | 73.15008 | 54.53878 | 49.58232 |
| pointpillars | clean | dropout_025 | 0.05000 | confidence_range | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00013 | 11161 | 0.76724 | 0.88675 | 0.63263 | 0.63263 | official_openpcdet | 73.15008 | 54.71613 | 49.77423 |
| pointpillars | clean | dropout_025 | 0.05000 | lmd_lite | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00006 | 6277 | 0.43150 | 0.79911 | 0.63113 | 0.63113 | official_openpcdet | 73.26662 | 54.95447 | 50.06486 |
| pointpillars | clean | dropout_025 | 0.05000 | proposed | 1998 | 0.63363 | 732 | 8430 | 118035 | KITTI | 73.15008 | 54.53878 | 49.58232 | 0.00004 | 8219 | 0.56500 | 0.84621 | 0.63263 | 0.63263 | official_openpcdet | 73.24378 | 54.78898 | 49.87667 |
| pointpillars | clean | dropout_050 | 0.05000 | native | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.05906 | 10679 | 0.78934 | 0.85954 | 0.75075 | 0.75075 | official_openpcdet | 80.32483 | 67.66030 | 63.61700 |
| pointpillars | clean | dropout_050 | 0.05000 | temperature | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00527 | 10679 | 0.78934 | 0.85954 | 0.75075 | 0.75075 | official_openpcdet | 80.32483 | 67.66030 | 63.61700 |
| pointpillars | clean | dropout_050 | 0.05000 | platt | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00012 | 10679 | 0.78934 | 0.85954 | 0.75075 | 0.75075 | official_openpcdet | 80.32483 | 67.66030 | 63.61700 |
| pointpillars | clean | dropout_050 | 0.05000 | isotonic | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00017 | 13529 | 1.00000 | 0.88913 | 0.75075 | 0.75075 | official_openpcdet | 80.32483 | 67.66030 | 63.61700 |
| pointpillars | clean | dropout_050 | 0.05000 | confidence_range | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00013 | 10651 | 0.78727 | 0.85917 | 0.75075 | 0.75075 | official_openpcdet | 80.32483 | 67.66030 | 63.61700 |
| pointpillars | clean | dropout_050 | 0.05000 | lmd_lite | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00006 | 8130 | 0.60093 | 0.81550 | 0.75075 | 0.75075 | official_openpcdet | 80.43158 | 67.75756 | 63.72444 |
| pointpillars | clean | dropout_050 | 0.05000 | proposed | 1998 | 0.75075 | 498 | 8353 | 123091 | KITTI | 80.32483 | 67.66030 | 63.61700 | 0.00004 | 9501 | 0.70227 | 0.84212 | 0.75075 | 0.75075 | official_openpcdet | 80.41957 | 67.71621 | 63.67553 |
| pointpillars | clean | dropout_075 | 0.05000 | native | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.05906 | 10176 | 0.78817 | 0.84699 | 0.77928 | 0.77928 | official_openpcdet | 80.83746 | 70.79857 | 68.29001 |
| pointpillars | clean | dropout_075 | 0.05000 | temperature | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00527 | 10176 | 0.78817 | 0.84699 | 0.77928 | 0.77928 | official_openpcdet | 80.83746 | 70.79857 | 68.29001 |
| pointpillars | clean | dropout_075 | 0.05000 | platt | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00012 | 10176 | 0.78817 | 0.84699 | 0.77928 | 0.77928 | official_openpcdet | 80.83746 | 70.79857 | 68.29001 |
| pointpillars | clean | dropout_075 | 0.05000 | isotonic | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00017 | 12911 | 1.00000 | 0.87941 | 0.77928 | 0.77928 | official_openpcdet | 80.83746 | 70.79857 | 68.29001 |
| pointpillars | clean | dropout_075 | 0.05000 | confidence_range | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00013 | 10174 | 0.78801 | 0.84696 | 0.77928 | 0.77928 | official_openpcdet | 80.83746 | 70.79857 | 68.29001 |
| pointpillars | clean | dropout_075 | 0.05000 | lmd_lite | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00006 | 9239 | 0.71559 | 0.83148 | 0.77928 | 0.77928 | official_openpcdet | 80.90059 | 70.85779 | 68.35937 |
| pointpillars | clean | dropout_075 | 0.05000 | proposed | 1998 | 0.77928 | 441 | 7968 | 125242 | KITTI | 80.83746 | 70.79857 | 68.29001 | 0.00004 | 9748 | 0.75502 | 0.84027 | 0.77928 | 0.77928 | official_openpcdet | 80.90699 | 70.84768 | 68.34668 |
| pointpillars | clean | lines_16 | 0.05000 | native | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.05906 | 8677 | 0.78860 | 0.87864 | 0.52703 | 0.52703 | official_openpcdet | 59.57589 | 42.29206 | 38.61365 |
| pointpillars | clean | lines_16 | 0.05000 | temperature | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00527 | 8677 | 0.78860 | 0.87864 | 0.52703 | 0.52703 | official_openpcdet | 59.57589 | 42.29206 | 38.61365 |
| pointpillars | clean | lines_16 | 0.05000 | platt | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00012 | 8677 | 0.78860 | 0.87864 | 0.52703 | 0.52703 | official_openpcdet | 59.57589 | 42.29206 | 38.61365 |
| pointpillars | clean | lines_16 | 0.05000 | isotonic | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00017 | 11003 | 1.00000 | 0.90403 | 0.52853 | 0.52853 | official_openpcdet | 59.57589 | 42.21266 | 38.51850 |
| pointpillars | clean | lines_16 | 0.05000 | confidence_range | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00013 | 8630 | 0.78433 | 0.87798 | 0.52703 | 0.52703 | official_openpcdet | 59.57589 | 42.29206 | 38.61365 |
| pointpillars | clean | lines_16 | 0.05000 | lmd_lite | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00006 | 5290 | 0.48078 | 0.80151 | 0.52553 | 0.52553 | official_openpcdet | 59.97089 | 42.62031 | 38.89952 |
| pointpillars | clean | lines_16 | 0.05000 | proposed | 1998 | 0.52853 | 942 | 6836 | 129150 | KITTI | 59.57589 | 42.21266 | 38.51850 | 0.00004 | 6232 | 0.56639 | 0.83119 | 0.52653 | 0.52653 | official_openpcdet | 59.97865 | 42.43312 | 38.73525 |
| pointpillars | clean | lines_32 | 0.05000 | native | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.05906 | 10402 | 0.76491 | 0.85897 | 0.73423 | 0.73423 | official_openpcdet | 79.49958 | 65.45950 | 61.64084 |
| pointpillars | clean | lines_32 | 0.05000 | temperature | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00527 | 10402 | 0.76491 | 0.85897 | 0.73423 | 0.73423 | official_openpcdet | 79.49958 | 65.45950 | 61.64084 |
| pointpillars | clean | lines_32 | 0.05000 | platt | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00012 | 10402 | 0.76491 | 0.85897 | 0.73423 | 0.73423 | official_openpcdet | 79.49958 | 65.45950 | 61.64084 |
| pointpillars | clean | lines_32 | 0.05000 | isotonic | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00017 | 13599 | 1.00000 | 0.89212 | 0.73423 | 0.73423 | official_openpcdet | 79.49958 | 65.45950 | 61.64084 |
| pointpillars | clean | lines_32 | 0.05000 | confidence_range | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00013 | 10348 | 0.76094 | 0.85823 | 0.73423 | 0.73423 | official_openpcdet | 79.49958 | 65.45950 | 61.64084 |
| pointpillars | clean | lines_32 | 0.05000 | lmd_lite | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00006 | 8330 | 0.61255 | 0.82389 | 0.73423 | 0.73423 | official_openpcdet | 79.50790 | 65.56245 | 61.68444 |
| pointpillars | clean | lines_32 | 0.05000 | proposed | 1998 | 0.73423 | 531 | 7854 | 122228 | KITTI | 79.49958 | 65.45950 | 61.64084 | 0.00004 | 9201 | 0.67659 | 0.84056 | 0.73423 | 0.73423 | official_openpcdet | 79.51327 | 65.52291 | 61.74176 |

## Required ablations

All ablations and all four training regimes are saved in ablation_results.csv and training_regimes.csv. The corruption-aware regime includes all six training conditions; cross-corruption training uses only the source corruption family. Every regime uses clean-only expected support and clean calibration. Primary transfer comparisons remain the registered clean regime.

| method | risk80 | aurc | brier |
| --- | --- | --- | --- |
| native | 0.86516 | 0.66465 | 0.05107 |
| temperature | 0.86516 | 0.66465 | 0.04808 |
| platt | 0.86516 | 0.66465 | 0.02802 |
| isotonic | 0.86520 | 0.66493 | 0.02818 |
| confidence_range | 0.86516 | 0.66464 | 0.02845 |
| lmd_lite | 0.86516 | 0.66534 | 0.03995 |
| proposed | 0.86516 | 0.66477 | 0.03961 |
| raw_count | 0.86516 | 0.66519 | 0.03975 |
| density_only | 0.86516 | 0.66515 | 0.03784 |
| relative_only | 0.86516 | 0.66525 | 0.04084 |
| support_ratio | 0.86516 | 0.66511 | 0.03956 |
| standardized_residual | 0.86516 | 0.66558 | 0.04091 |
| no_interactions | 0.86516 | 0.66482 | 0.03841 |
| no_global | 0.86516 | 0.66492 | 0.03199 |
| lmd_no_global | 0.86516 | 0.66515 | 0.03101 |

## Confidence and support diagnostics

Compare confidence versus relative support and the correct-candidate residual distribution across conditions. A shift in correct-candidate residuals diagnoses expected-support transfer failure. If LMD-lite matches the proposed monitor, ordinary post-NMS features may already explain the useful support information; this alone does not prove a causal explanation.

| condition | correct | count | mean_score | mean_log_points | mean_relative_support | score_support_spearman |
| --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 10868 | 0.16225 | 2.64830 | -1.67025 | 0.36111 |
| clean | 1 | 1611 | 0.87299 | 5.34937 | 0.03014 | 0.14715 |
| dropout_025 | 0 | 13281 | 0.14068 | 1.86555 | -2.51130 | 0.39451 |
| dropout_025 | 1 | 1266 | 0.79347 | 4.22547 | -1.34849 | 0.15732 |
| dropout_050 | 0 | 12029 | 0.14983 | 2.24305 | -2.05353 | 0.36180 |
| dropout_050 | 1 | 1500 | 0.84146 | 4.73940 | -0.65827 | 0.13935 |
| dropout_075 | 0 | 11354 | 0.15716 | 2.47067 | -1.84476 | 0.36207 |
| dropout_075 | 1 | 1557 | 0.86186 | 5.08879 | -0.26175 | 0.17732 |
| lines_16 | 0 | 9947 | 0.15721 | 2.04846 | -2.55257 | 0.39344 |
| lines_16 | 1 | 1056 | 0.76713 | 4.39267 | -1.41352 | 0.21606 |
| lines_32 | 0 | 12132 | 0.14945 | 2.43994 | -2.14269 | 0.37846 |
| lines_32 | 1 | 1467 | 0.83966 | 4.78316 | -0.64095 | 0.09605 |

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
