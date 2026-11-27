# Modern and historical detector comparison

Registered criterion met for VoxelNeXt: False; PointPillars: False. The main conclusion follows VoxelNeXt. These two detectors do not establish universal generalization.

Each method ranks the same candidates within a backbone. Different detectors emit different boxes, so candidate sets are never pooled.

## Primary paired intervals

| detector | baseline | score_min | condition | delta | delta_percentage_points | ci95_lower | ci95_upper | ci95_percentage_points | n_resamples | valid_resamples | seed | success |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| voxelnext | native | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 623154452 | False |
| voxelnext | lmd_lite | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 623154452 | False |
| voxelnext | native | 0.10000 | lines_32 | 0.00028 | 0.02815 | 0.00000 | 0.00086 | [np.float64(0.0), np.float64(0.08642943466624475)] | 1000 | 1000 | 3517302175 | False |
| voxelnext | lmd_lite | 0.10000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 3517302175 | False |
| pointpillars | native | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 2414814537 | False |
| pointpillars | lmd_lite | 0.05000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 2414814537 | False |
| pointpillars | native | 0.10000 | lines_32 | 0.00000 | 0.00000 | -0.00042 | 0.00000 | [np.float64(-0.04172351634538385), np.float64(0.0)] | 1000 | 1000 | 3956949639 | False |
| pointpillars | lmd_lite | 0.10000 | lines_32 | 0.00000 | 0.00000 | 0.00000 | 0.00000 | [np.float64(0.0), np.float64(0.0)] | 1000 | 1000 | 3956949639 | False |

## Main results

| detector | condition | method | risk80 | aurc | recall | count |
| --- | --- | --- | --- | --- | --- | --- |
| voxelnext | clean | native | 0.79152 | 0.54814 | 0.81782 | 9791 |
| voxelnext | clean | lmd_lite | 0.79139 | 0.54600 | 0.81782 | 9791 |
| voxelnext | clean | proposed | 0.79139 | 0.54493 | 0.81782 | 9791 |
| voxelnext | dropout_025 | native | 0.82423 | 0.60108 | 0.64214 | 9117 |
| voxelnext | dropout_025 | lmd_lite | 0.82409 | 0.59996 | 0.64214 | 9117 |
| voxelnext | dropout_025 | proposed | 0.82409 | 0.60933 | 0.64214 | 9117 |
| voxelnext | dropout_050 | native | 0.79479 | 0.55496 | 0.75075 | 9137 |
| voxelnext | dropout_050 | lmd_lite | 0.79479 | 0.55370 | 0.75075 | 9137 |
| voxelnext | dropout_050 | proposed | 0.79479 | 0.55442 | 0.75075 | 9137 |
| voxelnext | dropout_075 | native | 0.78959 | 0.54657 | 0.80130 | 9511 |
| voxelnext | dropout_075 | lmd_lite | 0.78959 | 0.54486 | 0.80130 | 9511 |
| voxelnext | dropout_075 | proposed | 0.78959 | 0.54392 | 0.80130 | 9511 |
| voxelnext | lines_16 | native | 0.87732 | 0.69669 | 0.48348 | 9843 |
| voxelnext | lines_16 | lmd_lite | 0.87732 | 0.69596 | 0.48348 | 9843 |
| voxelnext | lines_16 | proposed | 0.87732 | 0.70669 | 0.48348 | 9843 |
| voxelnext | lines_32 | native | 0.81821 | 0.59057 | 0.72723 | 9991 |
| voxelnext | lines_32 | lmd_lite | 0.81821 | 0.58940 | 0.72723 | 9991 |
| voxelnext | lines_32 | proposed | 0.81821 | 0.59036 | 0.72723 | 9991 |
| pointpillars | clean | native | 0.83873 | 0.61793 | 0.80631 | 12479 |
| pointpillars | clean | lmd_lite | 0.83863 | 0.61765 | 0.80631 | 12479 |
| pointpillars | clean | proposed | 0.83863 | 0.61700 | 0.80631 | 12479 |
| pointpillars | dropout_025 | native | 0.89139 | 0.71406 | 0.63363 | 14547 |
| pointpillars | dropout_025 | lmd_lite | 0.89130 | 0.71558 | 0.63363 | 14547 |
| pointpillars | dropout_025 | proposed | 0.89121 | 0.71583 | 0.63363 | 14547 |
| pointpillars | dropout_050 | native | 0.86141 | 0.65722 | 0.75075 | 13529 |
| pointpillars | dropout_050 | lmd_lite | 0.86141 | 0.65794 | 0.75075 | 13529 |
| pointpillars | dropout_050 | proposed | 0.86141 | 0.65716 | 0.75075 | 13529 |
| pointpillars | dropout_075 | native | 0.84926 | 0.63619 | 0.77928 | 12911 |
| pointpillars | dropout_075 | lmd_lite | 0.84926 | 0.63647 | 0.77928 | 12911 |
| pointpillars | dropout_075 | proposed | 0.84926 | 0.63590 | 0.77928 | 12911 |
| pointpillars | lines_16 | native | 0.88026 | 0.70106 | 0.52853 | 11003 |
| pointpillars | lines_16 | lmd_lite | 0.88015 | 0.70191 | 0.52853 | 11003 |
| pointpillars | lines_16 | proposed | 0.88003 | 0.70586 | 0.52853 | 11003 |
| pointpillars | lines_32 | native | 0.86516 | 0.66465 | 0.73423 | 13599 |
| pointpillars | lines_32 | lmd_lite | 0.86516 | 0.66534 | 0.73423 | 13599 |
| pointpillars | lines_32 | proposed | 0.86516 | 0.66477 | 0.73423 | 13599 |
