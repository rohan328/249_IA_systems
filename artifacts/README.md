# artifacts

| File or folder | In git | Purpose |
| --- | --- | --- |
| `kitti_ap_corrected/` | yes, except per-candidate `*.csv.gz` | **Authoritative real KITTI results.** Re-evaluation with the restored official evaluator, reusing the frozen candidates, labels and monitors from `kitti/`. See `correction_provenance.json`. |
| `kitti_ap_corrected/exploratory/` | yes | Post-hoc low-coverage analysis from `scripts/exploratory_low_coverage.py`. Exploratory, not the registered endpoint. |
| `kitti_ap_corrected/exploratory/anchoring/` | yes | Exploratory mixed-density anchoring check from `scripts/exploratory_anchoring.py`. |
| `kitti_ap_corrected/exploratory/examples/` | yes | Bird's-eye views of correct cars dropped at 16 lines, from `scripts/render_rejection_examples.py`. |
| `../demo/`, `../renders/` | yes | Not artifacts of the pipeline: the Three.js demo pages and the rendered demo video (`renders/short.mp4`), built from `kitti_ap_corrected/` and `exploratory/anchoring/`. |
| `training_logs/` | yes | OpenPCDet training logs for both detectors. |
| `validation_commands.json`, `validation_summary.json`, `validation_tests.txt` | yes | Recorded CPU test-suite run. |
| `kitti/` | no | First real run: candidate collections and fitted monitors. **Its official AP values are invalid** (broken evaluator overlap code); every other metric matches `kitti_ap_corrected/`. |
| `my_validation/`, `validation/` | no | Synthetic demo outputs; regenerate with `scripts/run_demo.py`. |
