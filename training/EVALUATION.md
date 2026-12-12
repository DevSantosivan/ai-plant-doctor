# Model evaluation

Bundle **1.0-31a461c6ce** uses MobileNetV3-Small + 3-class softmax at 128 × 128 pixels.
The local graph and weights total 4,112,738 bytes.

## Grouped held-out test

- Raw top-1 accuracy **76.2%**.
- Prediction coverage at validation-derived thresholds **80.8%**.
- Accuracy among accepted predictions **74.0%**.
- Raw top-1 accuracy after converting the same test photos to grayscale **69.9%**.

| Class | Precision | Recall | F1 | Test support | Acceptance threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Healthy Leaf | 73.6% | 98.0% | 84.1% | 151 | 67.5% |
| Dry/Wilted Leaf | 72.2% | 43.8% | 54.5% | 89 | 50.0% |
| Not a Leaf | 100.0% | 67.4% | 80.5% | 46 | 57.5% |

## Raw confusion matrix

| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| Healthy Leaf | 148 | 3 | 0 |
| Dry/Wilted Leaf | 50 | 39 | 0 |
| Not a Leaf | 3 | 12 | 31 |

## Split counts

| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| train | 1108 | 1159 | 322 |
| validation | 187 | 124 | 46 |
| test | 151 | 89 | 46 |

## Held-out appearances and classroom lookalikes

These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.

| Photo group | Images | Correct raw class | Correct and accepted | Rescan |
| --- | ---: | ---: | ---: | ---: |
| healthy leaves | 52 | 52 | 52 | 0 |
| dry leaves | 61 | 12 | 12 | 4 |
| dried tomato leaves | 13 | 12 | 12 | 1 |
| healthy tomato leaves | 11 | 11 | 10 | 1 |
| wilted foliage | 0 | — | — | 0 |
| field healthy (sunflower) | 10 | 10 | 10 | 0 |
| field wilt (sunflower) | 15 | 15 | 14 | 1 |
| dry brown leaves | 3 | 1 | 1 | 2 |
| yellow leaves | 2 | — | — | 0 |
| green plastic | 2 | 2 | 2 | 0 |
| brown paper | 2 | 1 | 1 | 1 |
| artificial foliage | 2 | 2 | 2 | 0 |
| rocks | 1 | 1 | 1 | 0 |
| hands | 2 | 1 | 1 | 0 |
| empty backgrounds | 2 | 2 | 1 | 1 |

| Challenge photograph | Actual | Raw prediction | Confidence | Result |
| --- | --- | --- | ---: | --- |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Dried_Leaf.jpg) | Dry/Wilted Leaf | Not a Leaf | 47.7% | Uncertain / Rescan |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:A_dried_leave.jpg) | Dry/Wilted Leaf | Dry/Wilted Leaf | 94.7% | Dry/Wilted Leaf |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Close-up_of_the_drying_leaves_in_the_autumn.jpg) | Dry/Wilted Leaf | Not a Leaf | 44.2% | Uncertain / Rescan |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_leaf.jpg) | — | Healthy Leaf | 68.8% | Healthy Leaf |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_maple_leaf.jpg) | — | Not a Leaf | 75.9% | Not a Leaf |
| [green plastic](https://commons.wikimedia.org/wiki/File:Watering_can.JPG) | Not a Leaf | Not a Leaf | 68.6% | Not a Leaf |
| [green plastic](https://commons.wikimedia.org/wiki/File:2019-04-21_21_48_55_A_20_ounce_bottle_of_Sprite_in_the_Franklin_Farm_section_of_Oak_Hill,_Fairfax_County,_Virginia.jpg) | Not a Leaf | Not a Leaf | 97.5% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Roll_brown_paper.jpg) | Not a Leaf | Not a Leaf | 97.3% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Brown_paper_bag_texture.jpg) | Not a Leaf | Healthy Leaf | 56.8% | Uncertain / Rescan |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Artificial_plant.jpg) | Not a Leaf | Not a Leaf | 92.2% | Not a Leaf |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Plastic_Tree_at_Tyland_Barn_-_geograph.org.uk_-_102020.jpg) | Not a Leaf | Not a Leaf | 99.7% | Not a Leaf |
| [hands](https://commons.wikimedia.org/wiki/File:Human_Palm.jpg) | Not a Leaf | Dry/Wilted Leaf | 64.5% | Dry/Wilted Leaf |
| [hands](https://commons.wikimedia.org/wiki/File:Right_Hand_Palm.png) | Not a Leaf | Not a Leaf | 61.4% | Not a Leaf |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_wall_texture.jpg) | Not a Leaf | Not a Leaf | 54.4% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_textured_coat_finish_clean_seamless_building_wall_texture.jpg) | Not a Leaf | Not a Leaf | 72.3% | Not a Leaf |
| [rocks](https://commons.wikimedia.org/wiki/File:Beachrocks_-_Flickr_-_pinemikey.jpg) | Not a Leaf | Not a Leaf | 89.0% | Not a Leaf |

## Threshold policy note

- Healthy Leaf and Not a Leaf keep their automatically selected thresholds (67.5% and 57.5%).
- The automatic rule for Dry/Wilted Leaf (first scanned threshold with ≥5 validation samples and precision ≥0.80, else 0.99) returned **50.0%**, met on 48 dry predictions (40 correct, precision 83.3%) — a broad sample of the 52 dry predictions at the lowest scanned threshold.
- **Adopted threshold: 50.0%** — the automatic 0.80 bar was met on validation, so the documented override (highest threshold with ≥5 dry samples and precision ≥0.65, fallback 0.675) was not triggered and the automatic value stands.
- Rationale and trade-off: a 0.99 bar (the old fallback) rejected nearly every genuine dried leaf and made the app answer "Unable to classify" for real dry leaves. Lowering the bar accepts more of them but also accepts some incorrect dry verdicts that the higher bar would have withheld; healthy and non-leaf thresholds are unchanged.
- A dried-leaf photo predicted Dry/Wilted at 55% confidence is now accepted as a verdict.
- For reference, validation precision for dry predictions at a 0.55 threshold would be 82.9% (34 of 41 samples) — above the 0.80 acceptance bar.

## Interpretation

Prediction confidence is the model's highest class score. Thresholds were selected on validation data. Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. The grayscale check measures how the model behaves when color is removed from the same images.

Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. See [dataset sources and split policy](DATASETS.md).
