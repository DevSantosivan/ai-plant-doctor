"""Separate fit, score and export checkpoints for the classroom lessons."""
import argparse
import json
import shutil

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from train import BUNDLE, DATA, LABELS, RUNS, SEED, dataset, evaluate, tf, thresholds, train

MODEL = RUNS / "lab-inference.keras"


def read_rows():
    return json.loads((DATA / "manifest.json").read_text(encoding="utf8"))


def select(rows, split):
    return [row for row in rows if row["split"] == split]


def fit(rows, epochs, fine_tune_epochs):
    tf.keras.utils.set_random_seed(SEED)
    print("Training device:", tf.config.list_physical_devices("GPU") or "CPU", flush=True)
    for split in ("train", "validation", "test"):
        subset = select(rows, split)
        if any(sum(row["label"] == label for row in subset) < 5 for label in range(3)):
            raise ValueError(f"Need five usable photos per class in {split}")
    RUNS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "manifest.json", RUNS / "provenance.json")
    model = train(select(rows, "train"), select(rows, "validation"), epochs, fine_tune_epochs)
    model.save(MODEL)
    print("Saved:", MODEL)


def score(model, rows):
    test = select(rows, "test")
    truth = np.array([row["label"] for row in test])
    scores = model.predict(dataset(test), verbose=0)
    winners = scores.argmax(axis=1)
    print(classification_report(truth, winners, labels=range(3), target_names=LABELS, zero_division=0))
    print("Confusion matrix:", confusion_matrix(truth, winners, labels=range(3)).tolist())
    print("Raw test accuracy:", float((truth == winners).mean()))
    errors = np.flatnonzero(truth != winners)
    if len(errors):
        index = errors[0]
        print("Example error:", test[index]["path"], LABELS[truth[index]],
              "predicted", LABELS[winners[index]], "confidence", round(float(scores[index].max()), 3))


def bundle(model, rows):
    validation = select(rows, "validation")
    scores = model.predict(dataset(validation), verbose=0)
    limits = thresholds(np.array([row["label"] for row in validation]), scores)
    staging = RUNS / "lab-tfjs"
    staging.mkdir(parents=True, exist_ok=True)
    evaluate(model, rows, limits, staging)
    shutil.copytree(staging, BUNDLE, dirs_exist_ok=True)
    print("Published model files:", BUNDLE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("fit", "score", "bundle"))
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--fine-tune-epochs", type=int, default=7)
    options = parser.parse_args()
    if options.epochs < 1 or options.fine_tune_epochs < 1:
        parser.error("Both epoch counts must be at least one")
    if options.step == "fit":
        fit(read_rows(), options.epochs, options.fine_tune_epochs)
        return
    # Read the exact split snapshot saved with this model.
    rows = json.loads((RUNS / "provenance.json").read_text(encoding="utf8"))
    checkpoint = tf.keras.models.load_model(MODEL, compile=False)
    if options.step == "score":
        score(checkpoint, rows)
    else:
        bundle(checkpoint, rows)


if __name__ == "__main__":
    main()
