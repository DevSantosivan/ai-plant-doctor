"""Train the classifier, evaluate held-out images and export a local TFJS graph."""
import argparse
import hashlib
import json
import os
import shutil
from collections import Counter
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("KERAS_HOME", str(Path(__file__).resolve().parent / "data" / "keras"))

import numpy as np
import tensorflow as tf
from google.protobuf.json_format import MessageToDict
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
from tensorflow.python.framework.convert_to_constants import convert_variables_to_constants_v2

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RUNS = ROOT / "runs"
BUNDLE = ROOT.parent / "public" / "model"
LABELS = ["Healthy Leaf", "Dry/Wilted Leaf", "Not a Leaf"]
SIZE = 128
SEED = 722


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


def train(training, validation, epochs, finetune):
    backbone = tf.keras.applications.MobileNetV3Small(
        input_shape=(SIZE, SIZE, 3), include_top=False, weights="imagenet", pooling="avg", alpha=1.0)
    backbone.trainable = False
    augmentation = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(.13, fill_mode="reflect"),
        tf.keras.layers.RandomZoom(.13, fill_mode="reflect"),
        tf.keras.layers.RandomContrast(.22),
        tf.keras.layers.RandomBrightness(.18, value_range=(0, 255)),
        tf.keras.layers.RandomHue(.06, value_range=(0, 255)),
        tf.keras.layers.RandomSaturation(.4),
        tf.keras.layers.RandomColorDegeneration(.12),
    ], name="training_augmentation")
    inputs = tf.keras.Input((SIZE, SIZE, 3), name="image")
    features = backbone(augmentation(inputs), training=False)
    head = tf.keras.layers.Dense(3, activation="softmax", name="condition")
    model = tf.keras.Model(inputs, head(tf.keras.layers.Dropout(.25)(features)))
    train_data, val_data = dataset(training, True), dataset(validation)
    distribution = Counter(row["label"] for row in training)
    weights = {index: len(training) / (3 * distribution[index]) for index in range(3)}
    best = []

    def fit(name, rate, count):
        path = RUNS / (name + ".weights.h5")
        model.compile(optimizer=tf.keras.optimizers.Adam(rate), loss="sparse_categorical_crossentropy",
                      metrics=["accuracy"])
        model.fit(train_data, validation_data=val_data, epochs=count, class_weight=weights, callbacks=[
            tf.keras.callbacks.ModelCheckpoint(path, monitor="val_loss", save_best_only=True, save_weights_only=True),
            tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3),
        ], verbose=2)
        model.load_weights(path)
        best.append((model.evaluate(val_data, verbose=0)[0], path))

    fit("transfer", .002, epochs)
    backbone.trainable = True
    for layer in backbone.layers[:-34]:
        layer.trainable = False
    for layer in backbone.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False
    fit("fine-tune", .00008, finetune)
    model.load_weights(min(best)[1])
    return tf.keras.Model(inputs, head(backbone(inputs, training=False)))


def thresholds(truth, scores):
    predicted = scores.argmax(axis=1)
    confidence = scores.max(axis=1)
    output = []
    for label in range(3):
        candidates = []
        for threshold in np.arange(.50, 1.0, .025):
            accepted = (predicted == label) & (confidence >= threshold)
            if accepted.sum() >= 5 and (truth[accepted] == label).mean() >= .80:
                candidates.append(float(round(threshold, 3)))
        output.append(candidates[0] if candidates else .99)
    return output


