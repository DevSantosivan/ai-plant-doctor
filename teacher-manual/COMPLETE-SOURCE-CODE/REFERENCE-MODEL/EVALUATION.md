# Model evaluation

Bundle **1.0-442e171aef** uses MobileNetV3-Small + 3-class softmax at 128 × 128 pixels.
The local graph and weights total 4,112,487 bytes.

## Grouped held-out test

- Raw top-1 accuracy **75.9%**.
- Prediction coverage at validation-derived thresholds **77.8%**.
- Accuracy among accepted predictions **80.2%**.
- Raw top-1 accuracy after converting the same test photos to grayscale **46.9%**.

| Class | Precision | Recall | F1 | Test support | Acceptance threshold |
| --- | ---: | ---: | ---: | ---: | ---: |
| Healthy Leaf | 73.4% | 97.6% | 83.8% | 82 | 50.0% |
| Dry/Wilted Leaf | 40.0% | 17.6% | 24.5% | 34 | 99.0% |
| Not a Leaf | 97.4% | 80.4% | 88.1% | 46 | 90.0% |

## Raw confusion matrix

| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| Healthy Leaf | 80 | 1 | 1 |
| Dry/Wilted Leaf | 28 | 6 | 0 |
| Not a Leaf | 1 | 8 | 37 |

## Split counts

| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |
| --- | ---: | ---: | ---: |
| train | 587 | 335 | 320 |
| validation | 121 | 57 | 46 |
| test | 82 | 34 | 46 |

## Held-out appearances and classroom lookalikes

These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.

| Photo group | Images | Correct raw class | Correct and accepted | Rescan |
| --- | ---: | ---: | ---: | ---: |
| healthy leaves | 56 | 54 | 53 | 3 |
| dry leaves | 0 | — | — | 0 |
| wilted foliage | 34 | 6 | 0 | 10 |
| dry brown leaves | 3 | 2 | 0 | 3 |
| yellow leaves | 2 | — | — | 1 |
| green plastic | 2 | 2 | 1 | 1 |
| brown paper | 2 | 2 | 1 | 1 |
| artificial foliage | 2 | 2 | 2 | 0 |
| rocks | 1 | 1 | 1 | 0 |
| hands | 2 | 2 | 0 | 2 |
| empty backgrounds | 2 | 2 | 0 | 2 |

| Challenge photograph | Actual | Raw prediction | Confidence | Result |
| --- | --- | --- | ---: | --- |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Dried_Leaf.jpg) | Dry/Wilted Leaf | Not a Leaf | 56.8% | Uncertain / Rescan |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:A_dried_leave.jpg) | Dry/Wilted Leaf | Dry/Wilted Leaf | 96.0% | Uncertain / Rescan |
| [dry brown leaves](https://commons.wikimedia.org/wiki/File:Close-up_of_the_drying_leaves_in_the_autumn.jpg) | Dry/Wilted Leaf | Dry/Wilted Leaf | 86.6% | Uncertain / Rescan |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_leaf.jpg) | — | Healthy Leaf | 77.5% | Healthy Leaf |
| [yellow leaves](https://commons.wikimedia.org/wiki/File:Yellow_maple_leaf.jpg) | — | Not a Leaf | 87.9% | Uncertain / Rescan |
| [green plastic](https://commons.wikimedia.org/wiki/File:Watering_can.JPG) | Not a Leaf | Not a Leaf | 89.6% | Uncertain / Rescan |
| [green plastic](https://commons.wikimedia.org/wiki/File:2019-04-21_21_48_55_A_20_ounce_bottle_of_Sprite_in_the_Franklin_Farm_section_of_Oak_Hill,_Fairfax_County,_Virginia.jpg) | Not a Leaf | Not a Leaf | 99.9% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Roll_brown_paper.jpg) | Not a Leaf | Not a Leaf | 99.3% | Not a Leaf |
| [brown paper](https://commons.wikimedia.org/wiki/File:Brown_paper_bag_texture.jpg) | Not a Leaf | Not a Leaf | 84.9% | Uncertain / Rescan |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Artificial_plant.jpg) | Not a Leaf | Not a Leaf | 97.0% | Not a Leaf |
| [artificial foliage](https://commons.wikimedia.org/wiki/File:Plastic_Tree_at_Tyland_Barn_-_geograph.org.uk_-_102020.jpg) | Not a Leaf | Not a Leaf | 99.7% | Not a Leaf |
| [hands](https://commons.wikimedia.org/wiki/File:Human_Palm.jpg) | Not a Leaf | Not a Leaf | 55.5% | Uncertain / Rescan |
| [hands](https://commons.wikimedia.org/wiki/File:Right_Hand_Palm.png) | Not a Leaf | Not a Leaf | 85.4% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_wall_texture.jpg) | Not a Leaf | Not a Leaf | 40.2% | Uncertain / Rescan |
| [empty backgrounds](https://commons.wikimedia.org/wiki/File:White_textured_coat_finish_clean_seamless_building_wall_texture.jpg) | Not a Leaf | Not a Leaf | 62.4% | Uncertain / Rescan |
| [rocks](https://commons.wikimedia.org/wiki/File:Beachrocks_-_Flickr_-_pinemikey.jpg) | Not a Leaf | Not a Leaf | 94.6% | Not a Leaf |

## Interpretation

Prediction confidence is the model's highest class score. Thresholds were selected on validation data. Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. The grayscale check measures how the model behaves when color is removed from the same images.

Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. See [dataset sources and split policy](DATASETS.md).
