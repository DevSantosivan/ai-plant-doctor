# Model evaluation

Bundle **1.0-faeb32dd33** uses MobileNetV3-Small + 3-class softmax at 128 × 128 pixels.
The local graph and weights total 4,112,736 bytes.

## Grouped held-out test

- Raw top-1 accuracy **77.3%**.
- Prediction coverage at validation-derived thresholds **95.8%**.
- Accuracy among accepted predictions **77.4%**.
- Raw top-1 accuracy after converting the same test photos to grayscale **71.7%**.

| Class | Precision | Recall | F1 | Test support | Acceptance threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Healthy Leaf | 74.1% | 96.7% | 83.9% | 151 | 50.0% |
| Dry/Wilted Leaf | 74.5% | 46.1% | 56.9% | 89 | 50.0% |
| Not a Leaf | 100.0% | 73.9% | 85.0% | 46 | 80.0% |

## Raw confusion matrix

| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| Healthy Leaf | 146 | 5 | 0 |
| Dry/Wilted Leaf | 48 | 41 | 0 |
| Not a Leaf | 3 | 9 | 34 |

## Split counts

| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| train | 1563 | 1159 | 322 |
| validation | 187 | 124 | 46 |
| test | 151 | 89 | 46 |

## Held-out appearances and classroom lookalikes

These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.

| Photo group | Images | Correct raw class | Correct and accepted | Rescan |
| --- | ---: | ---: | ---: | ---: |
| healthy leaves | 52 | 52 | 52 | 0 |
| dry leaves | 61 | 13 | 12 | 1 |
| dried tomato leaves | 13 | 13 | 13 | 0 |
| healthy tomato leaves | 11 | 11 | 11 | 0 |
| wilted foliage | 0 | — | — | 0 |
| field healthy (sunflower) | 10 | 10 | 10 | 0 |
| field wilt (sunflower) | 15 | 15 | 15 | 0 |
| dry brown leaves | 3 | 1 | 1 | 1 |
| yellow leaves | 2 | — | — | 0 |
| green plastic | 2 | 2 | 1 | 1 |
| brown paper | 2 | 2 | 2 | 0 |
| artificial foliage | 2 | 2 | 2 | 0 |
| rocks | 1 | 1 | 0 | 1 |
| hands | 2 | 2 | 1 | 1 |
| empty backgrounds | 2 | 2 | 1 | 1 |

