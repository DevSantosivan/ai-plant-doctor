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
groups = ["healthy leaves", "dry leaves", "dried tomato leaves", "healthy tomato leaves", "wilted foliage",
          "field healthy (sunflower)", "field wilt (sunflower)", "dry brown leaves", "yellow leaves", "green plastic",
          "brown paper", "artificial foliage", "rocks", "hands", "empty backgrounds"]
for name in groups:
    rows = [row for row in predictions if row["subtype"] == name and
            ((name in groups[:7] and row["split"] == "test") or row["split"] == "challenge")]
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
    "", "## Threshold policy note", "",
]
policy = json.loads((ROOT / "runs" / "thresholds.json").read_text(encoding="utf-8"))
auto_dry = policy["automatic"][1]
chosen = policy["dryThreshold"]
at_chosen = next((point for point in policy["curve"] if point["threshold"] == chosen), None)
at_auto = next((point for point in policy["curve"] if point["threshold"] == auto_dry), None)
at_55 = next((point for point in policy["curve"] if point["threshold"] == 0.55), None)
lines.append(f"- Healthy Leaf and Not a Leaf keep their automatically selected thresholds "
             f"({pct(policy['automatic'][0])} and {pct(policy['automatic'][2])}).")
sliver = at_auto is not None and at_auto["predicted"] < 15
lines.append(f"- The automatic rule for Dry/Wilted Leaf (first scanned threshold with ≥5 validation samples and "
             f"precision ≥0.80, else 0.99) returned **{pct(auto_dry)}**"
             + (f", met on {at_auto['predicted']} dry predictions ({at_auto['correct']} correct, "
                f"precision {pct(at_auto['precision'])})"
                + (", a sliver of the validation dry predictions and the same pattern that left 0 of 70 test "
                   "dry-leaf photos accepted in v2." if sliver else
                   f" — a broad sample of the {policy['curve'][0]['predicted']} dry predictions at the lowest "
                   "scanned threshold."
                   if at_auto['precision'] is not None and at_auto['precision'] >= 0.80 else
                   ", so the 0.80 bar was not met.")
                if at_auto else ".") )
if policy.get("dryOverrideUsed"):
    lines.append(f"- **Documented override (class 1 only): {pct(chosen)}** — the highest validation threshold that "
                 f"still yields ≥5 dry samples with precision ≥0.65"
                 + (f" (validation: {at_chosen['predicted']} samples, {at_chosen['correct']} correct, "
                    f"precision {pct(at_chosen['precision'])})" if at_chosen and at_chosen["precision"] is not None else "")
                 + ". The automatic 0.80 bar was not met, so the override applies.")
else:
    lines.append(f"- **Adopted threshold: {pct(chosen)}** — the automatic 0.80 bar was met on validation, so the "
                 f"documented override (highest threshold with ≥5 dry samples and precision ≥0.65, fallback 0.675) "
                 f"was not triggered and the automatic value stands.")
lines.append("- Rationale and trade-off: a 0.99 bar (the old fallback) rejected nearly every genuine dried leaf "
             "and made the app answer \"Unable to classify\" for real dry leaves. Lowering the bar accepts more of "
             "them but also accepts some incorrect dry verdicts that the higher bar would have withheld; "
             "healthy and non-leaf thresholds are unchanged.")
lines.append("- A dried-leaf photo predicted Dry/Wilted with confidence just below the override bar "
             "(for example 55%) is still answered \"Uncertain / Rescan\" — it is shown, but not claimed as a verdict."
             if chosen > 0.55 else
             "- A dried-leaf photo predicted Dry/Wilted at 55% confidence is now accepted as a verdict.")
if at_55 and at_55["predicted"]:
    lines.append(f"- For reference, validation precision for dry predictions at a 0.55 threshold would be "
                 f"{pct(at_55['precision'])} ({at_55['correct']} of {at_55['predicted']} samples) — "
                 + ("above the 0.80 acceptance bar."
                    if at_55["precision"] is not None and at_55["precision"] >= 0.80 else
                    "too unreliable to present as a confident verdict."))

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

