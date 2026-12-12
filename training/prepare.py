import csv
import argparse
import hashlib
import io
import json
import random
import re
import threading
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import imagehash
import requests
from PIL import Image, ImageOps
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent / "data"
MED = "https://data.mendeley.com/public-files/datasets/89rfgtxbdc/files/43fc7b1c-1de1-4ae5-9b89-50634863667a/file_downloaded"
TOMATO = "https://www.kaggle.com/api/v1/datasets/download/paulrosero/tomato-leaf-illness-detection"
SUN = "https://data.mendeley.com/public-files/datasets/c5mxmfmprt/files/fc044597-72fb-49c2-b3eb-c9eb78253f33/file_downloaded"
SOY = "https://zenodo.org/api/records/8256382/files/"
SOY_ARCHIVE = SOY + "full_data.zip/content"
COMMONS = "https://commons.wikimedia.org/w/api.php"
NEGATIVES = ["Plastic bottle caps", "Plastic bottles", "Green plastic objects", "Kraft paper",
             "Paper bags", "Rocks", "Pebbles", "Human hands", "Hands with palms facing up",
             "Walls", "Wooden tables", "Artificial plants", "Artificial leaves"]
CHALLENGE = {"Green plastic objects": "green plastic", "Kraft paper": "brown paper",
             "Artificial leaves": "artificial leaves", "Artificial plants": "artificial plants",
             "Pebbles": "rocks", "Human hands": "hands", "Walls": "backgrounds",
             "Autumn leaves in yellow": "yellow leaves"}
LOCAL = threading.local()


def session():
    if not hasattr(LOCAL, "session"):
        LOCAL.session = requests.Session()
        LOCAL.session.headers["User-Agent"] = "AIPlantDoctor/1.0 (educational data acquisition; Python requests)"
        LOCAL.session.mount("https://", HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1,
                            status_forcelist=[429, 500, 502, 503, 504])))
    return LOCAL.session


class RemoteArchive(io.RawIOBase):
    """Read selected ZIP members without downloading multi-gigabyte archives."""
    def __init__(self, url):
        self.url = url
        response = session().get(url, headers={"Range": "bytes=-65536"}, stream=True, timeout=30)
        with response:
            response.raise_for_status()
            if response.status_code != 206:
                raise IOError("Publisher did not provide a byte range")
            self.size = int(response.headers["Content-Range"].split("/")[-1])
            self.tail = response.content
        self.position = 0

    def seek(self, offset, whence=0):
        self.position = [0, self.position, self.size][whence] + offset
        return self.position

    def tell(self):
        return self.position

    def read(self, count=-1):
        start = self.position
        stop = self.size if count < 0 else min(self.size, start + count)
        if start >= stop:
            return b""
        if start >= self.size - len(self.tail):
            data = self.tail[start - self.size + len(self.tail):stop - self.size + len(self.tail)]
        else:
            expected = f"bytes {start}-{stop - 1}/{self.size}"
            response = session().get(self.url, headers={"Range": f"bytes={start}-{stop - 1}"}, stream=True, timeout=45)
            with response:
                response.raise_for_status()
                if response.headers.get("Content-Range") != expected:
                    raise IOError(f"Unexpected archive range: {response.headers.get('Content-Range')}, wanted {expected}")
                data = response.content
        self.position += len(data)
        return data


def get(url, **kwargs):
    response = session().get(url, timeout=45, **kwargs)
    response.raise_for_status()
    return response


ARCHIVE_CACHE = {SOY_ARCHIVE: "soy.zip", TOMATO: "tomato.zip"}


def open_archive(url):
    cache = ARCHIVE_CACHE.get(url)
    if cache and (ROOT / cache).exists():
        return ZipFile(ROOT / cache)
    return ZipFile(RemoteArchive(url))


