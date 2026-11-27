# Literature and baseline mapping

This focused survey supplies the reference document named in the original proposal. Its contribution is a controlled empirical test, not a new detector or a claim that relative point support is an entirely unexplored feature family.

## Modern primary detector: VoxelNeXt

Chen et al., **VoxelNeXt: Fully Sparse VoxelNet for 3D Object Detection and Tracking**, CVPR 2023. [Official paper](https://openaccess.thecvf.com/content/CVPR2023/html/Chen_VoxelNeXt_Fully_Sparse_VoxelNet_for_3D_Object_Detection_and_Tracking_CVPR_2023_paper.html). [Author repository](https://github.com/dvlab-research/VoxelNeXt).

VoxelNeXt directly predicts objects from sparse voxel features. This differs materially from PointPillars' pillar-to-dense-BEV design and answers the feedback's request to test a newer backbone. The author's repository includes an example KITTI configuration. OpenPCDet includes its detector implementation. The code uses their exact pinned versions, with disclosed batch-one/AMP training adaptations. No unverified KITTI checkpoint or published AP reproduction is claimed.

## Historical comparison: PointPillars

Lang et al., **PointPillars: Fast Encoders for Object Detection from Point Clouds**, CVPR 2019. [Official paper](https://openaccess.thecvf.com/content_CVPR_2019/html/Lang_PointPillars_Fast_Encoders_for_Object_Detection_From_Point_Clouds_CVPR_2019_paper.html). [OpenPCDet implementation/model zoo](https://github.com/open-mmlab/OpenPCDet).

PointPillars remains a useful lightweight baseline and preserves the original proposal. It is secondary because a finding limited to this architecture would not answer whether support/confidence decoupling persists in a newer sparse detector. Each detector gets its own candidates, monitors, and paired comparisons.

## Post-hoc prediction quality: LidarMetaDetect

Riedlinger et al., **LMD: Light-weight Prediction Quality Estimation for Object Detection in Lidar Point Clouds**. [Author paper on arXiv](https://arxiv.org/abs/2306.07835). [Extended journal article](https://doi.org/10.1007/s11263-025-02377-8).

LMD motivates lightweight post-processing that estimates prediction quality without retraining the detector. Its full method includes richer information than our post-NMS allowlist. Our comparator is named **LMD-lite**: native confidence/logit, range, predicted geometry, ordinary point support/density, and global frame support. We do not claim to reproduce the complete method or outperform it. The incremental comparison adds only the clean-anchored residual and fixed interactions to this strong common feature set.

## Dataset and official evaluation

Geiger et al., **Are We Ready for Autonomous Driving? The KITTI Vision Benchmark Suite**, CVPR 2012, and the [official KITTI 3D Object Detection documentation](https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=3d).

The implementation evaluates the labeled training-set split locally, uses Car IoU0.70 and difficulty eligibility, and reports AP at 40 recall positions through OpenPCDet. Website summaries and code can differ in implementation detail: the selected OpenPCDet 3D evaluator does not apply its 2D DontCare suppression branch to metric=2. The candidate-label wrapper and report disclose the exact selected behavior.

## Calibration and selection

Guo et al., **On Calibration of Modern Neural Networks**, ICML 2017. [Primary paper](https://proceedings.mlr.press/v70/guo17a.html).

Temperature scaling motivates the score-logit baseline. This project calibrates binary candidate correctness, rather than claiming to recover the detector's inaccessible original class logits. Positive-slope Platt and isotonic scaling provide additional calibration controls. Calibration and error ranking are separated because a strictly monotone transformation preserves candidate order.

## Sparse-input transformation boundary

The proposal allows simulated scan-line reduction through fitted elevation centers when a verified public KITTI-64-to-32/16 transform is not reproduced. This implementation uses that explicit fallback and records all fitted centers and audits. It does not claim equivalence to true ring removal, a physical 16/32-channel sensor, or a particular external cross-resolution implementation whose source/configuration has not been verified.

## What this experiment can establish

A favorable primary test would show improved selective error ranking at fixed candidate coverage for the tested frozen detectors and sparse transformations. A negative test would show no statistically supported incremental gain under the registered protocol. Correlation and residual-distribution plots can diagnose why but cannot establish causation. No result would imply recovered missed detections, a safety guarantee, universal robustness, or a new state-of-the-art detector.