| Challenge photograph | Actual | Raw prediction | Confidence | Result |
| --- | --- | --- | ---: | --- |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Dried_Leaf.jpg) | Dry/Wilted Leaf | Not a Leaf | 84.3% | Not a Leaf |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:A_dried_leave.jpg) | Dry/Wilted Leaf | Dry/Wilted Leaf | 98.9% | Dry/Wilted Leaf |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Close-up_of_the_drying_leaves_in_the_autumn.jpg) | Dry/Wilted Leaf | Not a Leaf | 49.8% | Uncertain / Rescan |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_leaf.jpg) | — | Healthy Leaf | 68.1% | Healthy Leaf |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_maple_leaf.jpg) | — | Not a Leaf | 96.1% | Not a Leaf |
| [green plastic](https://commons.wikimedia.org/wiki/File:Watering_can.JPG) | Not a Leaf | Not a Leaf | 74.7% | Uncertain / Rescan |
| [green plastic](https://commons.wikimedia.org/wiki/File:2019-04-21_21_48_55_A_20_ounce_bottle_of_Sprite_in_the_Franklin_Farm_section_of_Oak_Hill,_Fairfax_County,_Virginia.jpg) | Not a Leaf | Not a Leaf | 99.6% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Roll_brown_paper.jpg) | Not a Leaf | Not a Leaf | 99.9% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Brown_paper_bag_texture.jpg) | Not a Leaf | Not a Leaf | 91.2% | Not a Leaf |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Artificial_plant.jpg) | Not a Leaf | Not a Leaf | 99.1% | Not a Leaf |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Plastic_Tree_at_Tyland_Barn_-_geograph.org.uk_-_102020.jpg) | Not a Leaf | Not a Leaf | 99.7% | Not a Leaf |
| [hands](https://commons.wikimedia.org/wiki/File:Human_Palm.jpg) | Not a Leaf | Not a Leaf | 61.0% | Uncertain / Rescan |
| [hands](https://commons.wikimedia.org/wiki/File:Right_Hand_Palm.png) | Not a Leaf | Not a Leaf | 94.3% | Not a Leaf |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_wall_texture.jpg) | Not a Leaf | Not a Leaf | 75.3% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_textured_coat_finish_clean_seamless_building_wall_texture.jpg) | Not a Leaf | Not a Leaf | 99.6% | Not a Leaf |
| [rocks](https://commons.wikimedia.org/wiki/File:Beachrocks_-_Flickr_-_pinemikey.jpg) | Not a Leaf | Not a Leaf | 56.9% | Uncertain / Rescan |

## Threshold policy note

- Healthy Leaf and Not a Leaf keep their automatically selected thresholds (50.0% and 80.0%).
- The automatic rule for Dry/Wilted Leaf (first scanned threshold with ≥5 validation samples and precision ≥0.80, else 0.99) returned **50.0%**, met on 68 dry predictions (59 correct, precision 86.8%) — a broad sample of the 77 dry predictions at the lowest scanned threshold.
- **Adopted threshold: 50.0%** — the automatic 0.80 bar was met on validation, so the documented override (highest threshold with ≥5 dry samples and precision ≥0.65, fallback 0.675) was not triggered and the automatic value stands.
- Rationale and trade-off: a 0.99 bar (the old fallback) rejected nearly every genuine dried leaf and made the app answer "Unable to classify" for real dry leaves. Lowering the bar accepts more of them but also accepts some incorrect dry verdicts that the higher bar would have withheld; healthy and non-leaf thresholds are unchanged.
- A dried-leaf photo predicted Dry/Wilted at 55% confidence is now accepted as a verdict.
- For reference, validation precision for dry predictions at a 0.55 threshold would be 85.9% (55 of 64 samples) — above the 0.80 acceptance bar.

## White-background diagnostic

Bundle 1.0-faeb32dd33 probed for the suspected v4 shortcut that read pale studio backgrounds as dry: v4's dry training photos sit on white or neutral backgrounds while its healthy photos were shot outdoors. v5 added all 668 raw RoseLeafVision healthy close-ups (632 kept after deduplication; 132 with predominantly white or pale borders). Two held-out probes ran through the exported TensorFlow.js graph (`training/runs/diag_build.py`, `diag-predict.mjs`): the 141 test-split healthy leaves with a clean chroma key were cut out and pasted onto pure-white and dark-green canvases at 65% and 85% of the frame (564 synthetic photos), plus 39 real Wikimedia Commons photos of leaves on white backgrounds (search plus Category:Leaves on white background).

| Probe | n | Healthy | Dry/Wilted | Not a Leaf | Mean P(Healthy) | Mean P(Dry) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Leaf cutout on white, 65% of frame | 141 | 48 | 37 | 56 | 0.372 | 0.308 |
| Leaf cutout on green, 65% of frame | 141 | 41 | 38 | 62 | 0.298 | 0.309 |
| Leaf cutout on white, 85% of frame | 141 | 58 | 78 | 5 | 0.453 | 0.437 |
| Leaf cutout on green, 85% of frame | 141 | 48 | 75 | 18 | 0.377 | 0.431 |
| Real Commons leaf photos on white | 39 | 28 | 5 | 6 | 0.651 | 0.187 |

- Background color does not move the dry score: mean P(Dry) is 0.308 on white versus 0.309 on green at 65% fill, and 0.437 versus 0.431 at 85% fill. The cutout probes are out of distribution (flat canvases with soft-edged cutouts), which inflates Not a Leaf on both backgrounds equally.
- On real white-background photos the model answers **Healthy Leaf for 28 of 39** (mean P(Healthy) 0.651, mean P(Dry) 0.187). Photos not called Healthy Leaf are herbarium sheets of pressed dried plants, dried tea-leaf piles and one logo, so they do not indicate a background shortcut.
- The v4 bundle on the same probes answered Healthy for 31 of the 39 real photos and showed the same white-versus-green parity, so the white-background shortcut was weaker than the training-data audit suggested; the v5 rebalance keeps dry recall while holding the white-background behavior.

## Interpretation

Prediction confidence is the model's highest class score. Thresholds were selected on validation data. Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. The grayscale check measures how the model behaves when color is removed from the same images.

Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. See [dataset sources and split policy](DATASETS.md).