def medicinal():
    with ZipFile(RemoteArchive(MED)) as archive:
        candidates = [name for name in archive.namelist()
                      if PurePosixPath(name).suffix.lower() in (".jpg", ".jpeg", ".png")]
    groups = {}
    for name in candidates:
        parent = PurePosixPath(name).parent.as_posix()
        condition = parent.casefold()
        label = 1 if re.search(r"\bdried\b", condition) else 0 if re.search(r"\bhealthy\b", condition) else None
        if label is not None:
            groups.setdefault((parent, label), []).append(name)
    if not groups or not any(label == 1 for _, label in groups):
        raise ValueError(f"Publisher folder labels could not be mapped: {candidates[:10]}")
    rows = []
    for (parent, label), paths in sorted(groups.items()):
        paths = sorted(paths, key=lambda path: [int(piece) if piece.isdigit() else piece.casefold()
                                               for piece in re.split(r"(\d+)", path)])
        stride = max(1, len(paths) // 65)
        for n in range(0, len(paths), stride):
            name = paths[n]
            rows.append(dict(archive=MED, file=name, label=label, group=f"med:{parent}",
                             subtype="dry leaves" if label else "healthy leaves", source="Mendeley 89rfgtxbdc v1",
                             license="CC BY 4.0", attribution="Hossan, Sagor, Hasan and Assaduzzaman"))
    return rows


def tomato():
    """Close-up dried and healthy tomato leaves from a Raspberry Pi camera (Kaggle, CC0)."""
    local = ROOT / ARCHIVE_CACHE[TOMATO]
    if not local.exists():
        print("Downloading Kaggle tomato archive", flush=True)
        with get(TOMATO, stream=True) as response:
            response.raise_for_status()
            with local.open("wb") as stream:
                for chunk in response.iter_content(1 << 20):
                    stream.write(chunk)
    with ZipFile(local) as archive:
        names = [name for name in archive.namelist()
                 if PurePosixPath(name).parent.name in ("dried_leaves", "healthy_leaves")
                 and PurePosixPath(name).suffix.lower() in (".jpg", ".jpeg", ".png")]
    return [dict(archive=TOMATO, file=name, label=1 if PurePosixPath(name).parent.name == "dried_leaves" else 0,
                 group="tom:" + PurePosixPath(name).stem,
                 subtype="dried tomato leaves" if PurePosixPath(name).parent.name == "dried_leaves"
                 else "healthy tomato leaves",
                 source="Kaggle tomato-leaf-illness-detection (paulrosero)",
                 license="CC0 Public Domain", attribution="Paul Rosero")
            for name in sorted(names)]


def sunflower():
    with ZipFile(RemoteArchive(SUN)) as archive:
        names = archive.namelist()
    rows = []
    for folder, label, subtype, cap in [("Sunflower Leaf Original/Wilted Leaves", 1, "field wilt (sunflower)", None),
                                        ("Sunflower Leaf Original/Healthy", 0, "field healthy (sunflower)", 120)]:
        paths = [name for name in names
                 if PurePosixPath(name).parent.as_posix() == folder
                 and name.lower().endswith((".jpg", ".jpeg", ".png"))]
        if cap is not None:
            paths = random.Random(722).sample(paths, min(cap, len(paths)))
        for name in paths:
            rows.append(dict(archive=SUN, file=name, label=label, group="sun:" + PurePosixPath(name).stem,
                             subtype=subtype, source="Mendeley Sunflower Leaf Disease Image Dataset v1 (c5mxmfmprt)",
                             license="CC BY 4.0", attribution="Jibon, Ayon and Sultana"))
    return rows


def soybean():
    rows = list(csv.DictReader(io.StringIO(get(SOY + "dataAnns_goodFiles.csv/content").text)))
    url = SOY_ARCHIVE
    with open_archive(url) as archive:
        names = {PurePosixPath(name).name: name for name in archive.namelist()}
    groups = {}
    for row in rows:
        score = int(row["Annotation"])
        if score in (0, 3, 4) and row["fullID"] in names:
            groups.setdefault((row["treatment_camera"], int(score >= 3)), []).append(row)
    items = []
    for (group, label), matching in sorted(groups.items()):
        matching = sorted(matching, key=lambda row: row["fullID"])
        for row in matching[::max(1, len(matching) // 60)]:
            items.append(dict(archive=url, file=names[row["fullID"]], label=label, group="soy:" + group,
                              subtype="wilted foliage" if label else "least-wilted foliage",
                              source="Zenodo 8256382", license="CC BY 4.0",
                              attribution="Study of Leaf Wilt in Soybean Plants", original_annotation=row["Annotation"]))
    if not items:
        raise ValueError("Soybean annotation filenames did not match the archive")
    return items


def commons(category, limit=35):
    params = dict(action="query", generator="categorymembers", gcmtitle="Category:" + category,
                  gcmtype="file", gcmlimit="100", prop="imageinfo", iiprop="url|extmetadata",
                  iiurlwidth=384, format="json", formatversion=2)
    result = []
    for _ in range(2):
        data = get(COMMONS, params=params).json()
        for page in data.get("query", {}).get("pages", []):
            info = page.get("imageinfo", [{}])[0]
            metadata = info.get("extmetadata", {})
            def field(name):
                return metadata.get(name, {}).get("value", "")
            license_name = field("LicenseShortName")
            author = field("Artist")
            if not re.match(r"^(CC BY(?:-SA)? [234]|CC0|Public domain)", license_name, re.I):
                continue
            if not info.get("thumburl") or not re.search(r"\.(png|jpe?g)$", page["title"], re.I):
                continue
            result.append(dict(url=info["thumburl"], file=page["title"], label=2, group="commons:" + (author or str(page["pageid"])),
                               subtype=CHALLENGE.get(category, category), source=info["descriptionurl"],
                               license=license_name, attribution=author, license_url=field("LicenseUrl"),
                               challenge_only=category == "Autumn leaves in yellow"))
        if len(result) >= limit or "continue" not in data:
            break
        params.update(data["continue"])
    random.Random(category).shuffle(result)
    return result[:limit]


def download(row):
    stem = hashlib.sha256((row["source"] + row["file"]).encode()).hexdigest()[:20]
    dest = ROOT / "images" / (stem + ".jpg")
    try:
        if not dest.exists():
            if "archive" in row:
                caches = getattr(LOCAL, "archives", {})
                if row["archive"] not in caches:
                    caches[row["archive"]] = open_archive(row["archive"])
                    LOCAL.archives = caches
                content = caches[row["archive"]].read(row["file"])
            else:
                content = get(row["url"]).content
            with Image.open(io.BytesIO(content)) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image = ImageOps.fit(image, (384, 384), method=Image.Resampling.BILINEAR)
                with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".part", delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                try:
                    image.save(temporary_path, format="JPEG", quality=90)
                    temporary_path.replace(dest)
                finally:
                    temporary_path.unlink(missing_ok=True)
        with Image.open(dest) as image:
            image.load()
            row["phash"] = int(str(imagehash.phash(image)), 16)
        row["path"] = dest.relative_to(ROOT).as_posix()
        return row
    except (OSError, requests.RequestException, ValueError) as error:
        print("Skipped", row["file"], str(error), flush=True)
        return None


def assign(groups, rows):
    ordered = sorted(groups)
    rng = random.Random(722)
    rng.shuffle(ordered)
    targets = [.7, .15, .15]
    totals = Counter(row["label"] for row in rows)
    counts = [Counter() for _ in targets]
    output = {}
    ordered.sort(key=lambda group: -len(groups[group]))
    for group in ordered:
        labels = Counter(row["label"] for row in groups[group])
        index = min(range(3), key=lambda i: sum(
            labels[c] * (counts[i][c] + labels[c] / 2) / max(1, totals[c] * targets[i])
            for c in labels))
        counts[index].update(labels)
        output[group] = ("train", "validation", "test")[index]
    return output


def prepare(cached_leaves=False, cached_only=False):
    (ROOT / "images").mkdir(parents=True, exist_ok=True)
    rows = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = [pool.submit(medicinal), pool.submit(soybean), pool.submit(sunflower), pool.submit(tomato)]
        tasks += [pool.submit(commons, category) for category in NEGATIVES + ["Autumn leaves in yellow"]]
        for task in tasks:
            try:
                items = task.result()
                print("Cataloged", len(items), items[0]["source"] if items else "", flush=True)
                rows.extend(items)
            except (OSError, ValueError, requests.RequestException) as error:
                print("Source unavailable:", error, flush=True)
        if cached_only:
            rows = [row for row in rows if cached_image(row)]
        elif cached_leaves:
            rows = [row for row in rows if "archive" not in row or cached_image(row)]
        valid = [row for row in pool.map(download, rows) if row is not None]
    seen = []
    unique = []
    for row in valid:
        signature = row.pop("phash")
        if any((previous ^ signature).bit_count() <= 5 for previous in seen):
            continue
        seen.append(signature)
        unique.append(row)
    groups = {}
    for row in unique:
        if not row.get("challenge_only"):
            groups.setdefault(row["group"], []).append(row)
    assigned = assign(groups, [row for group in groups.values() for row in group])
    for row in unique:
        row["split"] = "challenge" if row.get("challenge_only") else assigned[row["group"]]
        if row.get("challenge_only"):
            row["label"] = None
    counts = Counter((row["split"], row["label"]) for row in unique)
    print(counts, flush=True)
    for split in ("train", "validation", "test"):
        if any(counts[split, label] < 5 for label in range(3)):
            raise ValueError(f"Insufficient independently grouped samples in {split}: {counts}")
    temporary = ROOT / "manifest.tmp"
    temporary.write_text(json.dumps(unique, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(ROOT / "manifest.json")


def cached_image(row):
    stem = hashlib.sha256((row["source"] + row["file"]).encode()).hexdigest()[:20]
    return (ROOT / "images" / (stem + ".jpg")).exists()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cached-leaves", action="store_true",
                        help="Reuse already acquired publisher leaf images and acquire Commons photos.")
    parser.add_argument("--cached-only", action="store_true",
                        help="Build splits from images already downloaded, after refreshing publisher catalogs.")
    args = parser.parse_args()
    prepare(args.cached_leaves, args.cached_only)

