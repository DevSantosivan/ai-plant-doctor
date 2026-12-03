"""Acquire a small, separately reported set of photographed classroom lookalikes."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor

import imagehash
from PIL import Image

from prepare import COMMONS, ROOT, assign, commons, download, get

PHOTOS = {
    "Dried Leaf.jpg": ("dry brown leaves", 1),
    "A dried leave.jpg": ("dry brown leaves", 1),
    "Close-up of the drying leaves in the autumn.jpg": ("dry brown leaves", 1),
    "Yellow leaf.jpg": ("yellow leaves", None),
    "Yellow maple leaf.jpg": ("yellow leaves", None),
    "Watering can.JPG": ("green plastic", 2),
    "2019-04-21 21 48 55 A 20 ounce bottle of Sprite in the Franklin Farm section of Oak Hill, Fairfax County, Virginia.jpg": ("green plastic", 2),
    "Roll brown paper.jpg": ("brown paper", 2),
    "Brown paper bag texture.jpg": ("brown paper", 2),
    "Artificial plant.jpg": ("artificial foliage", 2),
    "Plastic Tree at Tyland Barn - geograph.org.uk - 102020.jpg": ("artificial foliage", 2),
    "Human Palm.jpg": ("hands", 2),
    "Right Hand Palm.png": ("hands", 2),
    "White wall texture.jpg": ("empty backgrounds", 2),
    "White textured coat finish clean seamless building wall texture.jpg": ("empty backgrounds", 2),
    "Beachrocks - Flickr - pinemikey.jpg": ("rocks", 2),
}
EXTRA_TRAINING = ["Green plastic", "Plastic containers in green", "Brown paper",
                  "Plastic flowers", "Artificial trees", "Palm (hand)", "Concrete textures"]
DRY_TRAINING = {name: ("dried foliage", 1) for name in (
    "Dried Leaves.jpg", "Dried leafs.jpg", "Dried and wet leaves.jpg",
    "Dried leaves.jpg", "Dried leaf.jpg", "Drying leaf.jpg", "Dry Leaves.jpg", "Dry Leaf.JPG")}


def named_photos(photos, split):
    candidates = []
    for title, (subtype, label) in photos.items():
        params = dict(action="query", titles="File:" + title, prop="imageinfo",
                      iiprop="url|extmetadata", iiurlwidth=384, format="json", formatversion=2)
        try:
            page = get(COMMONS, params=params).json()["query"]["pages"][0]
            info = page["imageinfo"][0]
            metadata = info["extmetadata"]
            license_name = metadata["LicenseShortName"]["value"]
            if not re.match(r"^(CC BY(?:-SA)? [234]|CC0|Public domain)", license_name, re.I):
                print("Skipped unsupported license", title, license_name, flush=True)
                continue
            author = metadata.get("Artist", {}).get("value", "")
            candidates.append(dict(url=info["thumburl"], file=page["title"], label=label,
                group="commons:" + (author or str(page["pageid"])), subtype=subtype,
                source=info["descriptionurl"], license=license_name, attribution=author,
                license_url=metadata.get("LicenseUrl", {}).get("value", ""), split=split))
        except (KeyError, ValueError, OSError) as error:
            print("Challenge unavailable:", title, error, flush=True)
    return candidates


def acquire():
    (ROOT / "images").mkdir(parents=True, exist_ok=True)
    candidates = named_photos(PHOTOS, "challenge")
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = [row for row in pool.map(download, candidates) if row is not None]
    print("Acquired", len(rows), "challenge images", flush=True)
    (ROOT / "challenge.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(commons, category, 18) for category in EXTRA_TRAINING]
        extra = named_photos(DRY_TRAINING, "train")
        for future in futures:
            try:
                extra.extend(future.result())
            except (ValueError, OSError) as error:
                print("Optional source unavailable:", error, flush=True)
        extra = [row for row in pool.map(download, extra) if row is not None]
    print("Acquired", len(extra), "extra training candidates", flush=True)
    (ROOT / "extra.json").write_text(json.dumps(extra, indent=2, ensure_ascii=False), encoding="utf-8")


def merge():
    main = ROOT / "manifest.json"
    training = [row for row in json.loads(main.read_text(encoding="utf-8")) if row["split"] != "challenge"]
    alternative = json.loads((ROOT / "challenge.json").read_text(encoding="utf-8"))
    groups = {row["group"] for row in alternative}
    hashes = [row.pop("phash") for row in alternative]
    retained = []
    signatures = hashes.copy()
    for row in training:
        if row["group"] in groups:
            continue
        with Image.open(ROOT / row["path"]) as image:
            signature = int(str(imagehash.phash(image)), 16)
        if all((signature ^ previous).bit_count() > 5 for previous in hashes):
            retained.append(row)
            signatures.append(signature)
    split_groups = {}
    for row in retained:
        if row["group"].startswith("med:"):
            row["group"] = re.sub(r":\d+$", "", row["group"])
        split_groups.setdefault(row["group"], []).append(row)
    assignments = assign(split_groups, retained)
    for row in retained:
        row["split"] = assignments[row["group"]]
    reserved = groups | {row["group"] for row in retained if row["split"] != "train"}
    extra_path = ROOT / "extra.json"
    if extra_path.exists():
        for row in json.loads(extra_path.read_text(encoding="utf-8")):
            signature = row.pop("phash")
            if row["group"] in reserved or any((signature ^ previous).bit_count() <= 5 for previous in signatures):
                continue
            row["split"] = "train"
            retained.append(row)
            signatures.append(signature)
    main.write_text(json.dumps(retained + alternative, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Split manifest:", len(retained), "train/validation/test images and", len(alternative), "challenge images", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    merge() if args.merge else acquire()

