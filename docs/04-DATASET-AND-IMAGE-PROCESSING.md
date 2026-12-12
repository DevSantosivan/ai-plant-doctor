# 04 · Dataset and image processing

## Saan galing ang labels?

| Source and license | Actual use |
| --- | --- |
| [Medicinal Plant Leaf Health v1](https://doi.org/10.17632/89rfgtxbdc.1), CC BY 4.0 | Publisher folders with Healthy or Dried. Dried subset is aloe. Other disease/chlorotic classes are outside the mapping. |
| [Soybean Leaf Wilt](https://doi.org/10.5281/zenodo.8256382), CC BY 4.0 | CSV expert ratings. 0 is the least-wilted comparator mapped to Healthy. 3–4 map to Dry/Wilted; 1–2 are omitted. |
| [RoseLeafSet v3](https://doi.org/10.17632/9g668bfhy5.3), CC BY 4.0 | Healthy and dry rose images from publisher's processed unaugmented archive, train only. |
| [Medicinal Leaf Dataset v1](https://doi.org/10.17632/k8m93ft9kk.1), CC BY 4.0 | Healthy mature aloe and onion publisher selections, train only. |
| [Centella Asiatica v2](https://doi.org/10.17632/hrx2kgphy5.2), CC BY 4.0 | Labeled single healthy and dried leaves, validation only. |
| [Wikimedia Commons](https://commons.wikimedia.org/), per-file CC BY, CC BY-SA, CC0 or public domain | Category-based non-leaf objects, supplemental dried examples, and individual challenge photos. File-level credit is in [provenance](../training/provenance.json). |

The frozen manifest has **1,644 distinct paths**, and I verified zero missing files for those paths and zero split overlap by recorded group ID. This is a check on the manifest keys, not proof of independent biological specimens. Additional files may exist in images/ without being part of training.

| Split | Healthy (0) | Dry/Wilted (1) | Not a Leaf (2) | Unlabeled | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 587 | 335 | 320 | 0 | 1,242 |
| Validation | 121 | 57 | 46 | 0 | 224 |
| Test | 82 | 34 | 46 | 0 | 162 |
| Challenge | 0 | 3 | 11 | 2 | 16 |
| All | 790 | 429 | 423 | 2 | 1,644 |

## Reading the acquisition code

[training/prepare.py, lines 36–94](../training/prepare.py#L36) makes a Requests session per thread with retry policy. RemoteArchive asks for the last 65,536 bytes and expects HTTP 206. This gives the ZIP tail and size. seek/tell track virtual position in the ZIP. read serves bytes from cached tail where possible, otherwise fetches the exact byte range and validates Content-Range. zipfile treats it like a file, kaya selected members lang ang kukunin. open_archive can use the already-present soybean ZIP at training/data/soy.zip. A source outage may reduce the catalog.

**Exact label mapping and Commons acquisition** from [prepare.py:97](../training/prepare.py#L97):

```python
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
        for row in matching[::max(1, len(matching) // 24)]:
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
```

- In medicinal(), list JPG/JPEG/PNG members. For each path, take the parent directory. Case-insensitive word matches convert dried → 1, healthy → 0. Anything unmatched is excluded. The guard checks usable labels. Natural numeric sorting and the stride sample each folder. The dict records source, group, subtype, and license.
- In soybean(), DictReader maps CSV column names. A basename lookup resolves fullID to its archive member. Filtering 0, 3, 4 and joining filenames rejects unused/unmatched rows. Grouping uses treatment_camera; sampling strides through sorted names. Both labels from the same camera retain one split group.
- In commons(), query the category and request image URL plus extmetadata. field() reads the metadata safely. The regex admits supported free-license families; extension and thumbnail checks filter inputs. Non-leaf rows are labeled 2 by category, so these are **weak labels**. Artist, or page ID fallback, groups samples. Continuation handles a second API page, and a seeded shuffle precedes the limit.

**Exact download, dedup and split code** from [prepare.py:175](../training/prepare.py#L175):

```python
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
        tasks = [pool.submit(medicinal), pool.submit(soybean)]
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

```

- SHA-256 of source plus filename gives a stable local destination. Existing paths can be reused. An archive row uses a thread-local ZIP handle, while a URL row uses Requests.
- Image.open decodes bytes via Pillow. exif_transpose corrects orientation, convert('RGB') drops extra channels or expands grayscale, and ImageOps.fit center-crops/resizes to 384 × 384 using bilinear resampling. A temporary .part and replace publish the JPEG atomically. quality=90 applies here; the browser records use .88 in a separate path.
- image.load forces decode even for cached files. pHash here is a visual signature, separate from the SHA-256 filename. Handled I/O, HTTP, or value errors print Skipped and yield None. Corrupt cached images can be skipped without being deleted.
- assign shuffles sorted group IDs with seed 722, processes larger groups first, scores candidate buckets against per-class targets 70/15/15, updates counts, and assigns an entire group to one split. Final counts differ after enrichment and calibration.
- prepare submits source tasks, catches supported catalog failures, optionally filters cached files, then runs download concurrently. XOR plus bit_count compares visual signatures; distance ≤5 drops near-duplicates. Yellow challenge-only rows use label None. The final checks require five of each class per main split and replace the manifest via a temporary file.
- [challenges.py:60](../training/challenges.py#L60) acquires individually named challenge photos and optional extras. [merge:80](../training/challenges.py#L80) removes challenge groups/near-duplicates from the main splits, reassigns remaining groups, and inserts eligible extras only into train. [enrich.py:46](../training/enrich.py#L46) adds rose, narrow healthy leaves and dead-leaf category photos after group/pHash checks. [calibration.py:16](../training/calibration.py#L16) samples 36 healthy and 36 dried candidates deterministically, then [merge:34](../training/calibration.py#L34) adds only non-near-duplicate validation rows; 71 Centella images were retained in the final run, derived from the validation count increase from 153 to 224.

## Training image versus live image

| Operation | Training path | Browser path |
| --- | --- | --- |
| Source | Publisher ZIP/thumbnail → Pillow | Video or image upload → HTML Canvas |
| Square | Center fit to 384² | Live center square uses .85 × smaller dimension. Upload uses full smaller dimension; both draw to 384². |
| RGB and resize | decode_jpeg(channels=3); tf.image.resize to 128² | tf.browser.fromPixels defaults to RGB; resizeBilinear to 128² |
| Tensor shape | Batch of up to 24 × 128 × 128 × 3 | 128 × 128 × 3 becomes 1 × 128 × 128 × 3 |
| Pixel scale | RGB float from resize, approx 0–255 | float32 RGB values approx 0–255 passed to TFJS graph |
| Normalize | MobileNetV3Small internal preprocessing rescales to approx −1 to 1 | Frozen graph includes the same preprocessing, no duplicate frontend /255 |
| Augment | Horizontal flip, rotation, zoom, contrast, brightness in train graph | No augmentation in the exported inference graph |
| Features | Learned CNN filters and global average pooling | Same frozen features and Dense/softmax head |

Actual pipeline code in [train.py:28](../training/train.py#L28):

```python
def dataset(rows, shuffle=False, grayscale=False):
    paths = [str(DATA / row["path"]) for row in rows]
    labels = [0 if row["label"] is None else row["label"] for row in rows]
    data = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        data = data.shuffle(len(paths), seed=SEED)

    def decode(path, label):
        pixels = tf.io.decode_jpeg(tf.io.read_file(path), channels=3)
        if grayscale:
            pixels = tf.image.grayscale_to_rgb(tf.image.rgb_to_grayscale(pixels))
        return tf.image.resize(pixels, [SIZE, SIZE]), label

    return data.map(decode, num_parallel_calls=4).batch(24).prefetch(1)
```

paths resolves prepared images; labels builds integer IDs. The None → 0 value is a placeholder to batch unlabeled challenge images and is not used as truth in the challenge report. from_tensor_slices pairs paths/labels. shuffle randomizes training examples. decode reads bytes and yields RGB plus the same label. The optional grayscale branch is for evaluation, expands back to three channels, and is not a scanner mode. map decodes in workers; batch groups examples; prefetch overlaps the next batch.

Exact browser source and shape-by-shape explanation are in [camera and inference](08-LIVE-CAMERA-AND-INFERENCE.md); augmentation and learned layers are in [training](05-AI-MODEL-TRAINING.md).

## Bias and limits

Photos are collected from reference sources. No separate synthetic labeled dataset is evidenced. Augmentation creates transformed training views of real photos; the Playwright fixture replays one real held-out photo. Artificial foliage photos are real photographs of test objects. Possible shortcuts include background, species, camera angle, lighting, dry vs visibly wilted source differences, and incidental plants in Commons categories. pHash and group splits reduce near-duplicate leakage within the recorded scheme; absent specimen identities and visually different views still limit guarantees. Layer activations can encode features automatically, but the repo offers no proof that a particular prediction relied on a particular leaf feature.