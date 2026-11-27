# Download and prepare KITTI

This project uses the **KITTI 3D Object Detection** dataset. It does not use KITTI Raw, KITTI-360, nuScenes, Waymo, or a SQL database. OpenPCDet's ground-truth sampling database is generated locally from KITTI labels; it is not a separate dataset to download.

## What to download

Open the [official KITTI 3D Object Detection page](https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=3d), sign in or register, and follow the dataset's access terms. On the page verified for this implementation, download links lead to login. The downloader accepts authorized links or local downloaded archives; it does not bypass the portal.

| Portal item | Expected archive | Approximate portal size | Purpose |
| --- | --- | --- | --- |
| Velodyne point clouds | `data_object_velodyne.zip` | 29 GB | Required raw float32 x,y,z,reflectance clouds |
| Left color images | `data_object_image_2.zip` | 12 GB | Required image dimensions/FOV and official projected-box eligibility; images are not neural-network inputs |
| Camera calibration matrices | `data_object_calib.zip` | 16 MB | Required LiDAR/camera transforms and projection |
| Training labels | `data_object_label_2.zip` | 5 MB | Required train/evaluation annotations |

The archives can include unlabeled official testing data. The extractor intentionally extracts only `training/`; this project evaluates a held-out portion of the 7,481 labeled training frames. Leave enough space for archives, extracted data, the detector augmentation database, checkpoints, and all candidate shards. Around 120 GB free is a practical starting allowance; actual usage depends on retained archives and outputs.

You do not need right images, temporally preceding frames, depth maps, raw sequences, road-plane files, or test-server labels. Road-plane augmentation is disabled explicitly in both supplied detector configurations.

## Extract archives already downloaded through your browser

Run from the unpacked repository root. With the four archives in your Downloads folder:

```bash
python scripts/download_kitti.py --archive-dir "$HOME/Downloads" --destination data/kitti --extract
```

The script validates ZIP structure, checks CRC during extraction, rejects path traversal and symlinks, writes extracted files atomically, and creates `data/kitti/download_manifest.json`. It works on Windows through Python as well, with a suitable `--archive-dir` path; CUDA/OpenPCDet setup is documented for Linux/WSL2.

For a smaller first check, extract just annotations and calibration:

```bash
python scripts/download_kitti.py --archive-dir "$HOME/Downloads" --destination data/kitti --items calib labels --extract
```

## Resume downloads from authorized URLs

If the portal gives a downloadable URL, `--url-map` can read a local JSON mapping archive names `lidar`, `images`, `calib`, and `labels` to those URLs. Create that mapping from your actual authorized URLs; it is intentionally not a repository file containing guessed or expired links. Then run:

```bash
python scripts/download_kitti.py --url-map kitti_urls.json --archive-dir downloads --destination data/kitti --extract
```

Completed archives are reused. Incomplete downloads use `.part` files and resume only when the server supports a consistent Range response and ETag/Last-Modified validator. Otherwise the transfer restarts safely. URLs are never saved to the download manifest. HTTP errors ask you to obtain a fresh authorized URL. Do not commit a local URL map that contains credentials or expiring access tokens.

## Expected directory structure

| Path | Expected labeled-training content |
| --- | --- |
| `data/kitti/training/velodyne/000000.bin` through frame `007480` | 7,481 point clouds |
| `data/kitti/training/image_2/000000.png` through frame `007480` | 7,481 left images |
| `data/kitti/training/calib/000000.txt` through frame `007480` | 7,481 calibration files |
| `data/kitti/training/label_2/000000.txt` through frame `007480` | 7,481 label files |

Do not put another `training/` folder between `data/kitti` and these paths. If your extraction application added a containing folder, move its `training` directory to this layout.

## Validate before GPU work

```bash
sparse-trust validate-data --kitti data/kitti --ids splits/detector_train.txt
sparse-trust validate-data --kitti data/kitti --ids splits/monitor_train.txt
sparse-trust validate-data --kitti data/kitti --ids splits/calibration.txt
sparse-trust validate-data --kitti data/kitti --ids splits/test.txt
```

Validation checks each cloud's four-column float32 layout and finite values, parses labels and calibration, and opens image headers. It does not fit a model or compute final-test performance. Missing files stop execution with their exact paths.

## Generate OpenPCDet training metadata and augmentation database

After building the GPU environment, run:

```bash
python scripts/prepare_detector_data.py
```

For an existing external dataset location:

```bash
python scripts/prepare_detector_data.py --kitti /data/kitti --repo external/OpenPCDet
```

This installs the official ImageSets train/val lists, checks the dataset link, builds `kitti_infos_train.pkl`, `kitti_dbinfos_train.pkl`, and the `gt_database/` samples using **only the 3,712 detector-training frames**. It records frame-list and info-file hashes. It does not generate test-server metadata or mix monitor frames into augmentation.

Do not substitute the full 7,481-frame training database or a checkpoint trained on `trainval`. That would violate the held-out monitor experiment.
