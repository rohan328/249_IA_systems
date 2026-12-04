# CMPE 249 Project Check-in: Relative Point Support under Sparse LiDAR

Nov 27, 2026 · Rohan Ohlan

## Progress summary

The full experiment has run end to end on real KITTI data for both detectors. The pre-registered test is complete and locked, and I would like direction on how to frame and extend the result before the final submission.

**Repository:** [github.com/rohan328/249\_IA\_systems](https://github.com/rohan328/249_IA_systems) (branch `main`). The results are in `artifacts/kitti_ap_corrected/`, and the protocol and setup are described in `docs/`.

**Done so far:**

- Following your feedback, VoxelNeXt is the primary detector and PointPillars the secondary baseline. Both were trained for 80 epochs on the standard 3,712 KITTI training frames, and each checkpoint has a recorded hash and list of training frames.
- The 3,769 held-out frames are split by frame: 1,884 for monitor training, 942 for clean calibration and 943 for the locked test.
- I ran six input conditions: clean, random dropout (75/50/25% of points kept), and simulated 32- and 16-line inputs (64 elevation centres fitted by k-means, keeping every 2nd or 4th).
- The relative-support monitor and all the baselines and ablations from the proposal are run: native confidence, temperature/Platt/isotonic calibration, confidence plus range, LMD-lite, the proposed monitor, and four training regimes (clean, corruption-aware, and both cross-corruption directions). The optional XGBoost capacity ablation was not run.
- The registered endpoint uses 1,000 paired frame-bootstrap resamples. Official KITTI AP3D\_R40 is reported for every condition and operating threshold.
- I found and fixed a broken evaluator patch that had reported AP3D ≈ 0. The correctness labels use a separate IoU function and were unaffected, and AP was re-evaluated with the restored official code.
- All 45 CPU tests pass.

## Preliminary results

The registered success criterion was not met. Secondary metrics show a small gain on clean data and a clear loss under heavy sparsity. All numbers below are from the 943 locked test frames at score ≥ 0.05.

|  | VoxelNeXt | PointPillars |
| --- | --- | --- |
| Moderate AP3D\_R40: clean / 32 lines / 16 lines | 74.6 / 65.4 / 38.3 | 73.9 / 65.5 / 42.2 |
| Registered Δ80 vs native and vs LMD-lite (32 lines) | 0.00 pp, CI \[0.00, 0.00\] | 0.00 pp, CI \[0.00, 0.00\] |
| ΔAURC vs native: clean / 32 lines / 16 lines (pp) | −0.32 / −0.02 / +1.00 | −0.09 / +0.02 / +0.48 |

- **The registered endpoint is saturated.** 83–91% of candidates are incorrect (8,538 of 9,991 for VoxelNeXt on 32-line input). At 80% coverage every method, and even an oracle, reaches the same risk floor: 0.818 for VoxelNeXt. So this endpoint cannot separate methods.
- **Clean data:** relative support improves ranking slightly. VoxelNeXt error AUROC is 0.990 with it vs 0.986 for native confidence.
- **Heavy sparsity:** relative support hurts. The expectation model is fitted on clean density, so correct boxes on 16-line input have mean residual −1.38. That is close to the clean mean for *wrong* boxes (−1.98), so the monitor flags real detections.
- **Exploratory low-coverage check** (added after the test was opened): at the coverage equal to the share of correct boxes, VoxelNeXt shows −1.65 pp risk on clean input (CI \[−2.72, −0.79\]) and +6.00 pp on 16-line input (CI \[+3.49, +7.90\]).
- **Detector robustness:** VoxelNeXt is not more robust than PointPillars at 16 lines (38.3 vs 42.2 AP).

## Blockers and open issues

- **Endpoint design.** I should have checked the oracle floor on the calibration split before registering; it showed the same 83–92% incorrect share. The locked test has now been opened, so any new endpoint would be post-hoc.
- **Simulated line reduction only.** KITTI has no ring index, so 32/16 lines are approximated from elevation clusters, and I have not yet adopted a verified public KITTI 64→32/16 transform. A real low-resolution dataset such as nuScenes would need new detector training.
- **Compute.** Training on 8 GB-class settings needed batch size 1. Clean AP is a few points below published PointPillars numbers, and I have one training seed per detector.
- **Resolved:** a broken evaluator patch (AP3D ≈ 0) was found, fixed and re-evaluated. Labels and monitors were unaffected.

## Questions for feedback

1. **Framing the saturated endpoint.** My plan is to report the registered endpoint as "not met and uninformative", show why with the oracle-floor calculation, and present AURC and the low-coverage analysis as clearly labelled exploratory results. Is that acceptable for the final submission, or would you prefer I treat low-coverage risk as the main result?
2. **A follow-up experiment after the test was opened.** The most promising fix is shift-aware anchoring: conditioning expected support on frame density, or fitting it on mixed densities. A related signal already exists: training the monitor on clean plus sparse frames (corruption-aware regime) improves VoxelNeXt's 25% dropout AURC from 0.609 to 0.599, slightly better than native confidence at 0.601. Should I add this before the final? If so, is reporting it as exploratory on the same test frames acceptable, or should I hold out fresh frames from the monitor-training split?
3. **Simulated vs. real sparse LiDAR.** Is the simulated line reduction sufficient for this course, or do you think a small real low-resolution evaluation is worth the cost of retraining the detectors?
4. **Detector quality.** Clean Moderate AP is about 74 for both detectors with batch-size-1 training. Is that close enough to reference results, or should I spend time retraining with larger batches?
5. **Scope of the claim.** The result is negative to mixed. Is "relative support carries information but a clean-anchored version does not transfer under sparse shift" an appropriate final conclusion for the project?