def export(model, folder):
    """Serialize frozen TensorFlow graph and Const tensors in TFJS GraphModel format."""
    @tf.function(input_signature=[tf.TensorSpec([None, SIZE, SIZE, 3], tf.float32, name="image")])
    def classify(image):
        return model(image, training=False)

    frozen = convert_variables_to_constants_v2(classify.get_concrete_function())
    graph = frozen.graph.as_graph_def()
    weights = []
    path = folder / "weights.bin"
    with path.open("wb") as stream:
        for node in graph.node:
            if node.op != "Const":
                continue
            tensor = node.attr["value"].tensor
            data = tf.make_ndarray(tensor)
            if data.dtype.name not in ("float32", "int32", "bool"):
                raise ValueError(f"Unsupported graph constant {node.name}: {data.dtype}")
            weights.append({"name": node.name, "shape": list(data.shape), "dtype": data.dtype.name})
            stream.write(data.astype(data.dtype.newbyteorder("<"), copy=False).tobytes())
            tensor.ClearField("tensor_content")
            tensor.ClearField("float_val")
            tensor.ClearField("int_val")
            tensor.ClearField("bool_val")
    topology = MessageToDict(graph)
    artifact = dict(format="graph-model", generatedBy="TensorFlow " + tf.__version__,
                    convertedBy="AI Plant Doctor frozen graph exporter", modelTopology=topology,
                    weightsManifest=[{"paths": [path.name], "weights": weights}])
    (folder / "model.json").write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    return sum(file.stat().st_size for file in folder.iterdir())


