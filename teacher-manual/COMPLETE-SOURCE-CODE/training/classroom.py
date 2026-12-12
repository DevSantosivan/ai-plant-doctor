"""Prepare one teacher-collected dataset and demonstrate image preprocessing."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import imagehash
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CLASSES = {"healthy": 0, "dry-wilted": 1, "not-a-leaf": 2}
SPLITS = ("train", "validation", "test")


def process(source, destination):
    with Image.open(source) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        square = ImageOps.fit(rgb, (384, 384), method=Image.Resampling.BILINEAR)
    destination.parent.mkdir(parents=True, exist_ok=True)
    square.save(destination, "JPEG", quality=90)
    pixels = np.asarray(square, dtype=np.float32)
    print(f"{source.name}: {pixels.shape}, {pixels.min():.0f} to {pixels.max():.0f}")


def prepare(source):
    rows = []
    seen = []
    used_groups = {}
    counts = Counter()
    for split in SPLITS:
        for name, label in CLASSES.items():
            directory = source / split / name
            if not directory.is_dir():
                raise ValueError(f"Missing folder: {directory}")
            for photo in sorted(directory.glob("*/*")):
                if photo.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                    continue
                group = photo.parent.name.casefold()
                if used_groups.setdefault(group, split) != split:
                    raise ValueError(f"Sample group {group} is shared across splits")
                with Image.open(photo) as image:
                    signature = int(str(imagehash.phash(ImageOps.exif_transpose(image))), 16)
                if any((signature ^ previous).bit_count() <= 5 for previous in seen):
                    print(f"Skipped visually similar image: {photo}")
                    continue
                relative = photo.relative_to(source).as_posix()
                code = hashlib.sha256(relative.encode("utf8")).hexdigest()[:20]
                destination = DATA / "images" / (code + ".jpg")
                process(photo, destination)
                seen.append(signature)
                counts[split, label] += 1
                rows.append(dict(path=destination.relative_to(DATA).as_posix(), file=relative,
                                 label=label, split=split, group=group, subtype=name,
                                 source="Teacher-collected classroom dataset",
                                 license="Confirm permission before redistributing"))
    for split in SPLITS:
        for name, label in CLASSES.items():
            print(split, name, counts[split, label])
            if counts[split, label] < 5:
                raise ValueError(f"Need at least five usable photos for {split}/{name}")
    (DATA / "manifest.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    single = commands.add_parser("one")
    single.add_argument("source", type=Path)
    single.add_argument("destination", type=Path)
    bundle = commands.add_parser("prepare")
    bundle.add_argument("source", type=Path)
    options = parser.parse_args()
    if options.command == "one":
        process(options.source, options.destination)
    else:
        prepare(options.source)


if __name__ == "__main__":
    main()
