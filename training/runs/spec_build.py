"""v6 framing probe: reproduce the upload-observation mismatch (user photo evidence).

Photo 2 (failing): large blade fills ~75-85% of a portrait specimen photo, narrow white
margins, stem run-off -> the old browser centre-crop sees edge-to-edge blade texture
(the dry close-up domain); the training squash sees the whole specimen with margins.
Photo 1 (passing): small diagonal leaf at ~40% fill with lots of white -> both framings
see the whole specimen.

For each held-out test healthy leaf with a clean chroma key, paste the cutout on
  - a 384x512 white canvas at 85% of canvas height (portrait specimen), and
  - a 512x384 white canvas at 40% fill (small specimen),
then emit BOTH framings as 384x384 frames:
  <kind>-crop   central 384x384 of the canvas (old upload framing: centre square crop)
  <kind>-squash whole canvas resized to 384x384 (training framing: full squash)
Real Commons white-background photos (diag-cache, native aspect) are added in both
framings as commons-crop / commons-squash. Nothing here enters the training manifest.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diag_build import clean_mask, green_mask  # noqa: E402
from prepare import get  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RUNS = Path(__file__).resolve().parent
API = "https://commons.wikimedia.org/w/api.php"


def paste(canvas, source, mask, center, target_longest, max_w, max_h):
    """Paste the chroma-keyed leaf centred on (center) with bbox longest side ~ target_longest."""
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    width, height = x1 - x0, y1 - y0
    scale = min(target_longest / max(width, height), max_w / width, max_h / height)
    w, h = max(1, int(width * scale)), max(1, int(height * scale))
    crop = source.crop((x0, y0, x1, y1)).resize((w, h), Image.Resampling.BILINEAR)
    alpha = clean_mask(mask[y0:y1, x0:x1]).resize((w, h), Image.Resampling.BILINEAR)
    canvas.paste(crop, (center[0] - w // 2, center[1] - h // 2), alpha)
    return canvas


def framing_frames(canvas):
    """Emit (crop, squash) 384x384 frames for a canvas of any aspect.

    crop   = central min-side square, like the old upload path (centre crop then resize);
    squash = the whole canvas resized to a square, like train.py's decode (aspect ignored).
    ImageOps.fit must NOT be used here: it centre-crops, which would make squash == crop.
    """
    width, height = canvas.size
    side = min(width, height)
    crop = canvas.crop(((width - side) // 2, (height - side) // 2,
                        (width + side) // 2, (height + side) // 2))
    crop = crop.resize((384, 384), Image.Resampling.BILINEAR)
    squash = canvas.resize((384, 384), Image.Resampling.BILINEAR)
    return crop, squash


def commons_native():
    """Real Commons white-background photos at native aspect, both framings.

    Re-queries the v5 searches to recover the thumburl -> sha256 cache mapping, then
    reuses only the cache files behind the 39 photos that passed the v5 filters
    (recorded in diag-whitebg.json), so no new downloads or filter drift.
    """
    kept = {frame["name"] for frame in json.loads((RUNS / "diag-whitebg.json").read_text(encoding="utf-8"))
            if frame["kind"] == "commons-white"}
    searches = ["leaf white background filetype:bitmap", "green leaves white background filetype:bitmap",
                "leaf on white background filetype:bitmap"]
    titles = []
    for query in searches:
        params = dict(action="query", generator="search", gsrsearch=query, gsrnamespace=6, gsrlimit=40,
                      prop="imageinfo", iiprop="url", iiurlwidth=384, format="json", formatversion=2)
        data = get(API, params=params).json()
        titles += [page["title"] for page in data.get("query", {}).get("pages", [])
                   if page["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
    params = dict(action="query", generator="categorymembers", gcmtitle="Category:Leaves on white background",
                  gcmtype="file", gcmlimit=50, prop="imageinfo", iiprop="url", iiurlwidth=384,
                  format="json", formatversion=2)
    data = get(API, params=params).json()
    titles += [page["title"] for page in data.get("query", {}).get("pages", [])
               if page["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
    frames, seen = [], set()
    for title in dict.fromkeys(titles):
        if title in kept and title not in seen:
            seen.add(title)
            info = get(API, params=dict(action="query", titles=title, prop="imageinfo",
                                        iiprop="url", iiurlwidth=384, format="json", formatversion=2)).json()
            pages = info.get("query", {}).get("pages", [])
            url = (pages[0].get("imageinfo") or [{}])[0].get("thumburl") if pages else None
            if not url:
                continue
            cache = RUNS / "diag-cache" / (hashlib.sha256(url.encode()).hexdigest()[:20] + ".jpg")
            if not cache.exists():
                continue
            with Image.open(cache) as image:
                native = image.convert("RGB")
            crop, squash = framing_frames(native)
            frames += [dict(kind="commons-crop", name=title, image=crop),
                       dict(kind="commons-squash", name=title, image=squash)]
    print(f"commons native-aspect frames: {len(frames)} from {len(seen)} cached photos")
    return frames


def main():
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    test_healthy = [row for row in manifest if row["split"] == "test" and row["label"] == 0]
    frames, skipped = [], 0
    for row in test_healthy:
        with Image.open(DATA / row["path"]) as image:
            image = image.convert("RGB")
        mask = green_mask(image)
        coverage = float(mask.mean())
        if not (0.06 <= coverage <= 0.90):
            skipped += 1
            continue
        # Portrait specimen (photo 2): blade 85% of the 512px canvas height.
        portrait = paste(Image.new("RGB", (384, 512), (255, 255, 255)), image, mask,
                         (192, 256), int(512 * .85), 376, 500)
        # Small specimen (photo 1): leaf 40% of the 384px canvas height.
        wide = paste(Image.new("RGB", (512, 384), (255, 255, 255)), image, mask,
                     (256, 192), int(384 * .40), 500, 376)
        if portrait is not None:
            crop, squash = framing_frames(portrait)
            frames += [dict(kind="tall85-crop", name=row["path"], image=crop, leaf=round(coverage, 2)),
                       dict(kind="tall85-squash", name=row["path"], image=squash, leaf=round(coverage, 2))]
        if wide is not None:
            crop, squash = framing_frames(wide)
            frames += [dict(kind="wide40-crop", name=row["path"], image=crop, leaf=round(coverage, 2)),
                       dict(kind="wide40-squash", name=row["path"], image=squash, leaf=round(coverage, 2))]
    print(f"specimen frames: {len(frames)} from {len(test_healthy)} test healthy leaves (skipped {skipped})")
    frames += commons_native()
    with (RUNS / "diag-spec.rgb").open("wb") as stream:
        for frame in frames:
            stream.write(np.asarray(frame["image"], dtype=np.uint8).tobytes())
    payload = [dict(kind=frame["kind"], name=frame["name"], leaf=frame.get("leaf")) for frame in frames]
    (RUNS / "diag-spec.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"wrote {len(frames)} frames to diag-spec.rgb / diag-spec.json")


if __name__ == "__main__":
    main()
