# Dataset sources and split policy

| Source | License | Use |
| --- | --- | --- |
| [Medicinal Plant Leaf Health, Hossan, Sagor, Hasan and Assaduzzaman, v1](https://doi.org/10.17632/89rfgtxbdc.1) | CC BY 4.0 | Original publisher-labeled healthy and dried photos. Chlorotic and diseased images are excluded. The dried class in this source is aloe. |
| [Study of Leaf Wilt in Soybean Plants](https://doi.org/10.5281/zenodo.8256382) | CC BY 4.0 | Expert annotations from soybean field photos. Ratings 3–4 are visibly wilted. Rating 0 is the least-wilted comparator. Ratings 1–2 are excluded. |
| [RoseLeafSet, Jinia, Rahman, Mojumdar and Bijoy, v3](https://doi.org/10.17632/9g668bfhy5.3) | CC BY 4.0 | Publisher-processed, unaugmented, labeled dry and healthy rose photos, used only for training. |
| [Medicinal Leaf Dataset, Kazi, Jadhav and Shetiye, v1](https://doi.org/10.17632/k8m93ft9kk.1) | CC BY 4.0 | Publisher-selected healthy mature aloe and onion photos, used only for training. |
| [Centella Asiatica Leaf Image Dataset, Suryawanshi, Wakode, Patil and Chumchu, v2](https://doi.org/10.17632/hrx2kgphy5.2) | CC BY 4.0 | Publisher-labeled healthy and dried close-ups, used only for validation and calibration. |
| [Wikimedia Commons](https://commons.wikimedia.org/) | File-specific CC BY, CC BY-SA, CC0, or public domain | Publisher category metadata supplies weak labels for non-leaf object photos. Per-image creator, license and page are recorded in the provenance manifest. |

The preparation script fetches originals or source-provided thumbnails, corrects EXIF orientation, crops to a centered square and checks image decoding. It removes close perceptual duplicates before assignment. Soybean groups follow the source plot-camera identifier. Commons photos are grouped by credited creator, and all medicinal photos in a source species/condition folder stay together because nearby timestamps suggest the same capture session. The medicinal archive lacks explicit specimen IDs. Dataset access depends on publisher endpoints, and Wikimedia selections can evolve over time. The generated manifest records the files used by a run.

Training-only augmentation includes flips, rotations, zoom, brightness, and contrast. Test scores measure the held-out source distribution. Field backgrounds, class imbalance, and unknown specimen identities limit conclusions about external validity. A non-leaf category can contain incidental plants, and its category labels are weaker than the expert soybean annotations. A yellow leaf without observed dryness or wilting has no verified condition label.

The soybean ZIP can be read by byte range or used from `training/data/soy.zip` if a complete copy has already been acquired. The publisher's MD5 for that archive is `73e83e3abed5680d82d03d46984ad2a6`. The challenge acquisition script records specifically identified lookalikes and excludes their credited creators and perceptual duplicates from training, validation, and the main test split.

The enrichment pass adds labeled rose and healthy medicinal-leaf photos and category-labeled dead-leaf photos to training. A separate Centella source supplies additional validation conditions. Calibration selects the lowest confidence threshold for each predicted class that reaches 80% precision on at least five validation examples. A class with no qualifying threshold uses a conservative 99% cutoff. The original test and photographed challenge sets stay fixed during these passes. They measure the same held-out images across development runs, including distinct species and photography setups.