def evaluate(model, rows, limits, folder):
    test = [row for row in rows if row["split"] == "test"]
    challenge = [row for row in rows if row["split"] == "challenge"]
    truth = np.array([row["label"] for row in test])
    scores = model.predict(dataset(test), verbose=0)
    prediction = scores.argmax(axis=1)
    confidence = scores.max(axis=1)
    accepted = confidence >= np.asarray(limits)[prediction]
    precision, recall, f1, support = precision_recall_fscore_support(truth, prediction, labels=range(3), zero_division=0)
    grayscale = model.predict(dataset(test, grayscale=True), verbose=0).argmax(axis=1)
    size = export(model, folder)
    version = "1.0-" + hashlib.sha256((folder / "weights.bin").read_bytes()).hexdigest()[:10]
    report = dict(version=version, architecture="MobileNetV3-Small + 3-class softmax", size=size,
                  input=SIZE, thresholds=limits, accuracy=float(accuracy_score(truth, prediction)),
                  grayscaleAccuracy=float(accuracy_score(truth, grayscale)),
                  confusion=confusion_matrix(truth, prediction, labels=range(3)).tolist(),
                  coverage=float(accepted.mean()),
                  acceptedAccuracy=float((truth[accepted] == prediction[accepted]).mean()) if accepted.any() else None,
                  classes=[dict(label=label, precision=float(p), recall=float(r), f1=float(f), support=int(n))
                           for label, p, r, f, n in zip(LABELS, precision, recall, f1, support)],
                  counts={split: [sum(row["split"] == split and row["label"] == index for row in rows) for index in range(3)]
                          for split in ("train", "validation", "test")},
                  sources=sorted(({row["source"] for row in rows if not row["source"].startswith("https://")}) |
                                 {"Wikimedia Commons · per-file attribution in training/provenance.json"}))
    (folder / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    outcomes = []
    for samples in (test, challenge):
        if not samples:
            continue
        for row, prob in zip(samples, model.predict(dataset(samples), verbose=0)):
            index = int(prob.argmax())
            outcomes.append(dict(path=row["path"], source=row["source"], subtype=row["subtype"], split=row["split"],
                                 actual=LABELS[row["label"]] if row["label"] is not None else None,
                                 rawPrediction=LABELS[index], scores=prob.tolist(),
                                 accepted=bool(prob[index] >= limits[index])))
    (RUNS / "predictions.json").write_text(json.dumps(outcomes, indent=2), encoding="utf-8")
    parity = []
    with (RUNS / "parity.rgb").open("wb") as stream:
        seen = set()
        selected = {row["path"]: row for row in rows}
        for outcome in outcomes:
            if outcome["subtype"] in seen:
                continue
            seen.add(outcome["subtype"])
            row = selected[outcome["path"]]
            pixels = tf.io.decode_jpeg(tf.io.read_file(str(DATA / row["path"])), channels=3)
            stream.write(pixels.numpy().tobytes())
            parity.append(outcome)
    (RUNS / "parity.json").write_text(json.dumps(parity, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", default=12, type=int)
    parser.add_argument("--fine-tune-epochs", default=7, type=int)
    args = parser.parse_args()
    tf.keras.utils.set_random_seed(SEED)
    devices = tf.config.list_physical_devices("GPU")
    print("Training device:", devices or "CPU", flush=True)
    for gpu in devices:
        tf.config.experimental.set_memory_growth(gpu, True)
    rows = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    splits = {split: [row for row in rows if row["split"] == split] for split in ("train", "validation", "test")}
    for split, samples in splits.items():
        if any(sum(row["label"] == index for row in samples) < 5 for index in range(3)):
            raise ValueError(f"Insufficient class support in {split}")
    RUNS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "manifest.json", RUNS / "provenance.json")
    model = train(splits["train"], splits["validation"], args.epochs, args.fine_tune_epochs)
    validation = splits["validation"]
    val_truth = np.array([row["label"] for row in validation])
    val_scores = model.predict(dataset(validation), verbose=0)
    automatic = thresholds(val_truth, val_scores)
    limits = list(automatic)
    # Validation precision curve for class 1 (Dry/Wilted Leaf), threshold 0.40..0.975 step .025.
    # Printed and saved so the threshold policy is auditable in training/EVALUATION.md.
    val_pred = val_scores.argmax(axis=1)
    val_conf = val_scores.max(axis=1)
    curve = []
    for threshold in np.arange(0.40, 1.0, 0.025):
        ok = (val_pred == 1) & (val_conf >= threshold)
        correct = int((val_truth[ok] == 1).sum())
        curve.append(dict(threshold=round(float(threshold), 3), predicted=int(ok.sum()), correct=correct,
                          precision=round(correct / ok.sum(), 4) if int(ok.sum()) else None))
    print("Validation dry-precision curve (threshold, predicted, correct, precision):", flush=True)
    for point in curve:
        print("  %.3f  n=%3d  correct=%3d  precision=%s" %
              (point["threshold"], point["predicted"], point["correct"],
               "%.3f" % point["precision"] if point["precision"] is not None else "—"), flush=True)
    # Threshold policy for class 1 (Dry/Wilted Leaf), documented in EVALUATION.md. The automatic
    # rule (first scanned threshold with ≥5 samples and precision ≥0.80, else 0.99) is trusted
    # whenever it is genuinely met. In v2/v3 that only happened on a sliver of lucky samples
    # (0.9-0.99, accepting 7 of 124 validation dry predictions, 0 of 70 test-dry photos
    # correct-AND-accepted in v2), so the documented override took over: the highest curve
    # threshold still yielding ≥5 dry samples with precision ≥0.65, fallback 0.675. After the v4
    # healthy rebalance the bar is met on a broad sample and the automatic value stands.
    DRY_THRESHOLD_OVERRIDE = 0.675
    if automatic[1] < 0.99:
        limits[1] = automatic[1]
        override_used = False
    else:
        qualifying = [point["threshold"] for point in curve
                      if point["predicted"] >= 5 and point["precision"] is not None
                      and point["precision"] >= 0.65]
        limits[1] = max(qualifying) if qualifying else DRY_THRESHOLD_OVERRIDE
        override_used = True
    (RUNS / "thresholds.json").write_text(json.dumps(dict(
        automatic=automatic, curve=curve,
        dryThreshold=limits[1], dryOverrideUsed=override_used,
        policy="First scanned threshold (0.50-0.975) with ≥5 dry samples and precision ≥0.80; if "
               "unmet, highest curve threshold with ≥5 dry samples and precision ≥0.65; fallback "
               "0.675; class 1 only."),
        indent=2), encoding="utf-8")
    staging = RUNS / "tfjs"
    staging.mkdir(exist_ok=True)
    evaluate(model, rows, limits, staging)
    shutil.copytree(staging, BUNDLE, dirs_exist_ok=True)


if __name__ == "__main__":
    main()

