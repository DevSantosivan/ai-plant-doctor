# Dataset guide

A dataset is a labeled photo collection. In this project, a label is our best documented visual observation. It does not measure hydration.

## Route A · Teachers collect their own photos

1. Take clear centered photos of healthy-looking leaves, visibly dry or wilted leaves and unrelated objects. Place similar colors in different groups. Photograph only specimens you have permission to use, without identifying parts of students or the classroom.
2. Plan groups before any PowerShell step. One group can be a physical leaf, plant, or acquisition session. Keep all views of that group in one split. Avoid almost identical consecutive frames. Use global sample group names such as plant-01, dry-08, or object-15.
3. Within each split, create healthy, dry-wilted and not-a-leaf. Inside each class folder create group folders. Save JPG, JPEG, PNG or WebP images.
4. For practice aim for 30 training, 10 validation and 10 test photos per class. More varied data is helpful, and the minimum is five usable images for each class in each split. A small dataset is likely to overfit background, species and lighting. A small held-out test makes percentage estimates unstable.
5. Run the classroom preparation command. Open training/data/manifest.json. Sort out bad files or sample overlap before training.

~~~text
classroom-photos/
  train/healthy/plant-01/photo01.jpg
  validation/dry-wilted/dry-08/photo21.jpg
  test/not-a-leaf/object-15/photo37.jpg
~~~

~~~powershell
.\.venv\Scripts\python.exe .\training\classroom.py prepare .\classroom-photos
~~~

The bundle's SAMPLE-DATA provides 78 real example photos selected from the original manifest, with source, authorship and licensing in PHOTO-CREDITS.json. The files are prepared square photos rather than the camera originals. Preserve these credits when distributing them. Keep teacher-collected and sample data clearly labeled in your notes. Three representative images are shown in [sample photo figure](SCREENSHOTS/03-samples.png). The small run from the supplied set is solely an instructional comparison and did not reliably learn leaf condition.

## Route B · Larger publisher pipeline

Copy the complete Python source sheets under training and install requirements. Run from the project root. Allow time for internet downloads. These commands write the same training/data/manifest.json as Route A, so use a separate practice workspace or preserve the earlier run first.

~~~powershell
.\.venv\Scripts\python.exe .\training\prepare.py
.\.venv\Scripts\python.exe .\training\challenges.py
.\.venv\Scripts\python.exe .\training\challenges.py --merge
.\.venv\Scripts\python.exe .\training\enrich.py
.\.venv\Scripts\python.exe .\training\calibration.py
.\.venv\Scripts\python.exe .\training\calibration.py --merge
~~~

Prepare reads publisher ZIPs or documented API data, normalizes EXIF/RGB and center-resizes to 384 square with Pillow, then filters obvious near-duplicates with perceptual hashes and separates recorded groups. challenges adds separately tracked lookalikes and eligible training extras. enrich adds selected rose, healthy aloe/onion and dried photos to training. calibration adds separate Centella validation examples. The publisher remotes may vary over time. This manual's independent verification used Route A with supplied photographs. Route B scripts and provenance come from the original working implementation; a fresh full download was not necessary for this verification run.

1. Medicinal Plant Leaf Health uses publisher healthy and dried labels. CC BY 4.0. [Publisher](https://doi.org/10.17632/89rfgtxbdc.1)
2. Soybean Leaf Wilt uses rating 0 as least wilted and 3–4 as visibly wilted. CC BY 4.0. [Publisher](https://doi.org/10.5281/zenodo.8256382)
3. RoseLeafSet provides dry and healthy training photos. CC BY 4.0. [Publisher](https://doi.org/10.17632/9g668bfhy5.3)
4. Medicinal Leaf Dataset provides selected healthy mature aloe and onion examples. CC BY 4.0. [Publisher](https://doi.org/10.17632/k8m93ft9kk.1)
5. Centella Asiatica supplies healthy/dried close-ups for validation. CC BY 4.0. [Publisher](https://doi.org/10.17632/hrx2kgphy5.2)
6. Wikimedia Commons supplies object photos with file-specific licenses. A category label can be imperfect, especially if foliage appears in the background. [Commons](https://commons.wikimedia.org/)

The historical reference split had 1,242 train, 224 validation, 162 grouped test, and 16 challenge photographs. Counts are evidence for that run and do not predict your own. Read [source notes](COMPLETE-SOURCE-CODE/training/DATASETS.md) and [reference evaluation](COMPLETE-SOURCE-CODE/REFERENCE-MODEL/EVALUATION.md). Do not treat yellow color as a confirmed dry diagnosis.
