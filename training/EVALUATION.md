# Model evaluation

Bundle **1.0-805eada7e2** uses MobileNetV3-Small + 3-class softmax at 128 × 128 pixels.
The local graph and weights total 4,112,646 bytes.

## Grouped held-out test

- Raw top-1 accuracy **72.2%**.
- Prediction coverage at validation-derived thresholds **56.4%**.
- Accuracy among accepted predictions **74.0%**.
- Raw top-1 accuracy after converting the same test photos to grayscale **53.8%**.

| Class | Precision | Recall | F1 | Test support | Acceptance threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Healthy Leaf | 69.9% | 87.0% | 77.6% | 131 | 62.5% |
| Dry/Wilted Leaf | 66.7% | 42.7% | 52.1% | 89 | 90.0% |
| Not a Leaf | 87.0% | 87.0% | 87.0% | 46 | 77.5% |

## Raw confusion matrix

| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| Healthy Leaf | 114 | 13 | 4 |
| Dry/Wilted Leaf | 49 | 38 | 2 |
| Not a Leaf | 0 | 6 | 40 |

## Split counts

| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| train | 836 | 1158 | 321 |
| validation | 167 | 124 | 46 |
| test | 131 | 89 | 46 |

## Held-out appearances and classroom lookalikes

These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.

| Photo group | Images | Correct raw class | Correct and accepted | Rescan |
| --- | ---: | ---: | ---: | ---: |
| healthy leaves | 52 | 52 | 50 | 2 |
| dry leaves | 61 | 13 | 1 | 22 |
| dried tomato leaves | 11 | 9 | 2 | 8 |
| wilted foliage | 0 | — | — | 0 |
| field healthy (sunflower) | 1 | 1 | 1 | 0 |
| field wilt (sunflower) | 17 | 16 | 6 | 11 |
| dry brown leaves | 3 | 1 | 0 | 2 |
| yellow leaves | 2 | — | — | 1 |
| green plastic | 2 | 2 | 1 | 1 |
| brown paper | 2 | 2 | 1 | 1 |
| artificial foliage | 2 | 2 | 2 | 0 |
| rocks | 1 | 1 | 1 | 0 |
| hands | 2 | 2 | 0 | 2 |
| empty backgrounds | 2 | 1 | 0 | 2 |

| Challenge photograph | Actual | Raw prediction | Confidence | Result |
| --- | --- | --- | ---: | --- |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Dried_Leaf.jpg) | Dry/Wilted Leaf | Not a Leaf | 95.0% | Not a Leaf |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:A_dried_leave.jpg) | Dry/Wilted Leaf | Dry/Wilted Leaf | 71.9% | Uncertain / Rescan |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Close-up_of_the_drying_leaves_in_the_autumn.jpg) | Dry/Wilted Leaf | Not a Leaf | 58.3% | Uncertain / Rescan |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_leaf.jpg) | — | Healthy Leaf | 44.0% | Uncertain / Rescan |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_maple_leaf.jpg) | — | Not a Leaf | 86.8% | Not a Leaf |
| [green plastic](https://commons.wikimedia.org/wiki/File:Watering_can.JPG) | Not a Leaf | Not a Leaf | 61.2% | Uncertain / Rescan |
| [green plastic](https://commons.wikimedia.org/wiki/File:2019-04-21_21_48_55_A_20_ounce_bottle_of_Sprite_in_the_Franklin_Farm_section_of_Oak_Hill,_Fairfax_County,_Virginia.jpg) | Not a Leaf | Not a Leaf | 97.3% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Roll_brown_paper.jpg) | Not a Leaf | Not a Leaf | 94.9% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Brown_paper_bag_texture.jpg) | Not a Leaf | Not a Leaf | 48.7% | Uncertain / Rescan |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Artificial_plant.jpg) | Not a Leaf | Not a Leaf | 95.4% | Not a Leaf |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Plastic_Tree_at_Tyland_Barn_-_geograph.org.uk_-_102020.jpg) | Not a Leaf | Not a Leaf | 99.8% | Not a Leaf |
| [hands](https://commons.wikimedia.org/wiki/File:Human_Palm.jpg) | Not a Leaf | Not a Leaf | 56.6% | Uncertain / Rescan |
| [hands](https://commons.wikimedia.org/wiki/File:Right_Hand_Palm.png) | Not a Leaf | Not a Leaf | 58.0% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_wall_texture.jpg) | Not a Leaf | Not a Leaf | 42.8% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_textured_coat_finish_clean_seamless_building_wall_texture.jpg) | Not a Leaf | Healthy Leaf | 52.8% | Uncertain / Rescan |
| [rocks](https://commons.wikimedia.org/wiki/File:Beachrocks_-_Flickr_-_pinemikey.jpg) | Not a Leaf | Not a Leaf | 97.5% | Not a Leaf |

## Threshold policy note

- Healthy Leaf and Not a Leaf keep their automatically selected thresholds (62.5% and 77.5%).
- The automatic rule for Dry/Wilted Leaf (first threshold with ≥5 validation samples and precision ≥0.80, else 0.99) returned **90.0%**, which on validation accepts only 7 dry predictions (7 correct) — technically inside the rule but a sliver of the 89 dry predictions at the lowest scanned threshold, and in v2 the same style of high bar left 0 of 70 test dry-leaf photos accepted.
- **Adopted threshold: 90.0%** — the documented override policy (highest threshold with ≥5 dry samples and precision ≥0.65; validation: 7 samples, 7 correct, precision 100.0%) selects the same value as the automatic rule, so no deviation from policy was required. Note the accepted set is small: dried close-ups (aloe, rose, tomato) rarely exceed 0.9 confidence, so a high bar still rejects most real dried-leaf photos.
- Rationale and trade-off: a 0.99 bar (the old fallback) rejected nearly every genuine dried leaf and made the app answer "Unable to classify" for real dry leaves. Lowering the bar accepts more of them but also accepts some incorrect dry verdicts that the higher bar would have withheld; healthy and non-leaf thresholds are unchanged.
- A dried-leaf photo predicted Dry/Wilted with confidence just below the override bar (for example 55%) is still answered "Uncertain / Rescan" — it is shown, but not claimed as a verdict.
- For reference, validation precision for dry predictions at a 0.55 threshold would be 61.8% (34 of 55 samples) — too unreliable to present as a confident verdict.

## Interpretation

Prediction confidence is the model's highest class score. Thresholds were selected on validation data. Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. The grayscale check measures how the model behaves when color is removed from the same images.

Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. See [dataset sources and split policy](DATASETS.md).
