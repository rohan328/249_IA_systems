"""Lazy CUDA/OpenPCDet adapter: freeze models and lower every relevant score threshold."""

from __future__ import annotations

import copy
import os
from contextlib import contextmanager
from pathlib import Path

import numpy as np


@contextmanager
def working_directory(path: Path):
    """Upstream YAML base paths are relative to OpenPCDet/tools."""
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


class OpenPCDetDetector:
    """Batch-one frozen inference suitable for an 8 GB GPU; no synthetic fallback."""

    def __init__(self, repo: Path, config: Path, checkpoint: Path):
        import torch
        from pcdet.config import cfg, cfg_from_yaml_file
        from pcdet.datasets import DatasetTemplate
        from pcdet.models import build_network
        from pcdet.utils import common_utils

        if not torch.cuda.is_available():
            raise RuntimeError("OpenPCDet inference requires a CUDA GPU; use demo only for CPU validation")
        with working_directory(repo / "tools"):
            local_cfg = cfg_from_yaml_file(str(config.resolve()), copy.deepcopy(cfg))
        local_cfg.DATA_CONFIG.DATA_AUGMENTOR.DISABLE_AUG_LIST = ["gt_sampling", "random_world_flip", "random_world_rotation", "random_world_scaling"]
        # VoxelNeXt filters in DENSE_HEAD before detector.post_processing. Both matter.
        local_cfg.MODEL.POST_PROCESSING.SCORE_THRESH = .01
        if "DENSE_HEAD" in local_cfg.MODEL and "POST_PROCESSING" in local_cfg.MODEL.DENSE_HEAD:
            local_cfg.MODEL.DENSE_HEAD.POST_PROCESSING.SCORE_THRESH = .01
        self.cfg, self.torch = local_cfg, torch
        logger = common_utils.create_logger()
        self.dataset = DatasetTemplate(dataset_cfg=local_cfg.DATA_CONFIG, class_names=local_cfg.CLASS_NAMES,
                                       training=False, root_path=repo / "data/kitti", logger=logger)
        self.model = build_network(model_cfg=local_cfg.MODEL, num_class=len(local_cfg.CLASS_NAMES), dataset=self.dataset)
        self.model.load_params_from_file(filename=str(checkpoint), logger=logger, to_cpu=True)
        self.model.cuda().eval()
        for parameter in self.model.parameters():
            parameter.requires_grad_(False)

    def predict(self, points: np.ndarray, frame_id: str, calibration_path: Path, image_shape) -> list[dict]:
        """Use the official KITTI box conversion and projection, including image clipping."""
        from pcdet.datasets.kitti.kitti_dataset import KittiDataset
        from pcdet.models import load_data_to_gpu
        from pcdet.utils.calibration_kitti import Calibration

        calibration = Calibration(str(calibration_path))
        if self.cfg.DATA_CONFIG.get("FOV_POINTS_ONLY", False):
            rect = calibration.lidar_to_rect(points[:, :3])
            mask = KittiDataset.get_fov_flag(rect, image_shape, calibration)
            detector_points = points[mask]
        else:
            detector_points = points
        data = self.dataset.prepare_data({"points": detector_points, "frame_id": frame_id,
                                          "calib": calibration, "image_shape": np.array(image_shape, dtype=np.int32)})
        batch = self.dataset.collate_batch([data])
        load_data_to_gpu(batch)
        with self.torch.inference_mode():
            predicted, _ = self.model.forward(batch)
        annotation = KittiDataset.generate_prediction_dicts(batch, predicted, self.cfg.CLASS_NAMES)[0]
        results = []
        for i, name in enumerate(annotation["name"]):
            if str(name) != "Car" or float(annotation["score"][i]) < .01:
                continue
            results.append({"name": "Car", "score": float(annotation["score"][i]),
                            "box": annotation["boxes_lidar"][i].tolist(), "bbox": annotation["bbox"][i].tolist(),
                            "dimensions": annotation["dimensions"][i].tolist(), "location": annotation["location"][i].tolist(),
                            "rotation_y": float(annotation["rotation_y"][i]), "alpha": float(annotation["alpha"][i])})
        return sorted(results, key=lambda p: -p["score"])
