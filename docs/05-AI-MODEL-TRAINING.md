# 05 · Training, checkpoints, and export

## Goal and architecture

Train a supervised **three-class image classifier**. MobileNetV3-Small is an ImageNet-pretrained convolutional backbone (alpha 1.0, include_top=False, global average pooling, RGB input 128 × 128). Depthwise/pointwise convolution blocks learn spatial and channel patterns; MobileNetV3-style blocks use internal nonlinearities including ReLU/hard-swish and channel attention where configured by Keras. The application adds one Dense(3, softmax) head. Softmax maps three logits to relative scores that sum to about 1. Dropout(.25) regularizes training. See [source](../training/train.py#L44). The report artifact exposes graph operations if you want to inspect the exact exported network; the repo does not hand-write the backbone block definitions.

### Actual training function

```python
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
```

| Lines | Explanation |
| --- | --- |
| 44–47 | Receive train/validation rows and epoch budgets. Instantiate MobileNetV3Small; ImageNet weights give useful initial feature extraction. include_top=False removes its original classifier. pooling='avg' turns spatial feature maps into a vector. Freeze backbone weights for the first phase. |
| 48–54 | Sequential bundles horizontal flip, rotation factor .13, zoom factor .13, contrast .22 and brightness .18 on 0–255 inputs. Reflect mode supplies pixels beyond an edge for geometric transforms. These random transforms are active in training. |
| 55–58 | Create image input; apply augmentation and backbone. training=False on the backbone keeps inference-mode behavior such as BatchNorm statistics. Dense head learns class logits and returns softmax scores. Dropout applies during fit and is omitted from the returned inference construction. |
| 59–62 | Build shuffled train and ordered validation tf.data datasets, count classes, and weight the loss inversely by class frequency. Each class has nominal equal aggregate weight in train. best stores validation-loss/path pairs. |
| 64–73 | Each fit phase creates Adam with the supplied rate, sparse categorical cross-entropy for integer IDs, and accuracy monitoring. ModelCheckpoint writes weights only when validation loss improves. EarlyStopping stops after three non-improving epochs. Reload the saved checkpoint and evaluate validation loss before adding to best. |
| 75–82 | Train the head at .002. Enable backbone trainability, then refreeze all but the last 34 layers and freeze every BatchNormalization layer. Fine-tune the remaining permitted parameters at .00008. The limit of 34 includes layers without trainable parameters. |
| 83–84 | Load the smallest recorded validation loss checkpoint across both phases. Create an inference Model using backbone+head directly, omitting augmentation and dropout. |

### Paano gumagalaw ang weights?

For each batch (up to **24**), a forward pass outputs three scores. Sparse cross-entropy measures how little probability was assigned to the true class; class weighting adjusts the loss contribution. Backpropagation differentiates that loss against trainable parameters; Adam uses gradients and running gradient statistics to update them. Early filters may respond to edges/color interactions and later features to textures, shapes or source-specific signals. Walang fixed hand-coded leaf rule in the prediction path. In transfer learning, the head updates and the frozen backbone supplies features. In fine-tuning, selected convolutional parameters can change too. Validation images run forward-only and guide selection, without gradient updates.

### Verified run

- The final local log reports **CPU**, 52 steps/epoch, defaults **12** transfer and **7** fine-tune maximums, and actual **8** and **4** epochs.
- Best transfer validation loss **0.8305** at epoch 5, with train **91.63%** and validation **66.07%** accuracy on that epoch. Best fine-tune validation loss **0.9924** at fine-tune epoch 1. The code chooses by lowest validation loss, so the evidence indicates the published run selected the transfer checkpoint even though fine-tuning was executed. Highest validation accuracy shown in transfer was **69.20%** at epoch 2. Last fine-tune train accuracy was **94.93%**, validation **64.29%**, and does not describe the chosen checkpoint.
- There are weights-only transfer.weights.h5 and fine-tune.weights.h5 files. The Keras log mentions a variable-count warning for optimizer state when switching checkpoint topology. The completed report and bundle are present. Export uses inference weights.

Sources: [final-training.log](../training/final-training.log), [train.py:185](../training/train.py#L185), [evaluation](06-MODEL-EVALUATION.md). On a **practice copy** with prepared manifest, the actual CLI is:

~~~powershell
.\.venv\Scripts\python.exe .\training\train.py --epochs 12 --fine-tune-epochs 7
.\.venv\Scripts\python.exe .\training\report.py
node .\scripts\verify-model.mjs
~~~

## Export a browser graph

Actual [train.py:101](../training/train.py#L101):

```python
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
```

1. tf.function traces classify with an image tensor signature. None means variable batch size. training=False yields inference operations.
2. convert_variables_to_constants_v2 freezes variables. as_graph_def gives operations and links. This is a custom TFJS-compatible exporter using TensorFlow's frozen graph, without a separate tensorflowjs_converter CLI.
3. Iterate graph nodes. Skip operations other than Const. Convert each constant protobuf to a NumPy array and accept only float32, int32 or bool.
4. Record each constant's name, shape and dtype. Write raw little-endian bytes to weights.bin in manifest order. Clear duplicated tensor payload values in the graph.
5. MessageToDict serializes topology; JSON stores graph-model format, generator metadata, topology and manifest pointing to weights.bin.
6. evaluate computes test predictions and exports, uses a SHA-256 prefix from binary weights as version suffix, then writes report.json and per-image results. main copies staging into public/model. Read [evaluate](../training/train.py#L133) and [main](../training/train.py#L185).

| Bundled file | Verified contents |
| --- | --- |
| model.json | 346,743 bytes. Graph topology and weights manifest. |
| weights.bin | 3,764,260 bytes. Frozen constants including weights. |
| report.json | 1,546 bytes. Labels represented by ordered metric rows, input 128, thresholds, metrics, split counts, version 1.0-442e171aef and sources. |

Report size field is **4,112,487 bytes**. It does not exactly equal the current graph JSON plus binary (4,111,003 bytes). export sums all files already in the staging folder before replacing report.json; an existing staging report can be counted. Treat stated model size as approximate; current all-three-file sum is 4,112,549 bytes. Browser loads the graph and report by relative same-origin URLs in [model.ts:18](../src/model.ts#L18). [Chapter 08](08-LIVE-CAMERA-AND-INFERENCE.md) reproduces the exact load and inference code.