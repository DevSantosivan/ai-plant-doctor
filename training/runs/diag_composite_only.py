"""Composite-only diagnostic frames (white/green canvases) from held-out test healthy leaves.
Reuses diag_build functions; writes diag-composite.rgb/json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image

import diag_build as db

RUNS = Path(__file__).resolve().parent


def main():
    manifest = json.loads((db.DATA / "manifest.json").read_text(encoding="utf-8"))
    test_healthy = [row for row in manifest if row["split"] == "test" and row["label"] == 0]
    frames, skipped = [], 0
    for row in test_healthy:
        with Image.open(db.DATA / row["path"]) as image:
            image = image.convert("RGB")
        mask = db.green_mask(image)
        coverage = float(mask.mean())
        if not (0.06 <= coverage <= 0.90):
            skipped += 1
            continue
        for kind, canvas in [("white", (255, 255, 255)), ("green", (72, 98, 58))]:
            for fill in (0.65, 0.85):
                composite_image = db.composite(image, mask, canvas, fill)
                if composite_image is not None:
                    frames.append(dict(kind=f"{kind}{int(fill * 100)}", name=row["path"],
                                       image=composite_image, leaf=round(coverage, 2)))
    print(f"composite frames: {len(frames)} from {len(test_healthy)} test healthy leaves (skipped {skipped})")
    with (RUNS / "diag-composite.rgb").open("wb") as stream:
        for frame in frames:
            stream.write(np.asarray(frame["image"], dtype=np.uint8).tobytes())
    payload = [dict(kind=frame["kind"], name=frame["name"], leaf=frame["leaf"]) for frame in frames]
    (RUNS / "diag-composite.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"wrote {len(frames)} frames")


if __name__ == "__main__":
    main()
