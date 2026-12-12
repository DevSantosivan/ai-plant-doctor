"""v5 diagnostic: KEY MEASUREMENT - does a green healthy leaf on a white background get called 'Healthy Leaf'?

Builds raw-RGB 384x384 frames (same format as training/runs/parity.rgb) from held-out test-split
healthy leaves composited onto white/green canvases, plus real Commons white-background leaf photos.
Nothing here enters the training manifest; this is a local measurement only.
"""
import hashlib
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RUNS = Path(__file__).resolve().parent
SIZE = 384
LABELS = ["Healthy Leaf", "Dry/Wilted Leaf", "Not a Leaf"]

sys.path.insert(0, str(ROOT / "training"))
from prepare import get, session  # noqa: E402


def green_mask(image):
    """Boolean mask of green leaf pixels (PIL HSV, H 0-255)."""
    hsv = np.array(image.convert("HSV"), dtype=np.uint8)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    return ((h >= 35) & (h <= 170) & (s >= 70) & (v >= 55))


def clean_mask(mask):
    alpha = Image.fromarray((mask * 255).astype(np.uint8), "L")
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    return alpha.filter(ImageFilter.GaussianBlur(1.2))


def composite(source, mask, canvas_rgb, fill):
    """Paste the chroma-keyed leaf centered on a SIZE canvas, leaf bbox longest side = fill * SIZE."""
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    target = int(SIZE * fill)
    scale = target / max(x1 - x0, y1 - y0)
    crop = source.crop((x0, y0, x1, y1))
    alpha = clean_mask(mask[y0:y1, x0:x1])
    width, height = max(1, int((x1 - x0) * scale)), max(1, int((y1 - y0) * scale))
    crop = crop.resize((width, height), Image.Resampling.BILINEAR)
    alpha = alpha.resize((width, height), Image.Resampling.BILINEAR)
    canvas = Image.new("RGB", (SIZE, SIZE), canvas_rgb)
    canvas.paste(crop, ((SIZE - width) // 2, (SIZE - height) // 2), alpha)
    return canvas


def border_bright_fraction(image, edge=0.08):
    pixels = np.array(image.convert("RGB"), dtype=float)
    height, width, _ = pixels.shape
    rows, cols = int(height * edge), int(width * edge)
    border = np.concatenate([pixels[:rows].reshape(-1, 3), pixels[-rows:].reshape(-1, 3),
                             pixels[:, :cols].reshape(-1, 3), pixels[:, -cols:].reshape(-1, 3)])
    return float((border.mean(axis=1) > 220).mean())


def commons_white_leaves(limit=40):
    """Real photos: Commons leaves photographed on white backgrounds (search + category)."""
    searches = ["leaf white background filetype:bitmap", "green leaves white background filetype:bitmap",
                "leaf on white background filetype:bitmap"]
    titles = []
    for query in searches:
        params = dict(action="query", generator="search", gsrsearch=query, gsrnamespace=6, gsrlimit=40,
                      prop="imageinfo", iiprop="url", iiurlwidth=SIZE, format="json", formatversion=2)
        data = get("https://commons.wikimedia.org/w/api.php", params=params).json()
        titles += [page["title"] for page in data.get("query", {}).get("pages", [])
                   if page["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
    params = dict(action="query", generator="categorymembers", gcmtitle="Category:Leaves on white background",
                  gcmtype="file", gcmlimit=50, prop="imageinfo", iiprop="url", iiurlwidth=SIZE,
                  format="json", formatversion=2)
    data = get("https://commons.wikimedia.org/w/api.php", params=params).json()
    titles += [page["title"] for page in data.get("query", {}).get("pages", [])
               if page["title"].lower().endswith((".jpg", ".jpeg", ".png"))]
    frames = []
    seen = set()
    for title in dict.fromkeys(titles):
        if len(frames) >= limit:
            break
        if title in seen:
            continue
        seen.add(title)
        info = get("https://commons.wikimedia.org/w/api.php", params=dict(
            action="query", titles=title, prop="imageinfo", iiprop="url", iiurlwidth=SIZE,
            format="json", formatversion=2)).json()
        pages = info.get("query", {}).get("pages", [])
        url = (pages[0].get("imageinfo") or [{}])[0].get("thumburl") if pages else None
        if not url:
            continue
        cache = RUNS / "diag-cache" / (hashlib.sha256(url.encode()).hexdigest()[:20] + ".jpg")
        cache.parent.mkdir(exist_ok=True)
        try:
            content = cache.read_bytes() if cache.exists() else get(url).content
            if not cache.exists():
                cache.write_bytes(content)
            with Image.open(io.BytesIO(content)) as image:
                image = ImageOps.fit(image.convert("RGB"), (SIZE, SIZE), method=Image.Resampling.BILINEAR)
        except Exception:
            continue
        bright = border_bright_fraction(image)
        mask = green_mask(image)
        coverage = float(mask.mean())
        if bright < 0.85 or not (0.05 <= coverage <= 0.85):
            continue
        frames.append(dict(kind="commons-white", name=title, image=image,
                           bright=round(bright, 2), leaf=round(coverage, 2)))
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
        for kind, canvas in [("white", (255, 255, 255)), ("green", (72, 98, 58))]:
            for fill in (0.65, 0.85):
                composite_image = composite(image, mask, canvas, fill)
                if composite_image is not None:
                    frames.append(dict(kind=f"{kind}{int(fill * 100)}", name=row["path"],
                                       image=composite_image, leaf=round(coverage, 2)))
    print(f"composite frames: {len(frames)} from {len(test_healthy)} test healthy leaves (skipped {skipped} poor keys)")
    real = commons_white_leaves()
    print(f"commons white-background leaf photos: {len(real)}")
    frames.extend(real)
    with (RUNS / "diag-whitebg.rgb").open("wb") as stream:
        for frame in frames:
            stream.write(np.asarray(frame["image"], dtype=np.uint8).tobytes())
    payload = [dict(kind=frame["kind"], name=frame["name"], leaf=frame.get("leaf")) for frame in frames]
    (RUNS / "diag-whitebg.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"wrote {len(frames)} frames to diag-whitebg.rgb / diag-whitebg.json")


if __name__ == "__main__":
    main()
