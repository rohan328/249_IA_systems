"""Resume authorized KITTI downloads or safely extract archives obtained from KITTI's portal.

The official portal currently requires login. This script does not automate login,
bypass dataset terms, or manufacture signed URLs. It accepts URLs supplied by the
portal, and works entirely offline with already-downloaded archives.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import zipfile
from pathlib import Path, PurePosixPath
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ARCHIVES = {"lidar": "data_object_velodyne.zip", "images": "data_object_image_2.zip",
            "calib": "data_object_calib.zip", "labels": "data_object_label_2.zip"}


def download(url: str, target: Path) -> None:
    """Resume to .part only when server range and validator agree; atomically finish."""
    if target.exists():
        print(f"Already downloaded: {target.name}")
        return
    part = target.with_suffix(target.suffix + ".part")
    metadata_path = part.with_suffix(part.suffix + ".json")
    offset = part.stat().st_size if part.exists() else 0
    metadata = json.loads(metadata_path.read_text()) if metadata_path.exists() else {}
    headers = {}
    if offset and metadata.get("validator"):
        headers = {"Range": f"bytes={offset}-", "If-Range": metadata["validator"]}
    try:
        response = urlopen(Request(url, headers=headers), timeout=120)
    except HTTPError as error:
        raise RuntimeError(f"Download failed with HTTP {error.code}; obtain a fresh authorized URL from KITTI") from None
    with response:
        resume = offset > 0 and response.status == 206 and response.headers.get("Content-Range", "").startswith(f"bytes {offset}-")
        if response.status == 206 and not resume:
            raise RuntimeError("Server returned an inconsistent partial response")
        validator = response.headers.get("ETag") or response.headers.get("Last-Modified")
        metadata_path.write_text(json.dumps({"validator": validator}))
        expected = response.headers.get("Content-Length")
        received = 0
        with part.open("ab" if resume else "wb") as stream:
            for block in iter(lambda: response.read(4 * 1024 * 1024), b""):
                stream.write(block)
                received += len(block)
        if expected is not None and received != int(expected):
            raise RuntimeError("Incomplete transfer; rerun to resume")
    # Verify central directory/ZIP structure now; extraction checks per-file CRC.
    if not zipfile.is_zipfile(part):
        raise ValueError("Downloaded content is not a ZIP archive; the URL may have led to a login page")
    part.replace(target)
    metadata_path.unlink(missing_ok=True)
    print(f"Downloaded {target.name}")


def safe_extract(archive: Path, destination: Path) -> int:
    """Extract only labeled training data, verifying CRC and blocking path traversal."""
    count = 0
    destination = destination.resolve()
    with zipfile.ZipFile(archive) as source:
        for member in source.infolist():
            path = PurePosixPath(member.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in member.filename:
                raise ValueError(f"Unsafe archive member: {member.filename}")
            if path.parts[:1] != ("training",) or member.is_dir():
                continue
            if (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Archive symlinks are not permitted")
            target = destination.joinpath(*path.parts)
            if not target.resolve().is_relative_to(destination):
                raise ValueError("Extraction target escapes destination")
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_suffix(target.suffix + ".extracting")
            with source.open(member) as incoming, temporary.open("wb") as outgoing:
                shutil.copyfileobj(incoming, outgoing, length=1024 * 1024)
            temporary.replace(target)
            count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--archive-dir", type=Path, required=True)
    parser.add_argument("--items", nargs="+", choices=ARCHIVES, default=list(ARCHIVES))
    parser.add_argument("--url-map", type=Path, help="JSON mapping lidar/images/calib/labels to your authorized download URLs")
    parser.add_argument("--extract", action="store_true")
    args = parser.parse_args()
    args.archive_dir.mkdir(parents=True, exist_ok=True)
    urls = json.loads(args.url_map.read_text()) if args.url_map else {}
    records = []
    for name in args.items:
        archive = args.archive_dir / ARCHIVES[name]
        if not archive.is_file():
            if name not in urls:
                raise FileNotFoundError(f"Download {ARCHIVES[name]} from https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=3d "
                                        "into --archive-dir, or supply its authorized URL through --url-map")
            download(urls[name], archive)
        files = safe_extract(archive, args.destination) if args.extract else 0
        records.append({"archive": archive.name, "bytes": archive.stat().st_size, "extracted_training_files": files})
    args.destination.mkdir(parents=True, exist_ok=True)
    (args.destination / "download_manifest.json").write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
