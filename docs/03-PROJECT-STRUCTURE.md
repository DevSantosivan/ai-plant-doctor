# 03 · Project structure and reading map

~~~text
AI-PLANT-DOCTOR/
  package.json + package-lock.json
  angular.json + tsconfig.json + ngsw-config.json + vercel.json
  README.md + .gitignore
  src/
    index.html
    main.ts
    app.html
    styles.scss
    model.ts
    records.ts
  public/
    manifest.webmanifest
    plant.svg + plant-192.png + plant-512.png
    icons.svg + lucide-license.txt
    model/
      model.json + weights.bin + report.json
  scripts/
    serve.mjs + verify-model.mjs + browser-check.mjs
  training/
    requirements.txt + DATASETS.md + EVALUATION.md + provenance.json
    prepare.py + challenges.py + enrich.py + calibration.py
    train.py + report.py + camera_fixture.py
    *.log
    data/
      manifest.json + challenge.json + extra.json + centella.json
      images/         # prepared JPGs with hashed names
      keras/models/   # ImageNet pretrained no-top cache
    runs/
      transfer.weights.h5 + fine-tune.weights.h5
      provenance.json + predictions.json
      parity.json + parity.rgb + held-out-camera.y4m
      baseline-report.json + enriched-report.json + dataset-montage.jpg
      tfjs/           # export staging
      browser/        # viewport screenshots and test PDF
  docs/               # this tutorial
~~~

Excluded node_modules, .venv internals, .angular and build contents. dist/plant-doctor/browser is the generated static output.

| Actual file | Purpose and main symbols | Dependencies / connections | Execution |
| --- | --- | --- | --- |
| [src/index.html](../src/index.html) | HTML host, plant-doctor, manifest, device icons | src/main.ts, public assets | Browser entry |
| [src/main.ts](../src/main.ts) | App, bootstrapApplication, go/readPage, startCamera/scan/upload, record/edit/remove/exportCsv | Angular, DOM, LeafModel, Records and app.html | Browser bootstrap and user actions |
| [src/app.html](../src/app.html) | Single App template, @switch cases, dialog, forms and SVG use | App signals and methods, styles.scss, public sprite | Angular render |
| [src/styles.scss](../src/styles.scss) | Tokens, layout/controls, responsive and print media queries | Angular global styles, template class names | Build then browser CSS |
| [src/model.ts](../src/model.ts) | classes, Report, LeafModel.load/predict/classify | TFJS and public/model | Bootstrap then scanning |
| [src/records.ts](../src/records.ts) | RecordEntry, Records.run/list/add/edit/remove/clear | Browser IndexedDB and model types | Startup and table/record actions |
| [package.json](../package.json), [package-lock.json](../package-lock.json) | Scripts + requested/resolved packages | npm, CLI, TS, TFJS, Playwright | Install/build/start |
| [angular.json](../angular.json), [tsconfig.json](../tsconfig.json) | Build entry/assets/output and strict compiler options | @angular/build, src/public, SW config | ng build |
| [ngsw-config.json](../ngsw-config.json), [public/manifest.webmanifest](../public/manifest.webmanifest) | Cache policy and app install metadata | Angular SW, icons/index | Build and browser install/cache |
| [vercel.json](../vercel.json) | Catch-all rewrite to /index.html | Static hosting config | Hosting deployment if used |
| [public/icons.svg](../public/icons.svg), [license](../public/lucide-license.txt), plant SVG and PNGs | Local Lucide sprite, branding, favicon and PWA icons | Template, index, manifest | Render/install |
| [public/model/model.json](../public/model/model.json), weights.bin, [report.json](../public/model/report.json) | Frozen graph, little-endian graph constants, evaluation/thresholds | train.py export, LeafModel, SW cache | Build, load and predict |
| [scripts/serve.mjs](../scripts/serve.mjs) | serve, Node HTTP/HTTPS static file handler | dist output and optional TLS env vars | npm start |
| [scripts/verify-model.mjs](../scripts/verify-model.mjs) | Loads bundled graph and compares TFJS scores with parity files | TFJS, training/runs, public/model | Manual export verification |
| [scripts/browser-check.mjs](../scripts/browser-check.mjs) | Playwright UI, browser camera fixture, record/export/offline checks | Chromium, app URL, data/runs | After serving |
| [training/requirements.txt](../training/requirements.txt) | Pinned direct Python packages | pip and separate venv | Training setup |
| [training/prepare.py](../training/prepare.py) | RemoteArchive, medicinal, soybean, commons, download, assign, prepare | Requests, Pillow, ImageHash, ZIP/CSV publishers | Dataset acquisition |
| [training/challenges.py](../training/challenges.py) | named_photos, acquire, merge | Commons, prepare helpers, split manifest | Challenge data and extra train samples |
| [training/enrich.py](../training/enrich.py) | rose, healthy_medicinal, main | License-filtered additional source archives and Commons | Additional train data |
| [training/calibration.py](../training/calibration.py) | acquire, merge | Centella ZIP, prepare helpers | Additional validation data |
| [training/train.py](../training/train.py) | dataset, train, thresholds, export, evaluate, main | TensorFlow/Keras, NumPy, scikit-learn, protobuf, data manifest | Training, scoring and bundle creation |
| [training/report.py](../training/report.py) | pct and report-building script | Bundle metadata, outputs and provenance | After train.py |
| [training/camera_fixture.py](../training/camera_fixture.py) | Makes Y4M with an accepted held-out healthy photo | Pillow, NumPy, data and predictions | Before fixture browser checks |
| training/data/images, manifest and source catalogs | Local prepared JPEGs, label/group/source/split catalog and staged metadata | Preparation scripts and train.py | Populated by data commands, read by training |
| training/runs and final-training.log | Checkpoints, per-image outcomes, parity data, browser artifacts and epoch log | train, report, browser and verification scripts | Training/test runs |
| [training/provenance.json](../training/provenance.json), [DATASETS.md](../training/DATASETS.md), [EVALUATION.md](../training/EVALUATION.md) | Per-sample attribution, sources, evaluation evidence | Training and report script | Read for attribution and QA |
| [README.md](../README.md), [.gitignore](../.gitignore) | Setup notes and file ignore policy | Project commands; local logs ignored | Human reading and Git |

The browser never reads training/data. It only sees built assets plus its own IndexedDB records.