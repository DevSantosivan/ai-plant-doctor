"""Add labeled rose and dead-leaf photos without changing existing holdouts."""
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath

import imagehash
from PIL import Image

from prepare import ROOT, commons, download, open_archive

ROSE = "https://data.mendeley.com/public-files/datasets/9g668bfhy5/files/a3f2cdba-5052-49f0-82ef-968a082ba34f/file_downloaded"
MEDICINAL_HEALTHY = "https://data.mendeley.com/public-files/datasets/k8m93ft9kk/files/32261891-994e-4c79-abe4-9da5f1a1b0c6/file_downloaded"


def rose():
    with open_archive(ROSE) as archive:
        filenames = sorted(archive.namelist())
    rows = []
    for folder, label, subtype in [("Processed_DryLeaf", 1, "dry rose leaves"),
                                  ("Processed_HealthyLeaf", 0, "healthy rose leaves")]:
        matches = [name for name in filenames if PurePosixPath(name).parent.as_posix() == folder
                   and name.lower().endswith((".jpeg", ".jpg", ".png"))]
        selected = random.Random(722 + label).sample(matches, min(145, len(matches)))
        for name in sorted(selected):
            rows.append(dict(archive=ROSE, file=name, label=label, group="roseleafset:v3",
                             subtype=subtype, source="Mendeley RoseLeafSet v3 (9g668bfhy5)",
                             license="CC BY 4.0", attribution="Jinia, Rahman, Mojumdar and Bijoy"))
    return rows


def healthy_medicinal():
    with open_archive(MEDICINAL_HEALTHY) as archive:
        names = sorted(archive.namelist())
    rows = []
    for species, count in [("Aloe vera", 65), ("Allium cepa", 18)]:
        candidates = [name for name in names if PurePosixPath(name).parent.name.startswith(species)
                      and name.lower().endswith((".jpg", ".jpeg", ".png"))]
        for name in sorted(random.Random(812).sample(candidates, min(count, len(candidates)))):
            rows.append(dict(archive=MEDICINAL_HEALTHY, file=name, label=0, group="medicinal-healthy:k8m93ft9kk",
                             subtype=f"healthy {species} leaves", source="Mendeley Medicinal Leaf Dataset v1 (k8m93ft9kk)",
                             license="CC BY 4.0", attribution="Kazi, Jadhav and Shetiye"))
    return rows


def main():
    manifest = ROOT / "manifest.json"
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    reserved = {row["group"] for row in rows if row["split"] != "train"}
    signatures = []
    for row in rows:
        with Image.open(ROOT / row["path"]) as image:
            signatures.append(int(str(imagehash.phash(image)), 16))
    dead = commons("Dead leaves", 300)
    for row in dead:
        row["label"] = 1
        row["subtype"] = "dead leaves (Commons category)"
    wilting = []
    for category, limit, subtype in [("Wilting flowers", 60, "wilting flowers"),
                                     ("Withered plants", 25, "withered plants"),
                                     ("Decomposing leaves", 25, "decomposing leaves"),
                                     ("Dead potted plants", 10, "dead potted plants")]:
        for row in commons(category, limit):
            row["label"] = 1
            row["subtype"] = subtype
            wilting.append(row)
    candidates = rose() + dead + wilting + healthy_medicinal()
    print("Cataloged", len(candidates), "additional files", flush=True)
    with ThreadPoolExecutor(max_workers=10) as pool:
        downloaded = [row for row in pool.map(download, candidates) if row is not None]
    added = 0
    for row in downloaded:
        signature = row.pop("phash")
        if row["group"] in reserved or any((signature ^ previous).bit_count() <= 5 for previous in signatures):
            continue
        row["split"] = "train"
        rows.append(row)
        signatures.append(signature)
        added += 1
    manifest.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Added", added, "training photos with validation, test and challenge groups preserved.", flush=True)


if __name__ == "__main__":
    main()

