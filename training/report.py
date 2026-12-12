"""Write the checked-in evaluation report from saved predictions and model metadata."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT.parent / "public" / "model" / "report.json"
info = json.loads(REPORT.read_text(encoding="utf-8"))
predictions = json.loads((ROOT / "runs" / "predictions.json").read_text(encoding="utf-8"))
provenance = json.loads((ROOT / "runs" / "provenance.json").read_text(encoding="utf-8"))


def pct(value):
    return "—" if value is None else f"{value:.1%}"


lines = [
    "# Model evaluation", "",
    f"Bundle **{info['version']}** uses {info['architecture']} at {info['input']} × {info['input']} pixels.",
    f"The local graph and weights total {info['size']:,} bytes.", "",
    "## Grouped held-out test", "",
    f"- Raw top-1 accuracy **{pct(info['accuracy'])}**.",
    f"- Prediction coverage at validation-derived thresholds **{pct(info['coverage'])}**.",
    f"- Accuracy among accepted predictions **{pct(info['acceptedAccuracy'])}**.",
    f"- Raw top-1 accuracy after converting the same test photos to grayscale **{pct(info['grayscaleAccuracy'])}**.",
    "",
    "| Class | Precision | Recall | F1 | Test support | Acceptance threshold |",
    "| --- | ---: | ---: | ---: | ---: | ---: |",
]
for metric, threshold in zip(info["classes"], info["thresholds"]):
    lines.append(f"| {metric['label']} | {pct(metric['precision'])} | {pct(metric['recall'])} | {pct(metric['f1'])} | {metric['support']} | {pct(threshold)} |")

lines += [
    "", "## Raw confusion matrix", "",
    "| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |",
    "| --- | ---: | ---: | ---: |",
]
for metric, row in zip(info["classes"], info["confusion"]):
    lines.append(f"| {metric['label']} | {' | '.join(str(value) for value in row)} |")

lines += [
    "", "## Split counts", "",
    "| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |",
    "| --- | ---: | ---: | ---: |",
]
for split, counts in info["counts"].items():
    lines.append(f"| {split} | {' | '.join(str(value) for value in counts)} |")

lines += [
    "", "## Held-out appearances and classroom lookalikes", "",
    "These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.", "",
    "| Photo group | Images | Correct raw class | Correct and accepted | Rescan |",
    "| --- | ---: | ---: | ---: | ---: |",
]
groups = ["healthy leaves", "dry leaves", "wilted foliage", "field healthy (sunflower)", "field wilt (sunflower)",
          "dry brown leaves", "yellow leaves", "green plastic",
          "brown paper", "artificial foliage", "rocks", "hands", "empty backgrounds"]
for name in groups:
    rows = [row for row in predictions if row["subtype"] == name and
            ((name in groups[:5] and row["split"] == "test") or row["split"] == "challenge")]
    known = [row for row in rows if row["actual"] is not None]
    correct = sum(row["actual"] == row["rawPrediction"] for row in known)
    accepted = sum(row["actual"] == row["rawPrediction"] and row["accepted"] for row in known)
    rejected = sum(not row["accepted"] for row in rows)
    lines.append(f"| {name} | {len(rows)} | {correct if known else '—'} | {accepted if known else '—'} | {rejected} |")

lines += [
    "", "| Challenge photograph | Actual | Raw prediction | Confidence | Result |",
    "| --- | --- | --- | ---: | --- |",
]
for row in predictions:
    if row["split"] != "challenge":
        continue
    lines.append(f"| [{row['subtype']}]({row['source']}) | {row['actual'] or '—'} | {row['rawPrediction']} | "
                 f"{pct(max(row['scores']))} | {row['rawPrediction'] if row['accepted'] else 'Uncertain / Rescan'} |")

lines += [
    "", "## Interpretation", "",
    "Prediction confidence is the model's highest class score. Thresholds were selected on validation data. "
    "Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. "
    "The grayscale check measures how the model behaves when color is removed from the same images.",
    "",
    "Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. "
    "Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. "
    "See [dataset sources and split policy](DATASETS.md).",
]
(ROOT / "EVALUATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
manifest = [{key: val for key, val in row.items() if key not in {"url", "archive"}} for row in provenance]
(ROOT / "provenance.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

