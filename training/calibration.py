"""Acquire a separate Centella dataset for validation and confidence calibration."""
import argparse
import json
import random
from concurrent.futures import ThreadPoolExecutor

import imagehash
from PIL import Image

from prepare import ROOT, download, open_archive

URL = "https://data.mendeley.com/public-files/datasets/hrx2kgphy5/files/cceb0ee6-740e-444e-951a-9ffc90fd60e5/file_downloaded"
CATALOG = ROOT / "centella.json"


def acquire():
    with open_archive(URL) as archive:
        names = sorted(archive.namelist())
    candidates = []
    for label, condition in enumerate(["Healthy", "Dried"]):
        paths = [name for name in names if name.startswith(f"1024X768/{condition}/Single/")
                 and name.lower().endswith((".jpeg", ".jpg", ".png"))]
        for name in sorted(random.Random(812 + label).sample(paths, 36)):
            candidates.append(dict(archive=URL, file=name, label=label, group="centella:v2",
                                   subtype=f"{condition.lower()} centella leaf",
                                   source="Mendeley Centella Asiatica v2 (hrx2kgphy5)", license="CC BY 4.0",
                                   attribution="Suryawanshi, Wakode, Patil and Chumchu", split="validation"))
    with ThreadPoolExecutor(max_workers=6) as pool:
        samples = [row for row in pool.map(download, candidates) if row is not None]
    CATALOG.write_text(json.dumps(samples, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Acquired", len(samples), "calibration photos.", flush=True)


def merge():
    manifest = ROOT / "manifest.json"
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    known = []
    for row in rows:
        with Image.open(ROOT / row["path"]) as image:
            known.append(int(str(imagehash.phash(image)), 16))
    for row in json.loads(CATALOG.read_text(encoding="utf-8")):
        signature = row.pop("phash")
        if any((signature ^ previous).bit_count() <= 5 for previous in known):
            continue
        rows.append(row)
        known.append(signature)
    manifest.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    merge() if args.merge else acquire()

