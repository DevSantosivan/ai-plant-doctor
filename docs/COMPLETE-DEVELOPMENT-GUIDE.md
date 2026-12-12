# AI Plant Doctor · Complete Development Guide

A step-by-step guide for teachers who are new to programming. You will create an empty folder, write a small first page, prepare labeled photos, train a model, connect it to a camera, and make the finished app work offline. The practice commands are instructions for you to run on your own machine.

## Start here

1. [Build the app from the beginning](#chapter-02)
2. [Classroom photo converter, complete code](#classroom-prep-example)
3. [Complete source listings for the project files](#source-listings)
4. [Verified original model results](#chapter-06)
5. [Classroom experiment](#chapter-12)

The main tutorial is in simple English. The original detailed reference chapters follow, including their code walkthroughs, diagrams and defense questions.

## Reference chapters

- [Project overview and stack](#chapter-01)
- [Project file map](#chapter-03)
- [Data and preprocessing](#chapter-04)
- [Model training and export](#chapter-05)
- [Evaluation and confidence](#chapter-06)
- [Frontend components and styling](#chapter-07)
- [Camera and inference](#chapter-08)
- [Results and IndexedDB](#chapter-09)
- [Offline setup and hosting](#chapter-10)
- [System flowcharts](#chapter-11)
- [Classroom procedure](#chapter-12)
- [Defense questions](#chapter-13)

<a id="chapter-02"></a>

## Build your own AI Plant Doctor on Windows

This is a **reconstructed learning sequence** based on the working project. It is not a record of the order in which the original files were created. The recorded model results belong to the original model. Your results will change with your photos and training run.

**Read first.** The commands below are for a teacher following the tutorial in a new folder on their own computer. This documentation update does not run those commands. You will create and type the source files yourself. The complete listings are in the [source appendix](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings). No command copies an existing application directory.

### Step 1 · Install and check the tools

1. Install [Visual Studio Code](https://code.visualstudio.com/download), the editor where you create and save files. A **terminal** is the window where you type commands. **PowerShell** is the terminal language used here.
2. Install [Node.js 24.15 or later in the 24 release line](https://nodejs.org/en/blog/release/v24.15.0). Node runs the build tools and local file server. Keep npm enabled. npm installs JavaScript **libraries**, which are reusable pieces of code. **Angular** is a framework that organizes the browser interface and its updates.
3. Install [Python 3.12 for Windows](https://docs.python.org/3/using/windows.html#installing-runtimes). Python is the language used to prepare photos, train the model and export it. If using the Python Install Manager, run the first command below. Skip it if you already have Python 3.12.
4. Open Windows Start, search for PowerShell, and open it. Run these from any folder.

~~~powershell
py install 3.12
node --version
npm.cmd --version
py -3.12 --version
~~~

**Checkpoint:** Node reports 24.x, npm prints its version and Python reports 3.12.x. The inspected environment used Node 24.22.1 and Python 3.12.16. If a command is missing, reopen PowerShell after installation. If you have a different Python launcher, use the full Python 3.12 executable path. The commands use npm.cmd to avoid the PowerShell script-policy issue that can affect npm.ps1.

### Step 2 · Create an empty project and save its configuration

From PowerShell, run:

~~~powershell
Set-Location $HOME
New-Item -ItemType Directory AI-Plant-Doctor-Practice
Set-Location .\AI-Plant-Doctor-Practice
New-Item -ItemType Directory src,public,scripts,training
Get-Location
Get-ChildItem -Name
~~~

If the folder already exists, choose a new name. In VS Code, select **File > Open Folder** and open that location. Select **Terminal > New Terminal**. Run all remaining terminal commands from this new project root unless a step says otherwise. In the Explorer sidebar, click **New File**, enter a filename with its extension, paste its complete listing and press **Ctrl+S**.

Create these first from the [complete listings](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings).

| File | What to recognize as you write it |
| --- | --- |
| package.json | scripts names the commands. dependencies is browser/runtime code. devDependencies holds the compiler, build tools and browser test tooling. |
| angular.json | The builder reads src/index.html, compiles src/main.ts and src/styles.scss, copies public assets, then writes dist/plant-doctor/browser. The serviceWorker option identifies the caching policy. |
| tsconfig.json | Gives TypeScript strict checking, browser types and the Angular template checks. |
| ngsw-config.json | Defines the eventual offline cache. Leave it in place even during the first-page exercise. That exercise does not register the worker. |
| scripts/serve.mjs | Node reads static files from the browser output folder. The address and port default to 127.0.0.1:4200. It does not calculate predictions. |

Now run from the new root:

~~~powershell
npm.cmd install
npm.cmd ls @angular/core @tensorflow/tfjs --depth=0
~~~

**Checkpoint:** npm creates node_modules and your own package-lock.json. The manifest in the appendix pins versions observed in the working project, including Angular 22.3.2 and TensorFlow.js 4.22.0. A later install from that same new lockfile can use npm.cmd ci. If npm cannot find package.json, check Get-Location and verify the file was saved as .json rather than .json.txt. A lockfile generated on a fresh install may still resolve different transitive dependencies from the original.

### Step 3 · Make a first page before adding the camera

Create these files in src. They are complete starter versions. You will replace them in Step 7.

**src/index.html**

~~~html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <base href="/">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Plant Doctor</title>
</head>
<body>
  <plant-doctor></plant-doctor>
</body>
</html>
~~~

**src/main.ts**

~~~typescript
import { Component, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({ selector: 'plant-doctor', templateUrl: './app.html' })
class App {
  readonly started = signal(false);
}

bootstrapApplication(App).catch(console.error);
~~~

**src/app.html**

~~~html
<main>
  <h1>AI Plant Doctor</h1>
  <p>Healthy Plant vs. Thirsty Plant</p>
  <button type="button" (click)="started.set(true)">Begin</button>
  @if (started()) {
    <p role="status">The page is working.</p>
  }
</main>
~~~

**src/styles.scss**

~~~scss
body { margin: 0; background: #f7f8f5; color: #17251e; font: 1rem/1.5 system-ui, sans-serif; }
main { max-width: 48rem; margin: auto; padding: 2rem 1rem; }
button { padding: .6rem 1rem; background: #174a36; color: white; border: 0; border-radius: 5px; font: inherit; }
button:focus-visible { outline: 2px solid #174a36; outline-offset: 3px; }
~~~

Read it in this order:

1. HTML creates the place where Angular inserts content. The custom tag matches selector in @Component. The viewport tag tells a phone how to scale the page.
2. TypeScript is JavaScript with type checking. The first import adds Component and signal. A **component** controls a piece of the page. A **signal** holds a value the page can observe.
3. The second import provides bootstrapApplication. The decorator connects this component to app.html. started begins false. bootstrapApplication starts the component, and catch reports a startup error in the browser console.
4. The template's (click) calls started.set(true). The @if reads started() and adds a message. Connecting the screen to a value or event is called **binding**.
5. SCSS defines the background, page spacing, button and visible keyboard focus.

~~~powershell
npm.cmd start
~~~

Open http://127.0.0.1:4200. **Checkpoint:** the title and Begin button appear. Clicking Begin displays *The page is working*. Press Ctrl+C in the terminal before the next build. If the terminal reports a compile error, open the named file and fix the first error. If port 4200 is busy, use $env:PLANT_PORT='4235' before starting, and use that port throughout subsequent browser tests.

### Step 4 · Collect labeled photos and prepare the dataset

A **dataset** is a set of examples with labels. A label describes the observed visual class. Decide it before seeing what the AI says.

1. Take clear photos of healthy-looking leaves, visibly dry or wilted leaves, and non-leaf controls such as paper, plastic or an empty scene. Include different leaves, backgrounds and lighting, so background or color alone is less informative. Leave ambiguous yellow leaves for discussion unless you have a defensible condition label. Keep personal information and faces out of the classroom collection.
2. Assign a different group name to each plant specimen or collection session, such as plant-01. Put all photos from one group in only one split. **Training** teaches the model. **Validation** selects weights and cutoffs. **Test** checks final performance on previously unseen groups.
3. Create the Python environment and write training/requirements.txt from the [source appendix](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings).

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\training\requirements.txt
.\.venv\Scripts\python.exe -c "import PIL, tensorflow; print(PIL.__version__, tensorflow.__version__)"
~~~

A **virtual environment** gives the project its own Python libraries. Calling its python.exe directly removes the need to activate it. **Checkpoint:** the command prints Pillow and TensorFlow versions. If it reports a missing module, run pip through that same executable and check that the requirements file was saved in training.

#### Route A · Classroom photos

For a beginner pilot, try about 30 train, 10 validation and 10 test photos **per class** from varied groups. These are learning targets, not evidence of accuracy. The trainer needs at least five usable images per class in each main split.

~~~powershell
foreach ($split in 'train','validation','test') {
  foreach ($label in 'healthy','dry-wilted','not-a-leaf') {
    New-Item -ItemType Directory -Force "classroom-photos/$split/$label"
  }
}
New-Item -ItemType Directory classroom-photos/train/healthy/plant-01
~~~

Create corresponding group folders under all nine split/class folders. Place photographs directly in their group folder. Use a unique group name across all splits. For example:

~~~text
classroom-photos/
  train/healthy/plant-01/photo01.jpg
  validation/dry-wilted/plant-08/photo09.jpg
  test/not-a-leaf/object-12/photo12.jpg
~~~

Type the [complete classroom preparation example](COMPLETE-DEVELOPMENT-GUIDE.md#classroom-prep-example) into training/classroom.py. This teaching helper follows the project's Pillow crop and pHash approach and writes the original trainer's manifest format. It is an instructional example in the documentation, not a file in the working application.

~~~powershell
.\.venv\Scripts\python.exe .\training\classroom.py
Get-Content .\training\data\manifest.json -TotalCount 14
~~~

**Checkpoint:** a split/class tally prints and the first manifest row shows path, label, group and split. The prepared JPEGs open as 384 × 384 squares. Images close to already seen photos may be skipped. If a tally is below five, add distinct photos to that class and split. Do not move photos from the test group into train to make the command pass.

#### Route B · The original published-data pipeline

Create training/prepare.py, challenges.py, enrich.py and calibration.py from the [complete listings](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings). Use these instead of Route A if you want to study the original collection process. Work in a separate learner folder or preserve your learner manifest first, because both routes write training/data/manifest.json.

~~~powershell
.\.venv\Scripts\python.exe .\training\prepare.py
.\.venv\Scripts\python.exe .\training\challenges.py
.\.venv\Scripts\python.exe .\training\challenges.py --merge
.\.venv\Scripts\python.exe .\training\enrich.py
.\.venv\Scripts\python.exe .\training\calibration.py
.\.venv\Scripts\python.exe .\training\calibration.py --merge
Get-Item .\training\data\manifest.json
~~~

The scripts obtain publisher labels and Commons metadata, store real photos, correct orientation, convert to RGB, center-crop, remove near duplicates, and assign recorded groups to splits. Supplementary scripts add hard examples and validation data. [Sources, licenses and original counts](04-DATASET-AND-IMAGE-PROCESSING.md)

**Checkpoint:** you have a manifest and the JPEGs it names. A rate limit, unavailable catalog or ZIP endpoint can stop or change a new collection. Try again later or use Route A. Do not assume a new download will recreate the original image count or scores.

### Step 5 · Train the model

Create training/train.py from the [full listing](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings). **Machine learning** learns patterns from examples. **Deep learning** does this using layers of calculations called a neural network. **Transfer learning** starts from weights another model has already learned, so you can reuse useful visual patterns.

1. Read dataset() first. It loads a photo as three red/green/blue channels and resizes it to 128 × 128. A **batch** is a group of photos processed together. This build uses up to 24.
2. In train(), the MobileNetV3-Small backbone starts with ImageNet weights. Freeze it for the first phase. The new Dense layer learns three output scores. **Softmax** makes these scores sum to approximately one.
3. Read fit(). An **epoch** is one pass through the training examples. **Loss** measures training error. Adam updates the changeable weights. Validation is measured separately. A **checkpoint** saves weights while training runs.
4. The second phase lets selected layers adjust at a smaller learning rate. The script keeps the checkpoint with the lowest measured validation loss across both phases. [Training code walkthrough](05-AI-MODEL-TRAINING.md)

~~~powershell
.\.venv\Scripts\python.exe .\training\train.py --epochs 3 --fine-tune-epochs 2
Get-ChildItem .\training\runs -Filter '*.h5'
~~~

The short settings are for learning. For the original phase deadlines use --epochs 12 --fine-tune-epochs 7. These are maximums, and early stopping may end a phase earlier.

**Checkpoint:** the terminal prints epoch rows with training and validation statistics, and training/runs contains transfer.weights.h5 and fine-tune.weights.h5. An initial download of ImageNet weights requires internet. If the script reports too few samples, fix dataset preparation. Small datasets may perform poorly. Accuracy from the training rows does not prove generalization.

### Step 6 · Evaluate, export and verify the model

The current train.py command performs evaluation and export in the **same run**, after training and validation-based threshold selection. Create training/report.py and scripts/verify-model.mjs from the [complete listings](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings), then run:

~~~powershell
Get-ChildItem .\public\model
Get-Content .\public\model\report.json
.\.venv\Scripts\python.exe .\training\report.py
node .\scripts\verify-model.mjs
~~~

1. Read the confusion matrix one row at a time. Rows are real classes. Columns are predictions. Add the diagonal and divide by the total for raw test accuracy. **Precision** asks how often predictions of a class were correct. **Recall** asks how many actual examples of a class were found. **F1** combines the two.
2. A **threshold** is the minimum score for accepting the top class. The script chooses it using validation photos. A low score can produce *Unable to classify*. **Coverage** is the fraction accepted. Compare coverage and accepted accuracy together. A single confidence score does not tell you overall accuracy.
3. Python freezes the trained calculation graph and writes model.json plus weights.bin. report.json contains input size, thresholds and scores from evaluation. These three files stay together in public/model. Do not type weights by hand. The parity script checks that exported TensorFlow.js scores match the Python scores on selected comparison photos.

**Checkpoint:** all three model files exist, a report is printed, and the parity script prints a pass. If model.json or weights.bin is missing, return to the training command and read its first error. If parity fails, check that the exported files and the parity fixture came from the same run. For comparison, the original grouped test measured **75.9% raw accuracy**, **77.8% coverage**, **80.2% accepted accuracy** and **17.6% raw dry/wilted recall**. Your scores must be reported separately. [Verified measurements and example errors](06-MODEL-EVALUATION.md)

### Step 7 · Write the full Angular app, storage and camera

Create src/model.ts and src/records.ts, then replace the four starter files under src with the [full versions](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings). The final main.ts references both model and records, so save all six files before building. Also create public/plant.svg and public/icons.svg using the listings and retain public/lucide-license.txt.

1. Write **model.ts** first. load() reads the model report and graph. predict() converts the square canvas into an RGB **tensor**, which is an array with a shape. After resizing and adding the batch dimension, the browser sends 1 × 128 × 128 × 3 values into the model. classify() picks the largest score and compares its cutoff. The model handles normalization internally.
2. Write **records.ts** next. IndexedDB is a database inside the browser. The code opens one store, assigns IDs, and waits for a transaction to finish before reporting success. Verify labels separately from predictions. [Exact schema and storage walkthrough](09-EXPERIMENT-AND-LOCAL-STORAGE.md)
3. In **main.ts**, read the constructor and go() before camera code. Signals hold the active page, current photo and current prediction. Hash navigation keeps page state in the address. The methods in app.html respond to user events.
4. Trace **startCamera()**. It asks MediaDevices for permission, sends the stream to video.srcObject and starts playback. **frame()** crops a centered square. **scan()** requests model scores, averages the latest five usable frames, and requires four agreeing labels and a matching newest frame. **upload()** uses one prediction without video stabilization. **stop()** releases tracks and timers. [Camera and inference walkthrough](08-LIVE-CAMERA-AND-INFERENCE.md)
5. Trace **record()** and the results bindings. The crop is saved as JPEG data, with prediction, confidence and timestamp. Enter Actual condition and optional notes. CSV exports text fields; print view includes test photos. [Frontend walkthrough](07-FRONTEND-CODING-TUTORIAL.md)

~~~powershell
npm.cmd start
~~~

Open http://127.0.0.1:4200. **Checkpoint:** start and stop camera, or use upload if permission is unavailable. Try one held-out photo of each type. Watch for real confidence and possible rescans. Record one sample, enter Actual condition in Results, reload, and verify the result remains. Test CSV and print preview. Enable the non-leaf test checkbox only when intentionally recording a non-leaf. Use the same browser profile and exact address to see your IndexedDB records. A dry sample may be misclassified or rejected, and is still useful experiment evidence.

### Step 8 · Add installation assets and verify offline startup

Create public/manifest.webmanifest from the full listing. It names the installable app and references local 192 and 512 PNG icons. If you do not have your own icons, the following creates simple matching-size icons **in your learner project** using Pillow. The SVG earlier is the visible header logo. The icon drawing here is a teaching alternative.

~~~powershell
@'
from pathlib import Path
from PIL import Image, ImageDraw

for size in (192, 512):
    icon = Image.new("RGB", (size, size), "#174A36")
    bounds = (size // 4, size // 6, 3 * size // 4, 5 * size // 6)
    ImageDraw.Draw(icon).ellipse(bounds, fill="#d8ebd8")
    icon.save(Path("public") / f"plant-{size}.png")
'@ | .\.venv\Scripts\python.exe -
npm.cmd run build
Get-ChildItem .\dist\plant-doctor\browser
node .\scripts\serve.mjs
~~~

A **service worker** is browser code that can serve cached files. ngsw-config.json asks Angular to prefetch the built bundle and model assets. The final bootstrap registers the generated worker. IndexedDB keeps tests, while Cache Storage keeps the built files and model. These are separate.

1. Open the same localhost address while the server is available. Wait for **Ready for offline use**.
2. In browser Developer Tools, open **Network** and select **Offline**. Reload the page at the same address and upload a held-out photo. Check that you get a prediction or an explicit rescan and can view saved records.
3. Restore **Online**. If the browser offers its **Install** action, use it. First-ever use in a browser profile requires the initial download. The model runs in the browser without Python or an inference API after setup.

**Checkpoint:** the build includes ngsw-worker.js, ngsw.json and model assets, and a network-disabled reload can classify an image. If offline reload fails, restore the network, check the worker controls the page and confirm the same origin. Avoid clearing site data unless you have backed up the results. Mobile or LAN camera access typically needs trusted HTTPS. [Offline implementation](10-OFFLINE-PWA.md)

Finally, compare the predictions with students' observations. Record uncertainty and errors. Visual conditions can prompt an investigation, but they cannot establish that the plant needs water. [Classroom procedure](12-CLASSROOM-PROCEDURE.md)

---

<a id="chapter-01"></a>

## 01 · Project overview

Ang **AI Plant Doctor** ay classroom tool para ikumpara ang visual prediction ng AI at ang observation ng tao. Makikita ang isang sample sa webcam o sa uploaded photo, lalabas ang classification at confidence, at puwedeng i-record ang test kasama ang sariling label at notes. Ang experiment ang central goal: **gaano ka-consistent ang model sa samples na pinili ng klase?**

Tatlong learned classes ang output order: **Healthy Leaf**, **Dry/Wilted Leaf**, **Not a Leaf**. Ang **Uncertain / Rescan** (nakikitang *Unable to classify* sa scanner) ay decision ng app kapag kulang ang confidence o hindi stable ang video. Walang ikaapat na output neuron. Whole-image classification ito sa isang square crop. Ang scanning guide ang tulong sa pag-frame; walang learned bounding box, mask, face recognition, o moisture sensor.

Manual na image processing ang crop, RGB conversion at resize. Supervised deep learning ang pagkatuto mula sa labeled photos gamit ang pretrained CNN na MobileNetV3-Small. Sa browser, frozen weights at TensorFlow.js ang nagko-compute ng predictions; pictures and records stay in the browser. Angular service worker ang nagpe-prefetch ng static app at model. IndexedDB ang hiwalay na storage para sa tests. Kailangan muna ng initial load mula sa localhost o trusted HTTPS.

### Ano ang makikita sa app?

- **Live Scanner** ang default. Camera, upload, confidence, Record result, at optional non-leaf tests.
- **Overview** ang Dashboard sa code. Real statistics at recent results mula sa browser records.
- **Results** ang Experiment Results sa code. Manual verification, notes, search, filter, pagination, CSV, print, at deletion.
- **Science Guide** ang classroom procedure at hydration caveat.
- **Model Information** ang actual architecture, size, split counts, test metrics at threshold.

### Actual stack

| Technology | Verified version/config | Papel at dahilan |
| --- | --- | --- |
| Angular Core, Common, Compiler, Platform Browser, Service Worker | 22.3.2 installed; CLI/build 22.3.0 | Standalone UI, signal updates, template rendering, production bundling, generated app cache. |
| TypeScript, HTML, SCSS | TS 6.0.3 installed; strict TypeScript at strict Angular templates | Typed app state, declarative layouts, responsive styling at print styling. |
| Node.js/npm | Node 24.22.1 observed; README specifies Node 24.15+ in major 24 | Node builds and serves static files. Lockfile pins resolved npm dependencies. |
| Python | 3.12.16 in the workspace venv | Dataset preparation, training, evaluation, export. Separate sa browser runtime. |
| TensorFlow, Keras, NumPy | 2.16.2, 3.15.1, 1.26.4 in requirements | CNN, gradient updates, tensor pipeline, scoring arrays at masks. |
| Pillow, ImageHash, Requests | 13.0.0, 4.3.2, 2.34.2 | RGB/JPEG crop at decode, near-duplicate pHash, HTTP source acquisition. Walang OpenCV call o dependency. |
| scikit-learn | 1.9.1 | Precision, recall, F1, accuracy at confusion matrix. |
| TensorFlow.js | 4.22.0 | Local frozen GraphModel loading at inference. |
| Canvas, MediaDevices, IndexedDB | Native browser APIs | Frame acquisition, image transforms, durable local records. |
| Playwright | 1.65.2 installed | Chromium regression at camera-fixture tests. |
| System font, Lucide SVG | CSS system font; local sprite and license | Actual UI typography at icons. Nasa dependencies pa ang Source Sans package, pero current stylesheet uses system-ui. |
| RxJS, tslib, buffer | Resolved 7.8.2, 2.9.1, 6.0.3 | Dependency/runtime support. Application state uses Angular signals. |

Evidence: [package manifest](../package.json), [lockfile](../package-lock.json), [Python requirements](../training/requirements.txt), [bootstrap](../src/main.ts#L339), [model report](../public/model/report.json).

### Evidence map

**Verified artifact** means directly readable source, recorded training log, report, or generated artifact. **Reconstruction** means a recommended coding order for a clean copy. Git has an initial project commit and a Vercel configuration commit, without a commit-by-commit record of the initial implementation. The existing README, files, logs, and checkpoints verify the pipeline. The [evaluation chapter](06-MODEL-EVALUATION.md) identifies what the measurements support.

---

<a id="chapter-03"></a>

## 03 · Project structure and reading map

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

---

<a id="chapter-04"></a>

## 04 · Dataset and image processing

### Saan galing ang labels?

| Source and license | Actual use |
| --- | --- |
| [Medicinal Plant Leaf Health v1](https://doi.org/10.17632/89rfgtxbdc.1), CC BY 4.0 | Publisher folders with Healthy or Dried. Dried subset is aloe. Other disease/chlorotic classes are outside the mapping. |
| [Soybean Leaf Wilt](https://doi.org/10.5281/zenodo.8256382), CC BY 4.0 | CSV expert ratings. 0 is the least-wilted comparator mapped to Healthy. 3–4 map to Dry/Wilted; 1–2 are omitted. |
| [RoseLeafSet v3](https://doi.org/10.17632/9g668bfhy5.3), CC BY 4.0 | Healthy and dry rose images from publisher's processed unaugmented archive, train only. |
| [Medicinal Leaf Dataset v1](https://doi.org/10.17632/k8m93ft9kk.1), CC BY 4.0 | Healthy mature aloe and onion publisher selections, train only. |
| [Centella Asiatica v2](https://doi.org/10.17632/hrx2kgphy5.2), CC BY 4.0 | Labeled single healthy and dried leaves, validation only. |
| [Wikimedia Commons](https://commons.wikimedia.org/), per-file CC BY, CC BY-SA, CC0 or public domain | Category-based non-leaf objects, supplemental dried examples, and individual challenge photos. File-level credit is in [provenance](../training/provenance.json). |

The frozen manifest has **1,644 distinct paths**, and I verified zero missing files for those paths and zero split overlap by recorded group ID. This is a check on the manifest keys, not proof of independent biological specimens. Additional files may exist in images/ without being part of training.

| Split | Healthy (0) | Dry/Wilted (1) | Not a Leaf (2) | Unlabeled | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Train | 587 | 335 | 320 | 0 | 1,242 |
| Validation | 121 | 57 | 46 | 0 | 224 |
| Test | 82 | 34 | 46 | 0 | 162 |
| Challenge | 0 | 3 | 11 | 2 | 16 |
| All | 790 | 429 | 423 | 2 | 1,644 |

### Reading the acquisition code

[training/prepare.py, lines 36–94](../training/prepare.py#L36) makes a Requests session per thread with retry policy. RemoteArchive asks for the last 65,536 bytes and expects HTTP 206. This gives the ZIP tail and size. seek/tell track virtual position in the ZIP. read serves bytes from cached tail where possible, otherwise fetches the exact byte range and validates Content-Range. zipfile treats it like a file, kaya selected members lang ang kukunin. open_archive can use the already-present soybean ZIP at training/data/soy.zip. A source outage may reduce the catalog.

**Exact label mapping and Commons acquisition** from [prepare.py:97](../training/prepare.py#L97):

```python
def medicinal():
    with ZipFile(RemoteArchive(MED)) as archive:
        candidates = [name for name in archive.namelist()
                      if PurePosixPath(name).suffix.lower() in (".jpg", ".jpeg", ".png")]
    groups = {}
    for name in candidates:
        parent = PurePosixPath(name).parent.as_posix()
        condition = parent.casefold()
        label = 1 if re.search(r"\bdried\b", condition) else 0 if re.search(r"\bhealthy\b", condition) else None
        if label is not None:
            groups.setdefault((parent, label), []).append(name)
    if not groups or not any(label == 1 for _, label in groups):
        raise ValueError(f"Publisher folder labels could not be mapped: {candidates[:10]}")
    rows = []
    for (parent, label), paths in sorted(groups.items()):
        paths = sorted(paths, key=lambda path: [int(piece) if piece.isdigit() else piece.casefold()
                                               for piece in re.split(r"(\d+)", path)])
        stride = max(1, len(paths) // 65)
        for n in range(0, len(paths), stride):
            name = paths[n]
            rows.append(dict(archive=MED, file=name, label=label, group=f"med:{parent}",
                             subtype="dry leaves" if label else "healthy leaves", source="Mendeley 89rfgtxbdc v1",
                             license="CC BY 4.0", attribution="Hossan, Sagor, Hasan and Assaduzzaman"))
    return rows


def soybean():
    rows = list(csv.DictReader(io.StringIO(get(SOY + "dataAnns_goodFiles.csv/content").text)))
    url = SOY_ARCHIVE
    with open_archive(url) as archive:
        names = {PurePosixPath(name).name: name for name in archive.namelist()}
    groups = {}
    for row in rows:
        score = int(row["Annotation"])
        if score in (0, 3, 4) and row["fullID"] in names:
            groups.setdefault((row["treatment_camera"], int(score >= 3)), []).append(row)
    items = []
    for (group, label), matching in sorted(groups.items()):
        matching = sorted(matching, key=lambda row: row["fullID"])
        for row in matching[::max(1, len(matching) // 24)]:
            items.append(dict(archive=url, file=names[row["fullID"]], label=label, group="soy:" + group,
                              subtype="wilted foliage" if label else "least-wilted foliage",
                              source="Zenodo 8256382", license="CC BY 4.0",
                              attribution="Study of Leaf Wilt in Soybean Plants", original_annotation=row["Annotation"]))
    if not items:
        raise ValueError("Soybean annotation filenames did not match the archive")
    return items


def commons(category, limit=35):
    params = dict(action="query", generator="categorymembers", gcmtitle="Category:" + category,
                  gcmtype="file", gcmlimit="100", prop="imageinfo", iiprop="url|extmetadata",
                  iiurlwidth=384, format="json", formatversion=2)
    result = []
    for _ in range(2):
        data = get(COMMONS, params=params).json()
        for page in data.get("query", {}).get("pages", []):
            info = page.get("imageinfo", [{}])[0]
            metadata = info.get("extmetadata", {})
            def field(name):
                return metadata.get(name, {}).get("value", "")
            license_name = field("LicenseShortName")
            author = field("Artist")
            if not re.match(r"^(CC BY(?:-SA)? [234]|CC0|Public domain)", license_name, re.I):
                continue
            if not info.get("thumburl") or not re.search(r"\.(png|jpe?g)$", page["title"], re.I):
                continue
            result.append(dict(url=info["thumburl"], file=page["title"], label=2, group="commons:" + (author or str(page["pageid"])),
                               subtype=CHALLENGE.get(category, category), source=info["descriptionurl"],
                               license=license_name, attribution=author, license_url=field("LicenseUrl"),
                               challenge_only=category == "Autumn leaves in yellow"))
        if len(result) >= limit or "continue" not in data:
            break
        params.update(data["continue"])
    random.Random(category).shuffle(result)
    return result[:limit]
```

- In medicinal(), list JPG/JPEG/PNG members. For each path, take the parent directory. Case-insensitive word matches convert dried → 1, healthy → 0. Anything unmatched is excluded. The guard checks usable labels. Natural numeric sorting and the stride sample each folder. The dict records source, group, subtype, and license.
- In soybean(), DictReader maps CSV column names. A basename lookup resolves fullID to its archive member. Filtering 0, 3, 4 and joining filenames rejects unused/unmatched rows. Grouping uses treatment_camera; sampling strides through sorted names. Both labels from the same camera retain one split group.
- In commons(), query the category and request image URL plus extmetadata. field() reads the metadata safely. The regex admits supported free-license families; extension and thumbnail checks filter inputs. Non-leaf rows are labeled 2 by category, so these are **weak labels**. Artist, or page ID fallback, groups samples. Continuation handles a second API page, and a seeded shuffle precedes the limit.

**Exact download, dedup and split code** from [prepare.py:175](../training/prepare.py#L175):

```python
def download(row):
    stem = hashlib.sha256((row["source"] + row["file"]).encode()).hexdigest()[:20]
    dest = ROOT / "images" / (stem + ".jpg")
    try:
        if not dest.exists():
            if "archive" in row:
                caches = getattr(LOCAL, "archives", {})
                if row["archive"] not in caches:
                    caches[row["archive"]] = open_archive(row["archive"])
                    LOCAL.archives = caches
                content = caches[row["archive"]].read(row["file"])
            else:
                content = get(row["url"]).content
            with Image.open(io.BytesIO(content)) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image = ImageOps.fit(image, (384, 384), method=Image.Resampling.BILINEAR)
                with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".part", delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                try:
                    image.save(temporary_path, format="JPEG", quality=90)
                    temporary_path.replace(dest)
                finally:
                    temporary_path.unlink(missing_ok=True)
        with Image.open(dest) as image:
            image.load()
            row["phash"] = int(str(imagehash.phash(image)), 16)
        row["path"] = dest.relative_to(ROOT).as_posix()
        return row
    except (OSError, requests.RequestException, ValueError) as error:
        print("Skipped", row["file"], str(error), flush=True)
        return None


def assign(groups, rows):
    ordered = sorted(groups)
    rng = random.Random(722)
    rng.shuffle(ordered)
    targets = [.7, .15, .15]
    totals = Counter(row["label"] for row in rows)
    counts = [Counter() for _ in targets]
    output = {}
    ordered.sort(key=lambda group: -len(groups[group]))
    for group in ordered:
        labels = Counter(row["label"] for row in groups[group])
        index = min(range(3), key=lambda i: sum(
            labels[c] * (counts[i][c] + labels[c] / 2) / max(1, totals[c] * targets[i])
            for c in labels))
        counts[index].update(labels)
        output[group] = ("train", "validation", "test")[index]
    return output


def prepare(cached_leaves=False, cached_only=False):
    (ROOT / "images").mkdir(parents=True, exist_ok=True)
    rows = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = [pool.submit(medicinal), pool.submit(soybean)]
        tasks += [pool.submit(commons, category) for category in NEGATIVES + ["Autumn leaves in yellow"]]
        for task in tasks:
            try:
                items = task.result()
                print("Cataloged", len(items), items[0]["source"] if items else "", flush=True)
                rows.extend(items)
            except (OSError, ValueError, requests.RequestException) as error:
                print("Source unavailable:", error, flush=True)
        if cached_only:
            rows = [row for row in rows if cached_image(row)]
        elif cached_leaves:
            rows = [row for row in rows if "archive" not in row or cached_image(row)]
        valid = [row for row in pool.map(download, rows) if row is not None]
    seen = []
    unique = []
    for row in valid:
        signature = row.pop("phash")
        if any((previous ^ signature).bit_count() <= 5 for previous in seen):
            continue
        seen.append(signature)
        unique.append(row)
    groups = {}
    for row in unique:
        if not row.get("challenge_only"):
            groups.setdefault(row["group"], []).append(row)
    assigned = assign(groups, [row for group in groups.values() for row in group])
    for row in unique:
        row["split"] = "challenge" if row.get("challenge_only") else assigned[row["group"]]
        if row.get("challenge_only"):
            row["label"] = None
    counts = Counter((row["split"], row["label"]) for row in unique)
    print(counts, flush=True)
    for split in ("train", "validation", "test"):
        if any(counts[split, label] < 5 for label in range(3)):
            raise ValueError(f"Insufficient independently grouped samples in {split}: {counts}")
    temporary = ROOT / "manifest.tmp"
    temporary.write_text(json.dumps(unique, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(ROOT / "manifest.json")

```

- SHA-256 of source plus filename gives a stable local destination. Existing paths can be reused. An archive row uses a thread-local ZIP handle, while a URL row uses Requests.
- Image.open decodes bytes via Pillow. exif_transpose corrects orientation, convert('RGB') drops extra channels or expands grayscale, and ImageOps.fit center-crops/resizes to 384 × 384 using bilinear resampling. A temporary .part and replace publish the JPEG atomically. quality=90 applies here; the browser records use .88 in a separate path.
- image.load forces decode even for cached files. pHash here is a visual signature, separate from the SHA-256 filename. Handled I/O, HTTP, or value errors print Skipped and yield None. Corrupt cached images can be skipped without being deleted.
- assign shuffles sorted group IDs with seed 722, processes larger groups first, scores candidate buckets against per-class targets 70/15/15, updates counts, and assigns an entire group to one split. Final counts differ after enrichment and calibration.
- prepare submits source tasks, catches supported catalog failures, optionally filters cached files, then runs download concurrently. XOR plus bit_count compares visual signatures; distance ≤5 drops near-duplicates. Yellow challenge-only rows use label None. The final checks require five of each class per main split and replace the manifest via a temporary file.
- [challenges.py:60](../training/challenges.py#L60) acquires individually named challenge photos and optional extras. [merge:80](../training/challenges.py#L80) removes challenge groups/near-duplicates from the main splits, reassigns remaining groups, and inserts eligible extras only into train. [enrich.py:46](../training/enrich.py#L46) adds rose, narrow healthy leaves and dead-leaf category photos after group/pHash checks. [calibration.py:16](../training/calibration.py#L16) samples 36 healthy and 36 dried candidates deterministically, then [merge:34](../training/calibration.py#L34) adds only non-near-duplicate validation rows; 71 Centella images were retained in the final run, derived from the validation count increase from 153 to 224.

### Training image versus live image

| Operation | Training path | Browser path |
| --- | --- | --- |
| Source | Publisher ZIP/thumbnail → Pillow | Video or image upload → HTML Canvas |
| Square | Center fit to 384² | Live center square uses .85 × smaller dimension. Upload uses full smaller dimension; both draw to 384². |
| RGB and resize | decode_jpeg(channels=3); tf.image.resize to 128² | tf.browser.fromPixels defaults to RGB; resizeBilinear to 128² |
| Tensor shape | Batch of up to 24 × 128 × 128 × 3 | 128 × 128 × 3 becomes 1 × 128 × 128 × 3 |
| Pixel scale | RGB float from resize, approx 0–255 | float32 RGB values approx 0–255 passed to TFJS graph |
| Normalize | MobileNetV3Small internal preprocessing rescales to approx −1 to 1 | Frozen graph includes the same preprocessing, no duplicate frontend /255 |
| Augment | Horizontal flip, rotation, zoom, contrast, brightness in train graph | No augmentation in the exported inference graph |
| Features | Learned CNN filters and global average pooling | Same frozen features and Dense/softmax head |

Actual pipeline code in [train.py:28](../training/train.py#L28):

```python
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
```

paths resolves prepared images; labels builds integer IDs. The None → 0 value is a placeholder to batch unlabeled challenge images and is not used as truth in the challenge report. from_tensor_slices pairs paths/labels. shuffle randomizes training examples. decode reads bytes and yields RGB plus the same label. The optional grayscale branch is for evaluation, expands back to three channels, and is not a scanner mode. map decodes in workers; batch groups examples; prefetch overlaps the next batch.

Exact browser source and shape-by-shape explanation are in [camera and inference](08-LIVE-CAMERA-AND-INFERENCE.md); augmentation and learned layers are in [training](05-AI-MODEL-TRAINING.md).

### Bias and limits

Photos are collected from reference sources. No separate synthetic labeled dataset is evidenced. Augmentation creates transformed training views of real photos; the Playwright fixture replays one real held-out photo. Artificial foliage photos are real photographs of test objects. Possible shortcuts include background, species, camera angle, lighting, dry vs visibly wilted source differences, and incidental plants in Commons categories. pHash and group splits reduce near-duplicate leakage within the recorded scheme; absent specimen identities and visually different views still limit guarantees. Layer activations can encode features automatically, but the repo offers no proof that a particular prediction relied on a particular leaf feature.

---

<a id="chapter-05"></a>

## 05 · Training, checkpoints, and export

### Goal and architecture

Train a supervised **three-class image classifier**. MobileNetV3-Small is an ImageNet-pretrained convolutional backbone (alpha 1.0, include_top=False, global average pooling, RGB input 128 × 128). Depthwise/pointwise convolution blocks learn spatial and channel patterns; MobileNetV3-style blocks use internal nonlinearities including ReLU/hard-swish and channel attention where configured by Keras. The application adds one Dense(3, softmax) head. Softmax maps three logits to relative scores that sum to about 1. Dropout(.25) regularizes training. See [source](../training/train.py#L44). The report artifact exposes graph operations if you want to inspect the exact exported network; the repo does not hand-write the backbone block definitions.

#### Actual training function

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

#### Paano gumagalaw ang weights?

For each batch (up to **24**), a forward pass outputs three scores. Sparse cross-entropy measures how little probability was assigned to the true class; class weighting adjusts the loss contribution. Backpropagation differentiates that loss against trainable parameters; Adam uses gradients and running gradient statistics to update them. Early filters may respond to edges/color interactions and later features to textures, shapes or source-specific signals. Walang fixed hand-coded leaf rule in the prediction path. In transfer learning, the head updates and the frozen backbone supplies features. In fine-tuning, selected convolutional parameters can change too. Validation images run forward-only and guide selection, without gradient updates.

#### Verified run

- The final local log reports **CPU**, 52 steps/epoch, defaults **12** transfer and **7** fine-tune maximums, and actual **8** and **4** epochs.
- Best transfer validation loss **0.8305** at epoch 5, with train **91.63%** and validation **66.07%** accuracy on that epoch. Best fine-tune validation loss **0.9924** at fine-tune epoch 1. The code chooses by lowest validation loss, so the evidence indicates the published run selected the transfer checkpoint even though fine-tuning was executed. Highest validation accuracy shown in transfer was **69.20%** at epoch 2. Last fine-tune train accuracy was **94.93%**, validation **64.29%**, and does not describe the chosen checkpoint.
- There are weights-only transfer.weights.h5 and fine-tune.weights.h5 files. The Keras log mentions a variable-count warning for optimizer state when switching checkpoint topology. The completed report and bundle are present. Export uses inference weights.

Sources: [final-training.log](../training/final-training.log), [train.py:185](../training/train.py#L185), [evaluation](06-MODEL-EVALUATION.md). On a **practice copy** with prepared manifest, the actual CLI is:

~~~powershell
.\.venv\Scripts\python.exe .\training\train.py --epochs 12 --fine-tune-epochs 7
.\.venv\Scripts\python.exe .\training\report.py
node .\scripts\verify-model.mjs
~~~

### Export a browser graph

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

---

<a id="chapter-06"></a>

## 06 · How to read the actual model evaluation

**Artifact** 1.0-442e171aef. Evidence: [report.json](../public/model/report.json), [EVALUATION.md](../training/EVALUATION.md), [per-image predictions](../training/runs/predictions.json), [final training log](../training/final-training.log). Separate ang training/validation loss history, grouped held-out test statistics, challenge observations, at classroom results.

### Epoch measurements

Final run reached 8 transfer and 4 fine-tune epochs on CPU. By validation loss, epoch 5 of transfer was selected per source logic and log: train accuracy **91.63%**, validation accuracy **66.07%**, val_loss **0.8305**. Highest transfer validation accuracy was **69.20%** (epoch 2, different checkpoint). Fine-tune epoch 4 reported **94.93%** train and **64.29%** validation. Those last-epoch values are not the test accuracy of the exported graph.

### Grouped test metrics

- **123 / 162 = 75.9%** raw top-1. Argmax lang, no rejection.
- **126 / 162 = 77.8%** coverage. Number of images passing their winning class threshold.
- **101 / 126 = 80.2%** accuracy among accepted. Rejected samples are excluded from this denominator. Correct-and-accepted across all test samples is **101 / 162 ≈ 62.3%** (derived).
- **46.9%** raw accuracy for grayscale-converted copies of the same test set. This is a diagnostic under color removal, separate from a new independent grayscale dataset.

| Actual ↓ / raw predicted → | Healthy | Dry/Wilted | Not a Leaf | Total |
| --- | ---: | ---: | ---: | ---: |
| Healthy | 80 | 1 | 1 | 82 |
| Dry/Wilted | 28 | 6 | 0 | 34 |
| Not a Leaf | 1 | 8 | 37 | 46 |

| Class | Precision | Recall | F1 | Cutoff |
| --- | ---: | ---: | ---: | ---: |
| Healthy | 73.4% | 97.6% | 83.8% | 50% |
| Dry/Wilted | 40.0% | 17.6% | 24.5% | 99% |
| Not a Leaf | 97.4% | 80.4% | 88.1% | 90% |

Precision = TP/(TP+FP): of those predicted healthy, 80 / 109. Recall = TP/(TP+FN): of actual healthy, 80 / 82. F1 = harmonic mean, 2 × precision × recall / (precision + recall). Support is the actual class count, row total. Diagonal is correct, off-diagonal reveals confusion. Twenty-eight of 34 actual dry/wilted were raw classified healthy; 24 of those 28 passed the Healthy cutoff. None of the 34 was correctly accepted as Dry/Wilted.

Actual calibration from [train.py:87](../training/train.py#L87):

```python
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
```

argmax chooses index for each validation image; max supplies confidence. For each label, candidate scores from .50 in .025 increments through .975 are checked. The boolean mask selects predicted-label matches at each cutoff. The first candidate with at least five accepted rows and ≥80% precision is selected. If none qualifies, .99 is fallback. The Dry/Wilted cutoff reflects this fallback. In application inference, the cutoff is used for the winning label. Actual live acceptance is further gated by five-frame agreement. These statistics come from individual photos, not five-frame sequences.

### Challenge and confidence

All 3 dry brown challenge photos returned Rescan even though 2 raw winners were Dry/Wilted. Two yellow leaves lacked ground truth; one returned Healthy at 77.5%, one Rescan (raw Not a Leaf at 87.9%). Green plastic and paper had both accepted Not a Leaf examples and rescans. Both hands and both empty wall backgrounds produced raw Not a Leaf and were rejected. Both selected artificial foliage samples and the rock were accepted non-leaf. These groups are small, domain-specific checks.

**A reported 99.3% face prediction** would mean that the highest softmax score for that input was 0.993 for Not a Leaf. In webcam mode it can be a max on averaged scores. The model is assigning an image class; it has no separate face/person recognizer. The available challenge report's verified 99.3% example is **brown paper**, not a face benchmark. No controlled face test or face-score evidence was found. Confidence describes relative scores for one input and isn't established as calibrated probability of correctness. Accuracy measures correct answers across a labeled population, with a stated denominator. Classroom accuracy is yet another measure using only manually verified local records.

Sample size, source/lighting biases, uncertain labels outside the controlled sets, weak dry recall, and failure on some mixed scenes limit generalization. Use as an experiment on visual classification, with hydration checked separately.

### Export verification versus model quality

For this documentation pass, I reran the read-only [TFJS parity check](../scripts/verify-model.mjs), which passed on 17 held-out images. It reconstructs the graph from local JSON/binary, reshapes stored 384×384 RGB bytes, resizes with the browser's TFJS settings and requires the biggest absolute output difference per photo versus Python TensorFlow to be below 0.002. Parity validates implementation consistency for those inputs; it does not improve recall or verify a physical camera.

---

<a id="chapter-07"></a>

## 07 · Frontend coding tutorial, beginner to advanced

Work in a separate practice folder. Read [development commands](02-DEVELOPMENT-PROCEDURE.md) before executing exercises. For each lesson, copy the idea, then explain the output in your own words.

### Lesson 1 · Angular entry point and deployable shell

**Objective and concept.** Make a standalone Angular app boot in a browser. [index.html](../src/index.html) defines plant-doctor. Angular connects that selector to App. Angular build compiles strict TS and templates, compiles SCSS, copies public/ assets and generates SW files. Actual bootstrap, [main.ts:339](../src/main.ts#L339):

```typescript
bootstrapApplication(App, {
  providers: [provideServiceWorker('ngsw-worker.js', { registrationStrategy: 'registerImmediately' })]
}).catch(console.error);
```

Line 339 boots App as the root component. The providers line registers ngsw-worker.js immediately when applicable. catch sends bootstrap failures to console. DatePipe, DecimalPipe, and PercentPipe are imported in the standalone component for templates. No Angular Router package is needed for this shell.

**Expected output** Live Scanner opens at the app root. **Common errors / troubleshooting** Blank page often means failed compile, wrong selector, or incorrect static path. Check npm run build, browser console and index root. **Practice** In the copy, identify the HTML host, source browser entry, and dist browser entry.

### Lesson 2 · Signals, templates, and navigation

**Objective and concept.** Understand reactive local state and route selection. Actual [main.ts:93](../src/main.ts#L93):

```typescript
  go(page: Page) {
    location.hash = page.toLowerCase().replaceAll(' ', '-');
    this.readPage();
  }

  private readPage() {
    const next = tabs.find(tab => tab.toLowerCase().replaceAll(' ', '-') === location.hash.slice(1)) ?? 'Live Scanner';
    if (next === this.page()) return;
    if (this.page() === 'Live Scanner') this.stop();
    this.message.set('');
    this.page.set(next);
    window.scrollTo(0, 0);
  }
```

go converts page name to lowercase hyphenated hash and calls readPage. readPage resolves hash back to an internal name, falls back to Live Scanner, avoids duplicate navigation, stops active scan when leaving, clears notices, updates page signal and scrolls to top. A hashchange listener also makes back/forward work. signal stores current value; computed derives current values from other signals. Template reads signal with parentheses, interpolates text with double braces, uses [prop] for property binding, (click)/(change) for events, @if for conditions, @switch for pages and @for with track for rows.

**Expected output** Click Results and URL ends in #experiment-results. Dashboard's display label is Overview and its hash stays #dashboard. **Common errors / troubleshooting** Calling a signal incorrectly or comparing to display names yields wrong rendering; distinguish Page strings from navigation labels. **Practice** Explain why changing a hash still works offline.

### Lesson 3 · Build pages and responsive views

**Objective and concept.** Connect state to screens; read the actual template page switches and matching class names.

| Page and code | TypeScript | Angular HTML | SCSS |
| --- | --- | --- | --- |
| [Dashboard / Overview](../src/app.html#L15) | modelStatus, entries, verified and computed accuracy, go('Live Scanner') | Intro, Start Experiment, summary dl and top 4 recent rows, genuine empty state | hero flex, stats grid, recent rows; stack/simplify on narrow screens |
| [Live Scanner](../src/app.html#L32) | live, preview, cameraAspect, guideSize, prediction, canRecord, start/stop/upload/record | #video binds ViewChild, corner guide, toolbar, conditional classification+confidence, non-leaf checkbox | 7:3 grid, object-fit contain, viewport height cap, neutral surfaces; stack at ≤700px |
| [Experiment Results / Results](../src/app.html#L73) | query/filter/current/visible, actual, edit, correct, exportCsv, print, confirm/remove | Search and filter, horizontally scrollable table, condition select and notes textarea, dialog, hidden print-only full report | flex actions, table wrapper, input states, pagination and print rules |
| [Science Guide](../src/app.html#L114) | generic page signal/selection | Six static article sections about concept/question/materials/procedure/records/conclusion | .reading max width, dividers and list spacing |
| [Model Information](../src/app.html#L125) | report signal copied after LeafModel loads, offline | Actual stats, per-class table, confusion matrix, dataset sources and split counts | Same stats and tables as other pages, scroll containers on narrow screens |

Actual [responsive styles](../src/styles.scss#L128):

```scss
@media (max-width: 900px) {
  .top-inner { flex-wrap: wrap; padding-block: 9px; gap: 5px 10px; }
  nav { order: 3; flex: 0 0 100%; flex-wrap: wrap; }
  .view { max-height: 65dvh; }
}
@media (max-width: 700px) {
  main { padding-top: 18px; }
  .scanner { grid-template-columns: minmax(0, 1fr); gap: 12px; }
  .hero { align-items: flex-start; flex-direction: column; }
  .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stats div:nth-child(odd) { border-inline-start: 0; }
  .stats div:nth-child(n+3) { border-top: 1px solid var(--border); }
  .recent time { display: none; }
  .recent { grid-template-columns: 38px auto minmax(0, 1fr) auto; gap: 6px; font-size: .875rem; }
  .recent img { width: 38px; height: 38px; }
}
@media (max-width: 420px) {
  nav button { font-size: .8125rem; padding-inline: .45rem; }
  .camera-toolbar, .camera-heading { padding-inline: 10px; }
  .camera-toolbar button, .camera-toolbar .button { padding-inline: .5rem; }
}
```

The 900px block wraps navigation and caps preview by viewport; the 700px block stacks scanner, moves hero content vertically and changes stats layout; 420px tightens controls without removing labels. System typography, central CSS variables and Lucide sprite apply across screens. **Expected output** At narrow sizes, page content fits and wide tables scroll inside their wrappers. **Troubleshooting** If page scrolls horizontally, check overflow containment and absolutely positioned offscreen elements in the table. **Practice** At 390px, trace the selector that moves prediction below camera.

### Lesson 4 · Connect the classifier

**Objective and concept.** Load a frozen model and format a decision. Use [model.ts](../src/model.ts) and [chapter 08](08-LIVE-CAMERA-AND-INFERENCE.md) for the full exact code. From [model.ts:53](../src/model.ts#L53):

```typescript
  classify(scores: number[]): Prediction {
    const confidence = Math.max(...scores);
    const index = scores.indexOf(confidence);
    return { confidence, label: confidence >= this.report!.thresholds[index] ? classes[index] : uncertain };
  }
```

Math.max gives the winner's confidence. indexOf gives the class position. The third line compares against the corresponding report threshold; rejected results keep the measured score. **Expected output** Three valid scores map to a class or Rescan. **Troubleshooting** A 404 or unsupported tensor output leads to unavailable/inference error. Verify public/model files and the browser Network panel. **Practice** Trace the results for [0.30, 0.65, 0.05] and [0.10, 0.02, 0.88] with current cutoffs.

### Lesson 5 · Webcam, ROI, and temporal stability

**Objective and concept.** Secure MediaDevices permission, real frames and cautious decisions. Actual geometry code, [main.ts:208](../src/main.ts#L208):

```typescript
  private frame(source: CanvasImageSource, width: number, height: number, fraction = 1) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 384;
    const size = Math.min(width, height) * fraction;
    canvas.getContext('2d')!.drawImage(source, (width - size) / 2, (height - size) / 2, size, size, 0, 0, 384, 384);
    return canvas;
  }
```

Create canvas and size it to 384². Compute a square from the smaller source side and the fraction. drawImage takes an explicit center ROI plus destination coordinates; return canvas for inference. **Expected output** A live result after five analyzed frames, upload after one classification. **Common errors / troubleshooting** Insecure origin, denied permissions, or missing camera. Try localhost/trusted HTTPS, check browser permissions, use upload. **Practice** For 1280 × 720 live video, calculate the crop size and offsets. Check your solution against the [scanner chapter](08-LIVE-CAMERA-AND-INFERENCE.md).

### Lesson 6 · Record, verify, and calculate

**Objective and concept.** Separate prediction from observed labels. Actual [accuracy computation](../src/main.ts#L25):

```typescript
  readonly entries = signal<RecordEntry[]>([]);
  readonly verified = computed(() => this.entries().filter(row => row.actual));
  readonly accuracy = computed(() => {
    const verified = this.verified();
    return verified.length ? verified.filter(row => row.actual === row.label).length / verified.length : null;
  });
```

entries holds saved rows. verified filters rows with nonempty actual. accuracy counts exact class matches divided by verified size or returns null. **Expected output** A new record is pending; choosing observed condition updates classroom accuracy. **Troubleshooting** A new host or port gives a new IndexedDB origin; match your original URL before concluding data is missing. **Practice** For four correct, one incorrect, and three pending records compute accuracy; explain what happens when one pending Rescan is verified. See [full storage code](09-EXPERIMENT-AND-LOCAL-STORAGE.md).

### Lesson 7 · Add offline boot and prove it

**Objective and concept.** Separate service worker cache from records and prove both work. Actual [ngsw-config.json](../ngsw-config.json):

```json
{
```

index is the entry point. classroom group uses prefetch to cache build output matching /**, including model. Angular build generates worker and its runtime manifest; browser registration is in Lesson 1. **Expected output** Ready for offline use and a working reload after disconnect. **Troubleshooting** First-time offline cannot initialize; wait for a controlling SW on the same origin. **Practice** Inspect Cache Storage and IndexedDB in DevTools and identify the model weights in one versus tests in the other. See [offline chapter](10-OFFLINE-PWA.md).

### Lesson 8 · Reproduce and audit the data/model in the practice copy

**Objective and concept.** Track data provenance, group splits, training checkpoint selection, and browser parity. Actual [train.py:75](../training/train.py#L75):

```python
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

Transfer fit uses .002. Then enable backbone trainability, freeze all earlier layers and all BatchNorm. Fine-tune uses .00008. min(best) selects validation loss; inference uses those weights. **Expected output** A report, weights and graph, with metrics that can differ from the historical artifact. **Troubleshooting** Data fetch errors, missing class support, ImageNet download failure and dependency mismatch should be diagnosed from logs. Inspect the grouped data and local artifacts before changing training options. **Practice** Find the best validation epoch in the retained log and explain why it differs from the epoch with the best validation accuracy. Run commands from chapters [02](02-DEVELOPMENT-PROCEDURE.md) and [05](05-AI-MODEL-TRAINING.md) only in a practice copy.

---

<a id="chapter-08"></a>

## 08 · Live Camera and local AI inference

### Model load and tensor preparation

Exact [src/model.ts](../src/model.ts#L1):

```typescript
import * as tf from '@tensorflow/tfjs';

export const classes = ['Healthy Leaf', 'Dry/Wilted Leaf', 'Not a Leaf'] as const;
export type LeafClass = typeof classes[number];
export const uncertain = 'Uncertain / Rescan';
export interface Prediction { label: LeafClass | typeof uncertain; confidence: number }
export interface Report {
  version: string; architecture: string; size: number; input: number; thresholds: number[];
  accuracy: number; coverage: number; acceptedAccuracy: number | null; confusion: number[][];
  classes: { label: string; precision: number; recall: number; f1: number; support: number }[];
  counts: Record<string, number[]>; sources: string[];
}

export class LeafModel {
  report?: Report;
  private graph?: tf.GraphModel;

  async load() {
    const response = await fetch('model/report.json');
    if (!response.ok) throw new Error('The local model report is missing.');
    const report: Report = await response.json();
    if (report.thresholds.length !== classes.length) throw new Error('Invalid model metadata.');
    await tf.ready();
    const graph = await tf.loadGraphModel('model/model.json');
    this.graph = graph;
    this.report = report;
  }

  async predict(source: HTMLCanvasElement): Promise<number[]> {
    if (!this.graph || !this.report) throw new Error('The local model is unavailable.');
    const graph = this.graph;
    const input = this.report.input;
    const output = tf.tidy(() => {
      const pixels = tf.browser.fromPixels(source);
      const resized = tf.image.resizeBilinear(pixels, [input, input], false, true);
      const result = graph.predict(resized.toFloat().expandDims(0));
      if (!(result instanceof tf.Tensor)) {
        throw new Error('The local model returned an unsupported output.');
      }
      return result;
    });
    try {
      const probabilities = Array.from(await output.data());
      if (probabilities.length !== classes.length || probabilities.some(value => !Number.isFinite(value))) {
        throw new Error('The local model returned an invalid prediction.');
      }
      return probabilities;
    } finally {
      output.dispose();
    }
  }

  classify(scores: number[]): Prediction {
    const confidence = Math.max(...scores);
    const index = scores.indexOf(confidence);
    return { confidence, label: confidence >= this.report!.thresholds[index] ? classes[index] : uncertain };
  }
}
```

| Lines | What happens |
| --- | --- |
| 3–12 | Fixed order mirrors training 0/1/2. Prediction has label plus number in 0–1. Report type describes app metadata. The report JSON has additional fields such as grayscaleAccuracy. |
| 14–16 | LeafModel keeps metadata and a graph reference. App creates one model instance. |
| 18–27 | Fetch relative report JSON, check HTTP status, parse, and ensure threshold count matches classes. tf.ready waits for a TensorFlow.js backend. loadGraphModel reads model.json and requests the manifest's weights.bin from the same origin. Assign fields after success. App constructor updates readiness, or shows Local model unavailable. |
| 29–40 | Input is a 384² Canvas. Guard against missing model. Inside tf.tidy, fromPixels yields H×W×3 RGB, resizeBilinear yields 128×128×3, toFloat gives float32 and expandDims(0) adds batch: [1,128,128,3]. Tensor values stay on approximately 0–255 scale; network owns normalization. predict runs a whole-image forward pass on frozen parameters and returns one Tensor. |
| 41–50 | output.data waits for score values and Array.from creates normal JS numbers. Count and finite checks detect invalid outputs. finally disposes the retained output tensor; tf.tidy already releases intermediate tensors it owns. |
| 53–57 | Take max as confidence; first its index maps to class order. Accept at or above the per-class threshold. Otherwise emit Uncertain / Rescan with the confidence preserved. |

Walang Python or inference HTTP API during scanning. Node hosting serves files only. Exact training export is in [chapter 05](05-AI-MODEL-TRAINING.md).

### Start Camera through cleanup

Actual [src/main.ts:112](../src/main.ts#L112):

```typescript
  stop() {
    this.run++;
    if (this.stream) this.camera.set('Available (camera stopped)');
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = undefined;
    window.clearTimeout(this.timer);
    this.resize?.disconnect();
    this.resize = undefined;
    this.cameraEvents?.abort();
    this.cameraEvents = undefined;
    this.guideSize.set(0);
    this.cameraAspect.set('16 / 10');
    this.live.set(false);
    this.busy.set(false);
    this.preview.set('');
    this.prediction.set(null);
    this.history = [];
    this.lastFrame = undefined;
  }

  async startCamera(switchCamera = false) {
    if (!navigator.mediaDevices?.getUserMedia) {
      this.message.set('Camera access requires localhost or a trusted HTTPS connection. You can upload a photo.');
      return;
    }
    const wasFacing = this.facing;
    const previousDevice = this.stream?.getVideoTracks()[0]?.getSettings().deviceId;
    this.stop();
    if (switchCamera) this.facing = this.facing === 'user' ? 'environment' : 'user';
    const run = this.run;
    this.busy.set(true);
    this.message.set('');
    try {
      const request = (options: MediaTrackConstraints) => navigator.mediaDevices.getUserMedia({
        audio: false,
        video: { ...options, width: { ideal: 1280 } }
      });
      const stream = await request({ facingMode: switchCamera ? { exact: this.facing } : { ideal: this.facing } })
        .catch(error => {
          if (!switchCamera || run !== this.run || !['OverconstrainedError', 'NotFoundError'].includes(error.name)) throw error;
          const other = this.videoDevices.find(device => device.deviceId && device.deviceId !== previousDevice);
          if (!other) throw error;
          return request({ deviceId: { exact: other.deviceId } });
        });
      const video = this.video?.nativeElement;
      if (run !== this.run || !video) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      this.stream = stream;
      const track = stream.getVideoTracks()[0];
      const facing = track.getSettings().facingMode;
      if (facing === 'user' || facing === 'environment') this.facing = facing;
      track.addEventListener('ended', () => {
        if (run !== this.run) return;
        this.stop();
        this.camera.set('Disconnected');
        this.message.set('The camera disconnected. Reconnect it or upload a photo.');
      });
      video.srcObject = stream;
      await video.play();
      if (run !== this.run) return;
      const sizeGuide = () => {
        if (!video.videoWidth || !video.videoHeight) return;
        this.cameraAspect.set(`${video.videoWidth} / ${video.videoHeight}`);
        const scale = Math.min(video.clientWidth / video.videoWidth, video.clientHeight / video.videoHeight);
        this.guideSize.set(Math.min(video.videoWidth, video.videoHeight) * scale * .85);
      };
      this.resize = new ResizeObserver(sizeGuide);
      this.resize.observe(video);
      this.cameraEvents = new AbortController();
      video.addEventListener('resize', sizeGuide, { signal: this.cameraEvents.signal });
      sizeGuide();
      this.live.set(true);
      this.camera.set('Connected');
      void navigator.mediaDevices.enumerateDevices().then(devices => {
        if (run !== this.run) return;
        this.videoDevices = devices.filter(device => device.kind === 'videoinput');
        this.cameraCount.set(this.videoDevices.length);
      }).catch(() => {});
      void this.scan(run, video);
    } catch (error) {
      if (run !== this.run) return;
      this.stop();
      this.facing = wasFacing;
      const name = (error as DOMException).name;
      const detail = name === 'NotAllowedError' ? 'Camera permission was denied.'
        : name === 'NotFoundError' || name === 'OverconstrainedError' ? 'The requested camera was not found.'
        : 'The camera could not start. It may be in use by another app.';
      this.camera.set(detail);
      this.message.set(detail + ' You can upload a photo.');
    } finally {
      if (run === this.run) this.busy.set(false);
    }
  }

  private frame(source: CanvasImageSource, width: number, height: number, fraction = 1) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 384;
    const size = Math.min(width, height) * fraction;
    canvas.getContext('2d')!.drawImage(source, (width - size) / 2, (height - size) / 2, size, size, 0, 0, 384, 384);
    return canvas;
  }

  private async scan(run: number, video: HTMLVideoElement) {
    if (run !== this.run) return;
    try {
      if (this.report() && video.videoWidth && video.readyState >= 2) {
        const canvas = this.frame(video, video.videoWidth, video.videoHeight, .85);
        const scores = await this.model.predict(canvas);
        if (run !== this.run) return;
        this.history = [...this.history.slice(-4), scores];
        if (this.history.length === 5) {
          const mean = scores.map((_, index) => this.history.reduce((sum, frame) => sum + frame[index], 0) / 5);
          const result = this.model.classify(mean);
          const votes = this.history.filter(frame => this.model.classify(frame).label === result.label).length;
          const stable = votes >= 4 && this.model.classify(scores).label === result.label;
          this.prediction.set(stable ? result : { label: uncertain, confidence: result.confidence });
          this.lastFrame = canvas;
        }
      }
    } catch {
      if (run !== this.run) return;
      this.prediction.set(null);
      this.message.set('Local inference failed. Restart the camera or try an uploaded photo.');
      return;
    }
    if (run === this.run) this.timer = window.setTimeout(() => void this.scan(run, video), 220);
  }
```

| Lines | Chronological walkthrough |
| --- | --- |
| 112–130 | stop advances monotonically increasing run token. Tracks stop, timer clears, ResizeObserver disconnects, abort controller removes resize listener, and signals/history/lastFrame reset. This also runs when leaving scanner and on pagehide. |
| 132–144 | If secure-context API is missing, show localhost/HTTPS message. Capture prior facing/device before stopping previous feed. Decide desired facing, keep current run token, set busy, clear errors. |
| 146–156 | Request MediaDevices.getUserMedia with audio disabled, width ideal 1280 and facing ideal for normal start; exact for switching. For unsupported facing on a switch, try another video device ID. Browser handles permission. |
| 157–171 | Stale run or missing ViewChild stops newly acquired tracks. Save stream, remember actual facing if exposed, listen for unexpected track end, assign video.srcObject, await video.play(). |
| 172–191 | Guard stale run after await. Callback derives native ratio and computes preview scale with min of width/height fit; guide uses 85% of the scaled smaller side. Observe dimensions, set camera connected, enumerate video inputs, and start scan. |
| 192–206 | Catch current-run errors and stop. Restore prior facing. Give specific denied/not-found/unavailable message. finally clears busy for the current run only. |
| 208–214 | ROI from video or image. Create 384 square canvas. Source square side is min(width,height)×fraction. Source X and Y center it; drawImage resamples to destination. At 1280×720, live ROI side is 612, x=334 and y=54. Preview uses object-fit contain and can show more than this ROI. |
| 216–224 | Skip stale run, wait until model and readable video exist, capture .85 crop, await model.predict, check stale run again. Keep previous four and new score vector. |
| 225–232 | With five frames, average **each class score**. Threshold-classify mean and each frame. Stable requires at least four agreeing labels and newest matching. Otherwise output uncertain using the max averaged score. Store most recent captured canvas for Record. |
| 234–240 | Current-run errors clear prediction and stop scheduling that loop. Otherwise queue next scan with a 220 ms delay after current processing. This is not fixed FPS and no overlapping recursive predictions are scheduled. |

Exact upload, [main.ts:242](../src/main.ts#L242):

```typescript
  async upload(target: EventTarget | null) {
    const input = target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;
    this.stop();
    const run = this.run;
    this.message.set('');
    this.busy.set(true);
    const url = URL.createObjectURL(file);
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      if (run !== this.run) return;
      const canvas = this.frame(image, image.naturalWidth, image.naturalHeight);
      this.preview.set(canvas.toDataURL('image/jpeg', .88));
      if (!await this.modelReady || run !== this.run) return;
      const prediction = this.model.classify(await this.model.predict(canvas));
      if (run !== this.run) return;
      this.lastFrame = canvas;
      this.prediction.set(prediction);
    } catch {
      if (run === this.run) this.message.set('The photo could not be scanned. Try another JPEG, PNG, or WebP image.');
    } finally {
      URL.revokeObjectURL(url);
      if (run === this.run) this.busy.set(false);
    }
  }
```

Read file and reset input so reselecting it can trigger change. Stop camera/old scan; assign object URL to Image and await decode. After stale check, use full centered square and make .88 JPEG preview. Wait for model; classify once without frame stabilization. Store original canvas used for inference. Decode/inference errors show a generic photo message. finally revokes object URL and clears busy. The model stays resident for future inputs.

The template at [app.html:52](../src/app.html#L52) binds prediction() to conditional text, actual PercentPipe score, and progress bar. If accepted Not a Leaf, shows **No leaf detected** and no leaf condition. A checkbox enables intentional recording, enforced again by record(). Uncertain can be recorded as an experiment outcome. Healthy is green, Dry/Wilted is amber. The app's label is about appearance.

| Input | Intended behavior | Verified evidence |
| --- | --- | --- |
| Healthy leaf | Healthy if class wins and passes checks | 80/82 test raw correct; the browser QA fixture came from a held-out healthy photo. |
| Dry/Wilted | Show Dry/Wilted when accepted | 6/34 raw correct and 0 correctly accepted in grouped test. Three brown challenge photos all Rescan. |
| Yellow | Can receive any class/Rescan; no yellow neuron | Two unlabeled challenge examples had Healthy and Rescan respectively. |
| Human face | Expected non-leaf control, but result can vary | No controlled face test found. Hand photos are a different challenge and both returned Rescan. |
| Plastic or paper | Non-leaf when confident, otherwise may rescan/misclassify | Small challenge includes accepted and rejected samples for both. |
| Empty scene | Non-leaf or uncertain depending on actual scores | Two empty wall backgrounds raw Not a Leaf, both rescanned. |
| Ambiguous/mixed | Rescan if under threshold or insufficient frame agreement | Browser QA checked a low-confidence upload and initial stability delay; field generalization is not guaranteed. |

[Browser QA](../scripts/browser-check.mjs) uses simulated camera media and real local inference. Existing records include screenshots and PDF under training/runs/browser. Physical device permission and front/rear switching were not independently verified on actual hardware.

---

<a id="chapter-09"></a>

## 09 · Experiment recording and browser storage

### Schema and service

Exact [src/records.ts](../src/records.ts#L1):

```typescript
import { LeafClass, Prediction } from './model';

export interface RecordEntry extends Prediction {
  id: number; image: string; actual: LeafClass | ''; notes: string; date: string;
}
export class Records {
  private db = new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open('ai-plant-doctor', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('tests', { keyPath: 'id', autoIncrement: true });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });

  private async run<T>(mode: IDBTransactionMode, action: (store: IDBObjectStore) => IDBRequest<T>) {
    const db = await this.db;
    return new Promise<T>((resolve, reject) => {
      const transaction = db.transaction('tests', mode);
      const request = action(transaction.objectStore('tests'));
      transaction.oncomplete = () => resolve(request.result);
      transaction.onabort = () => reject(transaction.error);
    });
  }

  list() { return this.run('readonly', store => store.getAll()); }
  add(record: Omit<RecordEntry, 'id'>) { return this.run('readwrite', store => store.add(record)); }
  async edit(id: number, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    const db = await this.db;
    return new Promise<void>((resolve, reject) => {
      const transaction = db.transaction('tests', 'readwrite');
      const store = transaction.objectStore('tests');
      const lookup = store.get(id);
      lookup.onsuccess = () => {
        if (lookup.result) store.put({ ...lookup.result, ...patch });
      };
      transaction.oncomplete = () => resolve();
      transaction.onabort = () => reject(transaction.error);
    });
  }
  remove(id: number) { return this.run('readwrite', store => store.delete(id)); }
  clear() { return this.run('readwrite', store => store.clear()); }
}
```

- Lines 1–5 extend Prediction (label and confidence) with generated numeric id, JPEG data URL image, actual dropdown label or empty sentinel, notes, and ISO timestamp.
- Lines 6–12 open **ai-plant-doctor**, version **1**. First upgrade creates **tests** keyed by id with autoIncrement. The Promise resolves database connection or rejects on error.
- Lines 14–22 wait for the database, start a read-only or read-write transaction, invoke the passed request on the store, and resolve at transaction completion. Abort means failure; a request result alone is not the commit.
- Lines 24–25 read all and add a row whose id the store supplies.
- Lines 26–37 read-modify-write in one read-write transaction. Partial/Pick limits edits to actual and notes; missing record results in no update. The preserved prediction provides a stable comparison.
- Lines 39–40 delete one ID or clear records. Clear does not rebuild the store or promise a reset of its ID counter.

### Scanner → result row → export

Exact [src/main.ts:272](../src/main.ts#L272):

```typescript
  async record() {
    const prediction = this.prediction();
    if (!prediction || !this.canRecord() || !this.lastFrame || this.saving()) return;
    this.saving.set(true);
    try {
      const id = await this.records.add({ ...prediction, image: this.lastFrame.toDataURL('image/jpeg', .88), actual: '', notes: '', date: new Date().toISOString() });
      await this.refresh();
      this.message.set('Test ' + id + ' recorded. Verify the observation in Experiment Results.');
    } catch {
      this.message.set('This test could not be stored on this device.');
    } finally {
      this.saving.set(false);
    }
  }

  async edit(row: RecordEntry, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    try {
      await this.records.edit(row.id, patch);
      await this.refresh();
    } catch {
      this.message.set('The observation could not be saved.');
    }
  }

  async remove() {
    const selection = this.confirmation();
    this.confirmation.set(null);
    try {
      if (selection === 'clear') await this.records.clear();
      else if (selection !== null) await this.records.remove(selection);
      await this.refresh();
    } catch {
      this.message.set('The local records could not be deleted.');
    }
  }

  confirm(dialog: HTMLDialogElement, selection: number | 'clear') {
    this.confirmation.set(selection);
    dialog.showModal();
  }

  value(target: EventTarget | null) { return (target as HTMLInputElement).value; }
  actual(target: EventTarget | null): LeafClass | '' {
    return classes.find(label => label === this.value(target)) ?? '';
  }
  correct(row: RecordEntry) { return !row.actual ? 'Pending' : row.actual === row.label ? 'Correct' : 'Incorrect'; }

  exportCsv() {
    const escape = (value: unknown) => {
      const string = String(value);
      const protectedValue = /^\s*[=+@-]|^[\t\r\n]/.test(string) ? "'" + string : string;
      return '"' + protectedValue.replaceAll('"', '""') + '"';
    };
    const rows = this.entries().map(row => [row.id, row.actual, row.label, (row.confidence * 100).toFixed(1) + '%', this.correct(row), row.notes, row.date]);
    const csv = [['Test number', 'Actual condition', 'AI prediction', 'Confidence', 'Outcome', 'Notes', 'Date and time (UTC)'], ...rows]
      .map(row => row.map(escape).join(',')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'plant-doctor-experiment.csv';
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  print() { window.print(); }
```

record() blocks missing prediction/lastFrame, repeated clicks during save, and non-leaf cases without explicit opt-in. The current frame serializes to JPEG at .88. Prediction is spread into the row with empty actual/notes and a new UTC ISO timestamp. refresh sorts by descending id and corrects out-of-range pagination; the template re-renders on signal update. Success/failure feedback is shown. The capture is the last analyzed square, while the live score can summarize five frames.

edit() uses the actual/notes patch and refreshes. remove() checks selected ID versus 'clear' and uses the appropriate IndexedDB method, then refreshes. confirm() presents a modal, with commit only after confirming. actual() validates dropdown input against the three real labels. correct() returns Pending for empty actual, else exact equality. A verified Uncertain / Rescan normally counts as Incorrect because it cannot equal the actual dropdown class.

csv escape() converts to string, prefixes a single quote for formula-like leading text, doubles embedded quotes and wraps fields in quotes. The exported snapshot includes **all records**, metadata and UTC date; no JPEG bytes in CSV. Join columns with commas and CRLF rows, add UTF-8 BOM, create Blob URL, click download, then revoke URL. print() invokes native window.print(); [app.html:102](../src/app.html#L102) renders a separate print-only full table including images and notes, with [SCSS print rules](../src/styles.scss#L150).

### Reading historical results and calculating accuracy

[Signals in main.ts:26](../src/main.ts#L26) compute verified and exact matches / verified count. No verified results means null and an empty display value. Example: 8 correct, 2 incorrect, 3 pending means **80%**, denominator 10. Results UI filters by query matching id/label/actual/notes/date and filter matching all, unverified or prediction label. Visible page uses 8 rows. Search/pagination affect the screen view; published CSV and printed report read entries() in full.

IndexedDB is scoped by scheme/host/port and browser profile. Offline and online on the same origin use the same records. Changing port, switching between localhost and 127.0.0.1, changing profile, or clearing site data can hide/remove them. The app has no external synchronization. Store transaction errors and browser quota can limit persistence. Camera processing stays local, but intentionally recorded photos remain in the store until deleted.

---

<a id="chapter-10"></a>

## 10 · Offline architecture and installation

### Three distinct stages

1. **Initial setup.** npm ci needs package access unless packages already available. Optional retraining also contacts dataset APIs/ZIPs and Keras ImageNet weights. npm start builds existing assets and runs the local static server. On first browser visit, page/bundle/manifest/model must come from the host, which can be on the same device. Initial setup can occur without public internet if the app and dependencies are already available on localhost.
2. **Offline inference.** On a loaded page with model available, webcam, Canvas, GraphModel and IndexedDB operate locally. No upload endpoint, remote inference server, Python process or cloud API is invoked. Local graph and model report requests use the same origin.
3. **Offline startup.** After the service worker successfully prefetches and controls the page, it can serve app and matching model files on reload even when the network is disabled. The cached app and retained browser storage are prerequisites. A new browser profile/device needs initial setup.

### Actual config and code

Manifest file [public/manifest.webmanifest](../public/manifest.webmanifest):

```json
{
```

name and short_name identify it. start_url and scope are relative to manifest directory. standalone requests app-like launch. theme/background colors and two locally bundled PNG icons set identity. index.html links the manifest and icon. The current SCSS palette can differ from the manifest identity colors.

[ngsw-config.json](../ngsw-config.json):

```json
{
```

The Angular builder uses serviceWorker in [angular.json](../angular.json) to generate ngsw-worker.js and ngsw.json. The single assetGroup classroom uses prefetch and /** for built files, including compiled JS/CSS and public/model model.json, weights.bin, report.json, icons and manifest. IndexedDB is independent of Cache Storage.

[Angular registration](../src/main.ts#L339):

```typescript
bootstrapApplication(App, {
  providers: [provideServiceWorker('ngsw-worker.js', { registrationStrategy: 'registerImmediately' })]
}).catch(console.error);
```

The constructor watches serviceWorker.ready and controllerchange. offline is Boolean(navigator.serviceWorker.controller). Header readiness also checks report load. This is a readiness indicator based on a controller plus loaded model, rather than an independent check for each cached file. A first unauthenticated device visit, cache eviction, cleared site data or changed origin can require access to the host again. Cached static app and persistent records have different responsibilities.

### Serving and verifying

[scripts/serve.mjs](../scripts/serve.mjs) uses Node HTTP, or HTTPS when both PLANT_TLS_KEY and PLANT_TLS_CERT are supplied, plus optional PLANT_HOST and PLANT_PORT. It resolves files in dist/plant-doctor/browser, serving /index.html on root with asset MIME types. Default http://127.0.0.1:4200 is loopback; trusted HTTPS is needed for camera and SW on typical LAN/deployed origins. It is a static host only. [vercel.json](../vercel.json) declares a rewrite. No live deployment is verified here. If deploying, point the host to the actual browser build and confirm model file URLs return the correct bytes and MIME types.

The [browser test](../scripts/browser-check.mjs#L87) waits for offline readiness, checks Chrome installability via CDP, sets context offline, reloads, uploads a held-out photo and records/deletes with local storage. Browser criteria were checked; there is no separate report of physical install on Android/iOS or physical front/rear switching.

**Runtime external dependencies:** none are evident in the scanner path. The remote URLs in credits/technical documentation are references and data acquisition is a separate development concern. Font is system UI; Lucide assets, install icons and model are local. A first browser load uses the static host, whereas an npm install and fresh training may require public registries, publishers and model-weight hosting.

---

<a id="chapter-11"></a>

## 11 · Complete system flowcharts

Mermaid blocks ay text diagrams. If your Markdown viewer has no Mermaid support, mababasa pa rin ang labeled arrows at branches in source mode.

### 1 · Overall architecture

~~~mermaid
flowchart LR
  A["Publisher archives and Commons"] --> B["Python dataset and training"]
  B --> C["Frozen GraphModel, weights, report"]
  C --> D["Angular production build"]
  D --> E["Static host and service worker cache"]
  E --> F["Browser App and TFJS"]
  G["Camera or image file"] --> F
  F --> H["Prediction interface"]
  H --> I["IndexedDB tests"]
  I --> J["Results, CSV, print"]
~~~

### 2 · Reconstructed development procedure

~~~mermaid
flowchart TD
  A["Install Node and optional Python"] --> B["Create clean workspace and Angular config"]
  B --> C["npm ci and optional venv"]
  C --> D["Prepare labeled data and grouped splits"]
  D --> E["Train, validate, test and export"]
  E --> F["Load local TFJS model from Angular"]
  F --> G["Camera, crop, inference, prediction UI"]
  G --> H["Records, verification, IndexedDB"]
  H --> I["Service worker and web manifest"]
  I --> J["Production build and secure hosting"]
  J --> K["Load, cache, install and verify offline"]
  C --> L["Reuse already trained graph in public/model"]
  L --> F
~~~

### 3 · Dataset and training

~~~mermaid
flowchart TD
  A["Mendeley and Zenodo ZIPs; Commons API"] --> B["Label from publisher, expert rating or category"]
  B --> C["Pillow decode, orient, RGB, center fit, JPEG"]
  C --> D["pHash and group assignment"]
  D --> E["Train + eligible enrichment"]
  D --> F["Validation + Centella"]
  D --> G["Grouped test"]
  D --> H["Separate Commons challenge"]
  E --> I["Transfer head training"]
  I --> J["Attempt backbone fine-tuning"]
  F --> K["Pick best checkpoint by validation loss"]
  J --> K
  K --> L["Fit thresholds on validation"]
  F --> L
  K --> M["Frozen graph and evaluation"]
  L --> M
  G --> M
  H --> M
~~~

### 4 · Image processing

~~~mermaid
flowchart TB
  A["Prepared training JPG"] --> B["TF decode RGB and resize 128 by 128"]
  B --> C["Batch up to 24; training augmentations"]
  D["Browser camera or image"] --> E["Centered square Canvas 384 by 384"]
  E --> F["RGB pixels and bilinear resize 128 by 128"]
  F --> G["Float32 and batch dimension 1"]
  C --> H["Backbone internal rescaling and learned CNN features"]
  G --> H
  H --> I["Dense 3 and softmax"]
~~~

### 5 · Live camera prediction

~~~mermaid
flowchart TD
  A["Start camera"] --> B{"Permission and device available?"}
  B -- No --> C["Show error; upload available"]
  B -- Yes --> D["Assign stream to video and play"]
  D --> E["Capture center ROI when ready"]
  E --> F["TFJS three scores; keep last five"]
  F --> G{"Five frames available?"}
  G -- No --> E
  G -- Yes --> H["Average scores and threshold-classify"]
  H --> I{"At least four labels agree and newest matches?"}
  I -- Yes --> J["Show thresholded prediction"]
  I -- No --> K["Show Unable to classify"]
  J --> L["Schedule next scan with 220 ms delay"]
  K --> L
  L --> E
  D -. "Stop or leave" .-> M["Stop tracks, invalidate run, release timers"]
~~~

### 6 · Experiment recording

~~~mermaid
flowchart TD
  A["Record result"] --> B{"Sample and prediction eligible?"}
  B -- No --> C["Keep record disabled"]
  B -- Yes --> D["JPEG data URL + label + confidence + UTC date"]
  D --> E["IndexedDB add in transaction"]
  E --> F["Refresh results"]
  F --> G["Add observed class and notes"]
  G --> H["Correct or incorrect; verified-only accuracy"]
  F --> I["Search, filter and page display"]
  F --> J["Export CSV or print full report"]
~~~

### 7 · Offline startup and operation

~~~mermaid
flowchart TD
  A["Initial visit: localhost or HTTPS"] --> B["Serve production index and assets"]
  B --> C["Register Angular service worker"]
  C --> D["Prefetch app and graph to Cache Storage"]
  D --> E["Controlling worker and model loaded"]
  E --> F["Reload offline from same origin"]
  F --> G["TFJS loads cached graph and weights"]
  G --> H["Camera or file processed locally"]
  H --> I["Records persist independently in IndexedDB"]
~~~

---

<a id="chapter-12"></a>

## 12 · Classroom experiment procedure

### Research question and science concept

**Gaano ka-consistent ang AI Plant Doctor sa visual identification ng healthy-looking, dry/wilted at non-leaf samples sa ating setup?** Water supports turgor and plant function; reduced turgor can lead to drooping. Heat, age, root damage, disease or overwatering can also change appearance. Leaf color, dryness or wilting alone cannot prove a need for water. If the activity also studies watering, use independent evidence such as soil moisture, watering history and whole-plant condition.

### Materials and sample preparation

- Computer/phone plus camera or image files and the initialized app.
- Clearly observed healthy-looking and dry or visibly wilted leaves; include a yellow example if available.
- Potted plant, paper or plastic controls, notebook, and consistent lighting/background.

Prepare test samples with IDs before scanning. Document condition independently using shape, flexibility, surface texture and other direct observations. If unsure, leave actual condition unverified and explain in notes. Avoid assigning a dry label by yellow color alone. Keep one item centered per test. If comparing conditions, keep distance, angle, background and lighting consistent, then deliberately change one variable in a second series.

### Run the trial

1. From project root, start npm start and open http://127.0.0.1:4200/ if using the local host. On a device already set up offline, confirm **Ready for offline use** when connected first. See [PWA instructions](10-OFFLINE-PWA.md).
2. Open **Live Scanner**. Start camera and allow access, or choose Upload image. Center one specimen in the corner guide and hold steady through the stabilization window.
3. Note the prediction, confidence, and whether a rescan was required. If comparing model reliability across attempts, decide beforehand whether to record the first attempt or allow a fixed number of rescans. Track rejected trials rather than quietly dropping hard cases.
4. Select **Record result**. For a chosen plastic/paper control, turn on **Allow non-leaf test records** first. If a face is used as a non-leaf demonstration, only use a consented or approved sample and avoid retaining identifiable images unnecessarily.
5. In **Results**, set the observed condition and add notes such as ID, angle, lighting, sample source and signs observed. A verified uncertain attempt counts as a miss for classroom accuracy.
6. Compare actual/prediction row by row. Use a tally of correct, incorrect, and pending. Export CSV or Print report. CSV includes the text measurements; print includes images.

### Analyze and conclude

Classroom accuracy = correct verified records ÷ all verified records × 100. Example only: 9 correct across 12 verified trials is 75%. Pending trials are excluded; log their count separately. Summarize dry/wilted misses, non-leaf false alarms, and rescans. Compare camera and uploaded images with the same framing, without treating repeated views of one leaf as independent specimens.

Suggested conclusion format: “Sa aming setup, correct ang AI sa ___ sa ___ verified trials. Nahihirapan ito sa ___. Posibleng nakaapekto ang ___. Para malaman kung kailangan ng tubig ang plant, hiwalay naming titingnan ang ___.” Report observations honestly even when the model disagrees.

---

<a id="chapter-13"></a>

## 13 · Teacher and client defense questions

1. **How did you develop it?** Angular and TypeScript for the browser, supervised training in Python, frozen export to TFJS, IndexedDB results and service worker cache. The exact stage order in chapter 02 is a reconstruction.
2. **What problem does it solve?** Gives students repeatable tools to compare visual AI predictions with observations.
3. **Is it machine learning or image processing?** Both. Crop/resize are explicit image processing; learned CNN scores come from supervised deep learning.
4. **Where did the dataset come from?** Mendeley, Zenodo soybean study and Wikimedia Commons, with file-level attribution and license sources in chapter 04.
5. **Did you collect every picture yourself?** The scripts use publisher archives, labeled CSVs and Commons files.
6. **How many images were used?** 1,242 train, 224 validation, 162 grouped test and 16 separate challenge photos.
7. **How were labels assigned?** Publisher class folders, expert soybean rating mapping, Commons category metadata or explicit named challenge types.
8. **How was healthy defined?** Healthy source labels, plus soybean rating 0 as least-wilted comparator, not an independent water measurement.
9. **How was dry or wilted defined?** Publisher dried/dry categories and soybean expert ratings 3–4; source definitions differ.
10. **What is a weak label?** A label inferred from metadata, such as a Commons category; incidental foliage may still be visible.
11. **How was leakage reduced?** Group IDs stay in one split and perceptual near-duplicates are screened. Specimen-level identity is incomplete.
12. **Why MobileNetV3-Small?** A compact pretrained image backbone is suitable for transferring visual features and shipping a roughly 4.1 MB graph and weights to a browser.
13. **Was a pretrained model used?** Yes, Keras ImageNet weights with the original head omitted.
14. **What is transfer learning?** Reuse feature weights and first train a new head on our three classes.
15. **What is fine-tuning?** Allow selected backbone layers to update at a smaller learning rate. The selected final checkpoint came from the transfer phase based on validation loss.
16. **How did you train the model?** TensorFlow/Keras on CPU in the recorded run, with augmentation, Adam, cross-entropy and validation checkpoints.
17. **What is image processing here?** Orientation correction, RGB conversion and square resizing for dataset images; square crop and resize for camera/uploads.
18. **Was OpenCV used?** No. Pillow/TensorFlow handle training images; Canvas/TFJS handle browser images.
19. **What are the inputs and outputs?** One browser batch [1,128,128,3] yields three softmax scores, using the training class order.
20. **Does the AI find exact leaf location?** The app center-crops using a visual guide. Model output is an image class and has no object box.
21. **How does AI distinguish healthy and dry leaves?** Learned features separate examples according to supervised labels. Shape, texture, color and background may contribute; individual decisions are not feature-attributed here.
22. **Why can a face become Not a Leaf?** Whole-image appearance can score highest for the broad non-leaf category. There is no face recognition stage and no verified face benchmark.
23. **What does a 99.3% prediction mean?** One input's winning softmax score is .993. The documented example at that score is brown paper.
24. **What is the actual overall accuracy?** 75.9% raw on 162 held-out images. Of the 77.8% accepted, accuracy was 80.2%.
25. **Can the model make mistakes?** Yes. 28 of 34 actual dry/wilted were raw classified as Healthy in the grouped test.
26. **How well did dry/wilted work?** 17.6% raw recall and zero correctly accepted among those 34 test examples.
27. **What is precision versus recall?** Precision asks how many predictions of a class were right; recall asks how many actual examples of that class were found.
28. **What does F1 do?** It is the harmonic mean of precision and recall, low if either input is low.
29. **How is uncertainty handled?** Each winning class has a threshold, and live classification also requires agreement across frames.
30. **Why is 99% the dry cutoff?** The validation sweep found no candidate that met the hard-coded minimum support and precision target for that class, so it used the fallback.
31. **How does the camera avoid flickering results?** Average the last five score vectors, require four agreeing thresholded labels and the newest agreeing.
32. **How does offline operation work?** The Angular service worker prefetches app and graph assets; TFJS runs locally. Records live in IndexedDB.
33. **Does it require a backend or Python at runtime?** Static hosting is used for the first load. There is no application/inference API and no Python runtime for scanning.
34. **Where are experiment images saved?** JPEG data URLs in IndexedDB after Record; they stay in that browser profile and origin.
35. **How is classroom accuracy calculated?** Exact correct matches over manually verified records. A verified Rescan is a missed classification.
36. **Can it determine whether a plant needs water?** A visual class cannot establish hydration. Check independent indicators such as soil moisture and whole-plant context.
37. **Which hardware tests were actually performed?** Chromium browser checks used a fixture. Physical camera switching and mobile hardware install were not established by those checks.
38. **Were synthetic images used?** No separate synthetic training dataset is shown. Online augmentation transforms real images; the test camera fixture replays a real held-out photo.
39. **What limitations should a client know?** Weak dry recall, small challenge sets, mixed backgrounds, selected species, local-only records, and unknown specimen identities for some data.
40. **Why does one green or yellow leaf not prove the classifier works?** One example tests an input; reliable conclusions need labeled, diverse held-out samples and explicit counting of rejects.

References: [datasets](04-DATASET-AND-IMAGE-PROCESSING.md), [training](05-AI-MODEL-TRAINING.md), [evaluation](06-MODEL-EVALUATION.md), [camera](08-LIVE-CAMERA-AND-INFERENCE.md), and [PWA](10-OFFLINE-PWA.md).

---

## Evidence recap

- The inspected model is **1.0-442e171aef**. This documentation pass added files under docs only.
- Verified in local files and read-only checks: 1,644 distinct manifest paths, no missing referenced images, no cross-split group IDs, CPU training history, 162 grouped test predictions, 16 challenge predictions, and TFJS/Python output parity on 17 held-out images.
- The original installer commands and full coding chronology were not recorded. The tutorial’s order is a reconstruction. Best-checkpoint selection is derived from the actual validation losses and code. The group keys do not establish complete specimen identity.
- The camera fixture and offline browser tests predate this documentation pass. Physical camera switching, a controlled face benchmark, and live hosted deployment status remain unverified.
- Test accuracy was 75.9% raw. Dry/wilted raw recall was 17.6%. Model predictions describe appearance, while a watering conclusion needs separate observations.

---

<a id="classroom-prep-example"></a>

## Complete classroom preparation example

In your learner folder, create **training/classroom.py**, enter the entire code below, and save. This instructional helper uses the working trainer’s data contract. It is separate from the original publisher preparation script.

~~~python
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json

from PIL import Image, ImageOps
import imagehash


PROJECT = Path(__file__).resolve().parent.parent
TRAINING_DATA = PROJECT / "training" / "data"
PHOTOS = PROJECT / "classroom-photos"
SPLITS = ("train", "validation", "test")
LABELS = {"healthy": 0, "dry-wilted": 1, "not-a-leaf": 2}
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def prepare():
    images = TRAINING_DATA / "images"
    images.mkdir(parents=True, exist_ok=True)
    rows, signatures = [], []
    group_splits = {}
    counts = Counter()

    for split in SPLITS:
        for class_name, label in LABELS.items():
            folder = PHOTOS / split / class_name
            if not folder.is_dir():
                raise SystemExit(f"Create this class folder first: {folder}")

            for original in sorted(folder.glob("*/*")):
                if not original.is_file() or original.suffix.lower() not in EXTENSIONS:
                    continue
                group = original.parent.name.casefold()
                if group_splits.setdefault(group, split) != split:
                    raise SystemExit(f"Keep sample group '{group}' in only one split.")

                try:
                    with Image.open(original) as photo:
                        rgb = ImageOps.exif_transpose(photo).convert("RGB")
                        square = ImageOps.fit(rgb, (384, 384),
                                              method=Image.Resampling.BILINEAR)
                except (OSError, ValueError) as error:
                    print(f"Skipped unreadable photo: {original.name}: {error}")
                    continue

                signature = imagehash.phash(square)
                if any(signature - previous <= 5 for previous in signatures):
                    print(f"Skipped near-duplicate photo: {original.name}")
                    continue
                signatures.append(signature)

                relative = original.relative_to(PHOTOS).as_posix()
                stem = sha256(relative.encode("utf-8")).hexdigest()[:20]
                output = images / (stem + ".jpg")
                square.save(output, "JPEG", quality=90)
                rows.append({
                    "path": output.relative_to(TRAINING_DATA).as_posix(),
                    "file": relative,
                    "split": split,
                    "label": label,
                    "group": group,
                    "subtype": class_name,
                    "source": "Teacher-collected classroom photos",
                })
                counts[split, class_name] += 1

    missing = []
    for split in SPLITS:
        for name in LABELS:
            count = counts[split, name]
            print(f"{split} / {name}: {count}")
            if count < 5:
                missing.append(f"{split}/{name}")
    if missing:
        raise SystemExit("Add distinct usable photos in: " + ", ".join(missing))

    manifest = TRAINING_DATA / "manifest.json"
    manifest.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"Saved {len(rows)} photos in {manifest}")


if __name__ == "__main__":
    prepare()
~~~

Read the code in this order:

1. Path joins folders safely on Windows. Counter tallies usable images. hashlib creates consistent destination names. Pillow opens and transforms images. ImageHash summarizes visual similarity.
2. PROJECT works back from the script’s own location. TRAINING_DATA, PHOTOS, SPLITS and LABELS define source, output and the exact label order required by the model.
3. mkdir ensures the output folder exists. The two loops walk each split and class. glob("*/*") expects one subfolder for each specimen group. The group check rejects a group that appears in two splits.
4. Image.open first reads the file. exif_transpose follows the phone’s orientation tag. convert("RGB") produces three channels. ImageOps.fit center-crops to a square and resamples to 384 × 384. An unreadable file is reported and skipped.
5. A perceptual hash changes slowly when an image is visually similar. The subtraction measures differing bits. Keep only a photo more than five bits away from earlier kept photos. This reduces near duplicates but does not establish biological independence.
6. The hashed filename is a stable ID. Save it as JPEG and add a row describing where it is, which class it has and which split/group it belongs to. This is the manifest that train.py reads.
7. Count all nine split/class combinations. If any minimum fails, stop before writing a new manifest. Otherwise save a JSON list of rows and print its location. The final if block starts preparation only when you run the script directly.

<a id="source-listings"></a>

## Complete source listings for the build

The listings give the exact text files to create in your own folders. **Use the small starter snippets first**, then replace them with these full versions at the indicated step. File paths are headings. Copy the text inside the code fence, without the fence markers. The dependency versions in this tutorial’s package.json are pinned to the versions observed in the reference installation; the working app's own manifest is unchanged. Other listings below reproduce the current source files. Your model binary files are generated in Step 6. PNG icons are created in Step 8.

### package.json

~~~json
{
  "name": "ai-plant-doctor",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "build": "ng build",
    "start": "npm run build && node scripts/serve.mjs"
  },
  "dependencies": {
    "@angular/common": "22.3.2",
    "@angular/compiler": "22.3.2",
    "@angular/core": "22.3.2",
    "@angular/platform-browser": "22.3.2",
    "@angular/service-worker": "22.3.2",
    "@fontsource-variable/source-sans-3": "5.3.1",
    "@tensorflow/tfjs": "4.22.0",
    "buffer": "6.0.3",
    "rxjs": "7.8.2",
    "tslib": "2.9.1"
  },
  "devDependencies": {
    "@angular/build": "22.3.0",
    "@angular/cli": "22.3.0",
    "@angular/compiler-cli": "22.3.2",
    "playwright": "1.65.2",
    "typescript": "6.0.3"
  }
}
~~~

### angular.json

~~~json
{"version":1,"projects":{"plant-doctor":{"projectType":"application","root":"","sourceRoot":"src","architect":{"build":{"builder":"@angular/build:application","options":{"outputPath":"dist/plant-doctor","index":"src/index.html","browser":"src/main.ts","tsConfig":"tsconfig.json","assets":[{"glob":"**/*","input":"public"}],"styles":["src/styles.scss"],"serviceWorker":"ngsw-config.json"}}}}}}
~~~

### tsconfig.json

~~~json
{"compilerOptions":{"target":"ES2022","module":"ESNext","moduleResolution":"bundler","lib":["ES2022","DOM"],"strict":true,"skipLibCheck":true,"experimentalDecorators":true,"useDefineForClassFields":false},"angularCompilerOptions":{"strictTemplates":true},"files":["src/main.ts"]}
~~~

### ngsw-config.json

~~~json
{"index":"/index.html","assetGroups":[{"name":"classroom","installMode":"prefetch","resources":{"files":["/**"]}}]}
~~~

### scripts/serve.mjs

~~~javascript
import { createServer } from 'node:http';
import { createServer as createSecureServer } from 'node:https';
import { readFile } from 'node:fs/promises';
import { resolve, sep, extname } from 'node:path';

const root = resolve('dist/plant-doctor/browser');
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.bin': 'application/octet-stream', '.woff2': 'font/woff2' };
async function serve(req, res) {
  try {
    const url = new URL(req.url, 'http://localhost');
    const path = resolve(root, '.' + decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname));
    if (!path.startsWith(root + sep)) throw new Error('Invalid path');
    const bytes = await readFile(path);
    res.writeHead(200, { 'Content-Type': types[extname(path)] ?? 'application/octet-stream', 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff' }).end(bytes);
  } catch {
    res.writeHead(404).end('File not found');
  }
}
const tls = process.env.PLANT_TLS_KEY && process.env.PLANT_TLS_CERT;
const server = tls ? createSecureServer({ key: await readFile(process.env.PLANT_TLS_KEY), cert: await readFile(process.env.PLANT_TLS_CERT) }, serve) : createServer(serve);
const host = process.env.PLANT_HOST ?? '127.0.0.1';
const port = Number(process.env.PLANT_PORT ?? 4200);
server.listen(port, host, () => console.log(`AI Plant Doctor · ${tls ? 'https' : 'http'}://${host}:${port}`));
~~~

### training/requirements.txt

~~~text
tensorflow==2.16.2
keras==3.15.1
numpy==1.26.4
Pillow==13.0.0
ImageHash==4.3.2
scikit-learn==1.9.1
requests==2.34.2
~~~

### training/prepare.py

~~~python
import csv
import argparse
import hashlib
import io
import json
import random
import re
import threading
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import imagehash
import requests
from PIL import Image, ImageOps
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent / "data"
MED = "https://data.mendeley.com/public-files/datasets/89rfgtxbdc/files/43fc7b1c-1de1-4ae5-9b89-50634863667a/file_downloaded"
SOY = "https://zenodo.org/api/records/8256382/files/"
SOY_ARCHIVE = SOY + "full_data.zip/content"
COMMONS = "https://commons.wikimedia.org/w/api.php"
NEGATIVES = ["Plastic bottle caps", "Plastic bottles", "Green plastic objects", "Kraft paper",
             "Paper bags", "Rocks", "Pebbles", "Human hands", "Hands with palms facing up",
             "Walls", "Wooden tables", "Artificial plants", "Artificial leaves"]
CHALLENGE = {"Green plastic objects": "green plastic", "Kraft paper": "brown paper",
             "Artificial leaves": "artificial leaves", "Artificial plants": "artificial plants",
             "Pebbles": "rocks", "Human hands": "hands", "Walls": "backgrounds",
             "Autumn leaves in yellow": "yellow leaves"}
LOCAL = threading.local()


def session():
    if not hasattr(LOCAL, "session"):
        LOCAL.session = requests.Session()
        LOCAL.session.headers["User-Agent"] = "AIPlantDoctor/1.0 (educational data acquisition; Python requests)"
        LOCAL.session.mount("https://", HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1,
                            status_forcelist=[429, 500, 502, 503, 504])))
    return LOCAL.session


class RemoteArchive(io.RawIOBase):
    """Read selected ZIP members without downloading multi-gigabyte archives."""
    def __init__(self, url):
        self.url = url
        response = session().get(url, headers={"Range": "bytes=-65536"}, stream=True, timeout=30)
        with response:
            response.raise_for_status()
            if response.status_code != 206:
                raise IOError("Publisher did not provide a byte range")
            self.size = int(response.headers["Content-Range"].split("/")[-1])
            self.tail = response.content
        self.position = 0

    def seek(self, offset, whence=0):
        self.position = [0, self.position, self.size][whence] + offset
        return self.position

    def tell(self):
        return self.position

    def read(self, count=-1):
        start = self.position
        stop = self.size if count < 0 else min(self.size, start + count)
        if start >= stop:
            return b""
        if start >= self.size - len(self.tail):
            data = self.tail[start - self.size + len(self.tail):stop - self.size + len(self.tail)]
        else:
            expected = f"bytes {start}-{stop - 1}/{self.size}"
            response = session().get(self.url, headers={"Range": f"bytes={start}-{stop - 1}"}, stream=True, timeout=45)
            with response:
                response.raise_for_status()
                if response.headers.get("Content-Range") != expected:
                    raise IOError(f"Unexpected archive range: {response.headers.get('Content-Range')}, wanted {expected}")
                data = response.content
        self.position += len(data)
        return data


def get(url, **kwargs):
    response = session().get(url, timeout=45, **kwargs)
    response.raise_for_status()
    return response


def open_archive(url):
    local = ROOT / "soy.zip"
    if url == SOY_ARCHIVE and local.exists():
        return ZipFile(local)
    return ZipFile(RemoteArchive(url))


def medicinal():
    with ZipFile(RemoteArchive(MED)) as archive:
        candidates = [name for name in archive.namelist()
                      if PurePosixPath(name).suffix.lower() in (".jpg", ".jpeg", ".png")]
    groups = {}
    for name in candidates:
        parent = PurePosixPath(name).parent.as_posix()
        condition = parent.casefold()
        label = 1 if re.search(r"\bdried\b", condition) else 0 if re.search(r"\bhealthy\b", condition) else None
        if label is not None:
            groups.setdefault((parent, label), []).append(name)
    if not groups or not any(label == 1 for _, label in groups):
        raise ValueError(f"Publisher folder labels could not be mapped: {candidates[:10]}")
    rows = []
    for (parent, label), paths in sorted(groups.items()):
        paths = sorted(paths, key=lambda path: [int(piece) if piece.isdigit() else piece.casefold()
                                               for piece in re.split(r"(\d+)", path)])
        stride = max(1, len(paths) // 65)
        for n in range(0, len(paths), stride):
            name = paths[n]
            rows.append(dict(archive=MED, file=name, label=label, group=f"med:{parent}",
                             subtype="dry leaves" if label else "healthy leaves", source="Mendeley 89rfgtxbdc v1",
                             license="CC BY 4.0", attribution="Hossan, Sagor, Hasan and Assaduzzaman"))
    return rows


def soybean():
    rows = list(csv.DictReader(io.StringIO(get(SOY + "dataAnns_goodFiles.csv/content").text)))
    url = SOY_ARCHIVE
    with open_archive(url) as archive:
        names = {PurePosixPath(name).name: name for name in archive.namelist()}
    groups = {}
    for row in rows:
        score = int(row["Annotation"])
        if score in (0, 3, 4) and row["fullID"] in names:
            groups.setdefault((row["treatment_camera"], int(score >= 3)), []).append(row)
    items = []
    for (group, label), matching in sorted(groups.items()):
        matching = sorted(matching, key=lambda row: row["fullID"])
        for row in matching[::max(1, len(matching) // 24)]:
            items.append(dict(archive=url, file=names[row["fullID"]], label=label, group="soy:" + group,
                              subtype="wilted foliage" if label else "least-wilted foliage",
                              source="Zenodo 8256382", license="CC BY 4.0",
                              attribution="Study of Leaf Wilt in Soybean Plants", original_annotation=row["Annotation"]))
    if not items:
        raise ValueError("Soybean annotation filenames did not match the archive")
    return items


def commons(category, limit=35):
    params = dict(action="query", generator="categorymembers", gcmtitle="Category:" + category,
                  gcmtype="file", gcmlimit="100", prop="imageinfo", iiprop="url|extmetadata",
                  iiurlwidth=384, format="json", formatversion=2)
    result = []
    for _ in range(2):
        data = get(COMMONS, params=params).json()
        for page in data.get("query", {}).get("pages", []):
            info = page.get("imageinfo", [{}])[0]
            metadata = info.get("extmetadata", {})
            def field(name):
                return metadata.get(name, {}).get("value", "")
            license_name = field("LicenseShortName")
            author = field("Artist")
            if not re.match(r"^(CC BY(?:-SA)? [234]|CC0|Public domain)", license_name, re.I):
                continue
            if not info.get("thumburl") or not re.search(r"\.(png|jpe?g)$", page["title"], re.I):
                continue
            result.append(dict(url=info["thumburl"], file=page["title"], label=2, group="commons:" + (author or str(page["pageid"])),
                               subtype=CHALLENGE.get(category, category), source=info["descriptionurl"],
                               license=license_name, attribution=author, license_url=field("LicenseUrl"),
                               challenge_only=category == "Autumn leaves in yellow"))
        if len(result) >= limit or "continue" not in data:
            break
        params.update(data["continue"])
    random.Random(category).shuffle(result)
    return result[:limit]


def download(row):
    stem = hashlib.sha256((row["source"] + row["file"]).encode()).hexdigest()[:20]
    dest = ROOT / "images" / (stem + ".jpg")
    try:
        if not dest.exists():
            if "archive" in row:
                caches = getattr(LOCAL, "archives", {})
                if row["archive"] not in caches:
                    caches[row["archive"]] = open_archive(row["archive"])
                    LOCAL.archives = caches
                content = caches[row["archive"]].read(row["file"])
            else:
                content = get(row["url"]).content
            with Image.open(io.BytesIO(content)) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                image = ImageOps.fit(image, (384, 384), method=Image.Resampling.BILINEAR)
                with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".part", delete=False) as temporary:
                    temporary_path = Path(temporary.name)
                try:
                    image.save(temporary_path, format="JPEG", quality=90)
                    temporary_path.replace(dest)
                finally:
                    temporary_path.unlink(missing_ok=True)
        with Image.open(dest) as image:
            image.load()
            row["phash"] = int(str(imagehash.phash(image)), 16)
        row["path"] = dest.relative_to(ROOT).as_posix()
        return row
    except (OSError, requests.RequestException, ValueError) as error:
        print("Skipped", row["file"], str(error), flush=True)
        return None


def assign(groups, rows):
    ordered = sorted(groups)
    rng = random.Random(722)
    rng.shuffle(ordered)
    targets = [.7, .15, .15]
    totals = Counter(row["label"] for row in rows)
    counts = [Counter() for _ in targets]
    output = {}
    ordered.sort(key=lambda group: -len(groups[group]))
    for group in ordered:
        labels = Counter(row["label"] for row in groups[group])
        index = min(range(3), key=lambda i: sum(
            labels[c] * (counts[i][c] + labels[c] / 2) / max(1, totals[c] * targets[i])
            for c in labels))
        counts[index].update(labels)
        output[group] = ("train", "validation", "test")[index]
    return output


def prepare(cached_leaves=False, cached_only=False):
    (ROOT / "images").mkdir(parents=True, exist_ok=True)
    rows = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = [pool.submit(medicinal), pool.submit(soybean)]
        tasks += [pool.submit(commons, category) for category in NEGATIVES + ["Autumn leaves in yellow"]]
        for task in tasks:
            try:
                items = task.result()
                print("Cataloged", len(items), items[0]["source"] if items else "", flush=True)
                rows.extend(items)
            except (OSError, ValueError, requests.RequestException) as error:
                print("Source unavailable:", error, flush=True)
        if cached_only:
            rows = [row for row in rows if cached_image(row)]
        elif cached_leaves:
            rows = [row for row in rows if "archive" not in row or cached_image(row)]
        valid = [row for row in pool.map(download, rows) if row is not None]
    seen = []
    unique = []
    for row in valid:
        signature = row.pop("phash")
        if any((previous ^ signature).bit_count() <= 5 for previous in seen):
            continue
        seen.append(signature)
        unique.append(row)
    groups = {}
    for row in unique:
        if not row.get("challenge_only"):
            groups.setdefault(row["group"], []).append(row)
    assigned = assign(groups, [row for group in groups.values() for row in group])
    for row in unique:
        row["split"] = "challenge" if row.get("challenge_only") else assigned[row["group"]]
        if row.get("challenge_only"):
            row["label"] = None
    counts = Counter((row["split"], row["label"]) for row in unique)
    print(counts, flush=True)
    for split in ("train", "validation", "test"):
        if any(counts[split, label] < 5 for label in range(3)):
            raise ValueError(f"Insufficient independently grouped samples in {split}: {counts}")
    temporary = ROOT / "manifest.tmp"
    temporary.write_text(json.dumps(unique, indent=2, ensure_ascii=False), encoding="utf-8")
    temporary.replace(ROOT / "manifest.json")


def cached_image(row):
    stem = hashlib.sha256((row["source"] + row["file"]).encode()).hexdigest()[:20]
    return (ROOT / "images" / (stem + ".jpg")).exists()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cached-leaves", action="store_true",
                        help="Reuse already acquired publisher leaf images and acquire Commons photos.")
    parser.add_argument("--cached-only", action="store_true",
                        help="Build splits from images already downloaded, after refreshing publisher catalogs.")
    args = parser.parse_args()
    prepare(args.cached_leaves, args.cached_only)
~~~

### training/challenges.py

~~~python
"""Acquire a small, separately reported set of photographed classroom lookalikes."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor

import imagehash
from PIL import Image

from prepare import COMMONS, ROOT, assign, commons, download, get

PHOTOS = {
    "Dried Leaf.jpg": ("dry brown leaves", 1),
    "A dried leave.jpg": ("dry brown leaves", 1),
    "Close-up of the drying leaves in the autumn.jpg": ("dry brown leaves", 1),
    "Yellow leaf.jpg": ("yellow leaves", None),
    "Yellow maple leaf.jpg": ("yellow leaves", None),
    "Watering can.JPG": ("green plastic", 2),
    "2019-04-21 21 48 55 A 20 ounce bottle of Sprite in the Franklin Farm section of Oak Hill, Fairfax County, Virginia.jpg": ("green plastic", 2),
    "Roll brown paper.jpg": ("brown paper", 2),
    "Brown paper bag texture.jpg": ("brown paper", 2),
    "Artificial plant.jpg": ("artificial foliage", 2),
    "Plastic Tree at Tyland Barn - geograph.org.uk - 102020.jpg": ("artificial foliage", 2),
    "Human Palm.jpg": ("hands", 2),
    "Right Hand Palm.png": ("hands", 2),
    "White wall texture.jpg": ("empty backgrounds", 2),
    "White textured coat finish clean seamless building wall texture.jpg": ("empty backgrounds", 2),
    "Beachrocks - Flickr - pinemikey.jpg": ("rocks", 2),
}
EXTRA_TRAINING = ["Green plastic", "Plastic containers in green", "Brown paper",
                  "Plastic flowers", "Artificial trees", "Palm (hand)", "Concrete textures"]
DRY_TRAINING = {name: ("dried foliage", 1) for name in (
    "Dried Leaves.jpg", "Dried leafs.jpg", "Dried and wet leaves.jpg",
    "Dried leaves.jpg", "Dried leaf.jpg", "Drying leaf.jpg", "Dry Leaves.jpg", "Dry Leaf.JPG")}


def named_photos(photos, split):
    candidates = []
    for title, (subtype, label) in photos.items():
        params = dict(action="query", titles="File:" + title, prop="imageinfo",
                      iiprop="url|extmetadata", iiurlwidth=384, format="json", formatversion=2)
        try:
            page = get(COMMONS, params=params).json()["query"]["pages"][0]
            info = page["imageinfo"][0]
            metadata = info["extmetadata"]
            license_name = metadata["LicenseShortName"]["value"]
            if not re.match(r"^(CC BY(?:-SA)? [234]|CC0|Public domain)", license_name, re.I):
                print("Skipped unsupported license", title, license_name, flush=True)
                continue
            author = metadata.get("Artist", {}).get("value", "")
            candidates.append(dict(url=info["thumburl"], file=page["title"], label=label,
                group="commons:" + (author or str(page["pageid"])), subtype=subtype,
                source=info["descriptionurl"], license=license_name, attribution=author,
                license_url=metadata.get("LicenseUrl", {}).get("value", ""), split=split))
        except (KeyError, ValueError, OSError) as error:
            print("Challenge unavailable:", title, error, flush=True)
    return candidates


def acquire():
    (ROOT / "images").mkdir(parents=True, exist_ok=True)
    candidates = named_photos(PHOTOS, "challenge")
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = [row for row in pool.map(download, candidates) if row is not None]
    print("Acquired", len(rows), "challenge images", flush=True)
    (ROOT / "challenge.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(commons, category, 18) for category in EXTRA_TRAINING]
        extra = named_photos(DRY_TRAINING, "train")
        for future in futures:
            try:
                extra.extend(future.result())
            except (ValueError, OSError) as error:
                print("Optional source unavailable:", error, flush=True)
        extra = [row for row in pool.map(download, extra) if row is not None]
    print("Acquired", len(extra), "extra training candidates", flush=True)
    (ROOT / "extra.json").write_text(json.dumps(extra, indent=2, ensure_ascii=False), encoding="utf-8")


def merge():
    main = ROOT / "manifest.json"
    training = [row for row in json.loads(main.read_text(encoding="utf-8")) if row["split"] != "challenge"]
    alternative = json.loads((ROOT / "challenge.json").read_text(encoding="utf-8"))
    groups = {row["group"] for row in alternative}
    hashes = [row.pop("phash") for row in alternative]
    retained = []
    signatures = hashes.copy()
    for row in training:
        if row["group"] in groups:
            continue
        with Image.open(ROOT / row["path"]) as image:
            signature = int(str(imagehash.phash(image)), 16)
        if all((signature ^ previous).bit_count() > 5 for previous in hashes):
            retained.append(row)
            signatures.append(signature)
    split_groups = {}
    for row in retained:
        if row["group"].startswith("med:"):
            row["group"] = re.sub(r":\d+$", "", row["group"])
        split_groups.setdefault(row["group"], []).append(row)
    assignments = assign(split_groups, retained)
    for row in retained:
        row["split"] = assignments[row["group"]]
    reserved = groups | {row["group"] for row in retained if row["split"] != "train"}
    extra_path = ROOT / "extra.json"
    if extra_path.exists():
        for row in json.loads(extra_path.read_text(encoding="utf-8")):
            signature = row.pop("phash")
            if row["group"] in reserved or any((signature ^ previous).bit_count() <= 5 for previous in signatures):
                continue
            row["split"] = "train"
            retained.append(row)
            signatures.append(signature)
    main.write_text(json.dumps(retained + alternative, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Split manifest:", len(retained), "train/validation/test images and", len(alternative), "challenge images", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    merge() if args.merge else acquire()
~~~

### training/enrich.py

~~~python
"""Add labeled rose and dead-leaf photos without changing existing holdouts."""
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath

import imagehash
from PIL import Image

from prepare import ROOT, commons, download, open_archive

ROSE = "https://data.mendeley.com/public-files/datasets/9g668bfhy5/files/a3f2cdba-5052-49f0-82ef-968a082ba34f/file_downloaded"
MEDICINAL_HEALTHY = "https://data.mendeley.com/public-files/datasets/k8m93ft9kk/files/32261891-994e-4c79-abe4-9da5f1a1b0c6/file_downloaded"


def rose():
    with open_archive(ROSE) as archive:
        filenames = sorted(archive.namelist())
    rows = []
    for folder, label, subtype in [("Processed_DryLeaf", 1, "dry rose leaves"),
                                  ("Processed_HealthyLeaf", 0, "healthy rose leaves")]:
        matches = [name for name in filenames if PurePosixPath(name).parent.as_posix() == folder
                   and name.lower().endswith((".jpeg", ".jpg", ".png"))]
        selected = random.Random(722 + label).sample(matches, min(145, len(matches)))
        for name in sorted(selected):
            rows.append(dict(archive=ROSE, file=name, label=label, group="roseleafset:v3",
                             subtype=subtype, source="Mendeley RoseLeafSet v3 (9g668bfhy5)",
                             license="CC BY 4.0", attribution="Jinia, Rahman, Mojumdar and Bijoy"))
    return rows


def healthy_medicinal():
    with open_archive(MEDICINAL_HEALTHY) as archive:
        names = sorted(archive.namelist())
    rows = []
    for species, count in [("Aloe vera", 65), ("Allium cepa", 18)]:
        candidates = [name for name in names if PurePosixPath(name).parent.name.startswith(species)
                      and name.lower().endswith((".jpg", ".jpeg", ".png"))]
        for name in sorted(random.Random(812).sample(candidates, min(count, len(candidates)))):
            rows.append(dict(archive=MEDICINAL_HEALTHY, file=name, label=0, group="medicinal-healthy:k8m93ft9kk",
                             subtype=f"healthy {species} leaves", source="Mendeley Medicinal Leaf Dataset v1 (k8m93ft9kk)",
                             license="CC BY 4.0", attribution="Kazi, Jadhav and Shetiye"))
    return rows


def main():
    manifest = ROOT / "manifest.json"
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    reserved = {row["group"] for row in rows if row["split"] != "train"}
    signatures = []
    for row in rows:
        with Image.open(ROOT / row["path"]) as image:
            signatures.append(int(str(imagehash.phash(image)), 16))
    dead = commons("Dead leaves", 85)
    for row in dead:
        row["label"] = 1
        row["subtype"] = "dead leaves (Commons category)"
    candidates = rose() + dead + healthy_medicinal()
    print("Cataloged", len(candidates), "additional files", flush=True)
    with ThreadPoolExecutor(max_workers=10) as pool:
        downloaded = [row for row in pool.map(download, candidates) if row is not None]
    added = 0
    for row in downloaded:
        signature = row.pop("phash")
        if row["group"] in reserved or any((signature ^ previous).bit_count() <= 5 for previous in signatures):
            continue
        row["split"] = "train"
        rows.append(row)
        signatures.append(signature)
        added += 1
    manifest.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Added", added, "training photos with validation, test and challenge groups preserved.", flush=True)


if __name__ == "__main__":
    main()
~~~

### training/calibration.py

~~~python
"""Acquire a separate Centella dataset for validation and confidence calibration."""
import argparse
import json
import random
from concurrent.futures import ThreadPoolExecutor

import imagehash
from PIL import Image

from prepare import ROOT, download, open_archive

URL = "https://data.mendeley.com/public-files/datasets/hrx2kgphy5/files/cceb0ee6-740e-444e-951a-9ffc90fd60e5/file_downloaded"
CATALOG = ROOT / "centella.json"


def acquire():
    with open_archive(URL) as archive:
        names = sorted(archive.namelist())
    candidates = []
    for label, condition in enumerate(["Healthy", "Dried"]):
        paths = [name for name in names if name.startswith(f"1024X768/{condition}/Single/")
                 and name.lower().endswith((".jpeg", ".jpg", ".png"))]
        for name in sorted(random.Random(812 + label).sample(paths, 36)):
            candidates.append(dict(archive=URL, file=name, label=label, group="centella:v2",
                                   subtype=f"{condition.lower()} centella leaf",
                                   source="Mendeley Centella Asiatica v2 (hrx2kgphy5)", license="CC BY 4.0",
                                   attribution="Suryawanshi, Wakode, Patil and Chumchu", split="validation"))
    with ThreadPoolExecutor(max_workers=6) as pool:
        samples = [row for row in pool.map(download, candidates) if row is not None]
    CATALOG.write_text(json.dumps(samples, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Acquired", len(samples), "calibration photos.", flush=True)


def merge():
    manifest = ROOT / "manifest.json"
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    known = []
    for row in rows:
        with Image.open(ROOT / row["path"]) as image:
            known.append(int(str(imagehash.phash(image)), 16))
    for row in json.loads(CATALOG.read_text(encoding="utf-8")):
        signature = row.pop("phash")
        if any((signature ^ previous).bit_count() <= 5 for previous in known):
            continue
        rows.append(row)
        known.append(signature)
    manifest.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()
    merge() if args.merge else acquire()
~~~

### training/train.py

~~~python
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
    val_scores = model.predict(dataset(validation), verbose=0)
    limits = thresholds(np.array([row["label"] for row in validation]), val_scores)
    staging = RUNS / "tfjs"
    staging.mkdir(exist_ok=True)
    evaluate(model, rows, limits, staging)
    shutil.copytree(staging, BUNDLE, dirs_exist_ok=True)


if __name__ == "__main__":
    main()
~~~

### training/report.py

~~~python
"""Write the checked-in evaluation report from saved predictions and model metadata."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT.parent / "public" / "model" / "report.json"
info = json.loads(REPORT.read_text(encoding="utf-8"))
predictions = json.loads((ROOT / "runs" / "predictions.json").read_text(encoding="utf-8"))
provenance = json.loads((ROOT / "runs" / "provenance.json").read_text(encoding="utf-8"))


def pct(value):
    return "—" if value is None else f"{value:.1%}"


lines = [
    "# Model evaluation", "",
    f"Bundle **{info['version']}** uses {info['architecture']} at {info['input']} × {info['input']} pixels.",
    f"The local graph and weights total {info['size']:,} bytes.", "",
    "## Grouped held-out test", "",
    f"- Raw top-1 accuracy **{pct(info['accuracy'])}**.",
    f"- Prediction coverage at validation-derived thresholds **{pct(info['coverage'])}**.",
    f"- Accuracy among accepted predictions **{pct(info['acceptedAccuracy'])}**.",
    f"- Raw top-1 accuracy after converting the same test photos to grayscale **{pct(info['grayscaleAccuracy'])}**.",
    "",
    "| Class | Precision | Recall | F1 | Test support | Acceptance threshold |",
    "| --- | ---: | ---: | ---: | ---: | ---: |",
]
for metric, threshold in zip(info["classes"], info["thresholds"]):
    lines.append(f"| {metric['label']} | {pct(metric['precision'])} | {pct(metric['recall'])} | {pct(metric['f1'])} | {metric['support']} | {pct(threshold)} |")

lines += [
    "", "## Raw confusion matrix", "",
    "| Actual / predicted | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |",
    "| --- | ---: | ---: | ---: |",
]
for metric, row in zip(info["classes"], info["confusion"]):
    lines.append(f"| {metric['label']} | {' | '.join(str(value) for value in row)} |")

lines += [
    "", "## Split counts", "",
    "| Split | Healthy Leaf | Dry/Wilted Leaf | Not a Leaf |",
    "| --- | ---: | ---: | ---: |",
]
for split, counts in info["counts"].items():
    lines.append(f"| {split} | {' | '.join(str(value) for value in counts)} |")

lines += [
    "", "## Held-out appearances and classroom lookalikes", "",
    "These groups are small and describe the photos evaluated. A dash for the actual condition means the photo has no verified dryness or wilting label.", "",
    "| Photo group | Images | Correct raw class | Correct and accepted | Rescan |",
    "| --- | ---: | ---: | ---: | ---: |",
]
groups = ["healthy leaves", "dry leaves", "wilted foliage", "dry brown leaves", "yellow leaves", "green plastic",
          "brown paper", "artificial foliage", "rocks", "hands", "empty backgrounds"]
for name in groups:
    rows = [row for row in predictions if row["subtype"] == name and
            ((name in groups[:3] and row["split"] == "test") or row["split"] == "challenge")]
    known = [row for row in rows if row["actual"] is not None]
    correct = sum(row["actual"] == row["rawPrediction"] for row in known)
    accepted = sum(row["actual"] == row["rawPrediction"] and row["accepted"] for row in known)
    rejected = sum(not row["accepted"] for row in rows)
    lines.append(f"| {name} | {len(rows)} | {correct if known else '—'} | {accepted if known else '—'} | {rejected} |")

lines += [
    "", "| Challenge photograph | Actual | Raw prediction | Confidence | Result |",
    "| --- | --- | --- | ---: | --- |",
]
for row in predictions:
    if row["split"] != "challenge":
        continue
    lines.append(f"| [{row['subtype']}]({row['source']}) | {row['actual'] or '—'} | {row['rawPrediction']} | "
                 f"{pct(max(row['scores']))} | {row['rawPrediction'] if row['accepted'] else 'Uncertain / Rescan'} |")

lines += [
    "", "## Interpretation", "",
    "Prediction confidence is the model's highest class score. Thresholds were selected on validation data. "
    "Coverage reports how many test images passed those thresholds. A rejected sample requires another scan. "
    "The grayscale check measures how the model behaves when color is removed from the same images.",
    "",
    "Source conditions, limited dry specimens, and category-based non-leaf labels constrain how these measurements generalize. "
    "Camera distance, mixed scenes, and visually realistic artificial foliage can change predictions. "
    "See [dataset sources and split policy](DATASETS.md).",
]
(ROOT / "EVALUATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
manifest = [{key: val for key, val in row.items() if key not in {"url", "archive"}} for row in provenance]
(ROOT / "provenance.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
~~~

### scripts/verify-model.mjs

~~~javascript
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as tf from '@tensorflow/tfjs';

const dir = 'public/model/';
const config = JSON.parse(readFileSync(dir + 'model.json', 'utf8'));
const weights = readFileSync(dir + 'weights.bin');
const graph = await tf.loadGraphModel({
  load: async () => ({
    modelTopology: config.modelTopology,
    weightSpecs: config.weightsManifest[0].weights,
    weightData: weights.buffer.slice(weights.byteOffset, weights.byteOffset + weights.byteLength)
  })
});
const parity = JSON.parse(readFileSync('training/runs/parity.json', 'utf8'));
const pixels = readFileSync('training/runs/parity.rgb');
const images = tf.tensor4d(new Uint8Array(pixels), [parity.length, 384, 384, 3]);
const input = tf.image.resizeBilinear(images, [128, 128], false, true);
const output = graph.predict(input);
const rows = await output.array();
for (const [i, prediction] of rows.entries()) {
  assert.equal(prediction.length, 3);
  const difference = Math.max(...prediction.map((value, index) => Math.abs(value - parity[i].scores[index])));
  assert.ok(difference < .002, `${parity[i].subtype}: TensorFlow/TFJS probability difference ${difference}`);
  console.log(parity[i].subtype, prediction.map(value => value.toFixed(5)).join(' '));
}
images.dispose();
input.dispose();
output.dispose();
graph.dispose();
console.log(`TensorFlow.js parity passed for ${rows.length} held-out images.`);
~~~

### src/index.html

~~~html
<!doctype html><html lang="en"><head><meta charset="utf-8"><base href="/"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#173e2c"><title>AI Plant Doctor</title><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="plant.svg"><link rel="apple-touch-icon" href="plant-192.png"></head><body><plant-doctor></plant-doctor></body></html>
~~~

### src/main.ts

~~~typescript
import { Component, ElementRef, ViewChild, computed, signal } from '@angular/core';
import { DatePipe, DecimalPipe, PercentPipe } from '@angular/common';
import { bootstrapApplication } from '@angular/platform-browser';
import { provideServiceWorker } from '@angular/service-worker';
import { classes, LeafClass, LeafModel, Prediction, Report, uncertain } from './model';
import { RecordEntry, Records } from './records';

const tabs = ['Dashboard', 'Live Scanner', 'Experiment Results', 'Science Guide', 'Model Information'] as const;
type Page = typeof tabs[number];

@Component({
  selector: 'plant-doctor',
  imports: [DatePipe, DecimalPipe, PercentPipe],
  templateUrl: './app.html'
})
class App {
  @ViewChild('video') video?: ElementRef<HTMLVideoElement>;
  readonly tabs = tabs;
  readonly navigation: Record<Page, string> = {
    Dashboard: 'Overview', 'Live Scanner': 'Live Scanner', 'Experiment Results': 'Results',
    'Science Guide': 'Science Guide', 'Model Information': 'Model Information'
  };
  readonly classes = classes;
  readonly uncertain = uncertain;
  readonly page = signal<Page>('Live Scanner');
  readonly entries = signal<RecordEntry[]>([]);
  readonly verified = computed(() => this.entries().filter(row => row.actual));
  readonly accuracy = computed(() => {
    const verified = this.verified();
    return verified.length ? verified.filter(row => row.actual === row.label).length / verified.length : null;
  });
  readonly query = signal('');
  readonly filter = signal('All');
  readonly current = signal(1);
  readonly pageSize = 8;
  readonly filtered = computed(() => this.entries().filter(row =>
    (this.filter() === 'All' || (this.filter() === 'Unverified' ? !row.actual : row.label === this.filter())) &&
    [row.id, row.label, row.actual, row.notes, row.date].join(' ').toLowerCase().includes(this.query().trim().toLowerCase())));
  readonly pageCount = computed(() => Math.max(1, Math.ceil(this.filtered().length / this.pageSize)));
  readonly visible = computed(() => this.filtered().slice((this.current() - 1) * this.pageSize, this.current() * this.pageSize));
  readonly report = signal<Report | null>(null);
  readonly modelStatus = signal('Loading local model');
  readonly offline = signal(false);
  readonly camera = signal(navigator.mediaDevices ? 'Available (permission required)' : 'Unavailable on this origin');
  readonly message = signal('');
  readonly preview = signal('');
  readonly prediction = signal<Prediction | null>(null);
  readonly live = signal(false);
  readonly busy = signal(false);
  readonly saving = signal(false);
  readonly cameraCount = signal(0);
  readonly guideSize = signal(0);
  readonly cameraAspect = signal('16 / 10');
  readonly includeNonLeaf = signal(false);
  readonly canRecord = computed(() => {
    const result = this.prediction();
    return !!result && (result.label !== 'Not a Leaf' || this.includeNonLeaf());
  });
  readonly confirmation = signal<number | 'clear' | null>(null);
  private readonly records = new Records();
  private readonly model = new LeafModel();
  private readonly modelReady: Promise<boolean>;
  private stream?: MediaStream;
  private videoDevices: MediaDeviceInfo[] = [];
  private timer?: number;
  private resize?: ResizeObserver;
  private cameraEvents?: AbortController;
  private run = 0;
  private facing: 'user' | 'environment' = 'environment';
  private lastFrame?: HTMLCanvasElement;
  private history: number[][] = [];

  constructor() {
    this.readPage();
    window.addEventListener('hashchange', () => this.readPage());
    window.addEventListener('pagehide', () => this.stop());
    navigator.serviceWorker?.ready.then(() => {
      const check = () => this.offline.set(Boolean(navigator.serviceWorker.controller));
      check();
      navigator.serviceWorker.addEventListener('controllerchange', check);
    });
    void this.refresh().catch(() => this.message.set('Local experiment storage could not be opened.'));
    this.modelReady = this.model.load().then(() => {
      this.report.set(this.model.report!);
      this.modelStatus.set('Ready');
      return true;
    }).catch(() => {
      this.modelStatus.set('Local model unavailable');
      return false;
    });
  }

  go(page: Page) {
    location.hash = page.toLowerCase().replaceAll(' ', '-');
    this.readPage();
  }

  private readPage() {
    const next = tabs.find(tab => tab.toLowerCase().replaceAll(' ', '-') === location.hash.slice(1)) ?? 'Live Scanner';
    if (next === this.page()) return;
    if (this.page() === 'Live Scanner') this.stop();
    this.message.set('');
    this.page.set(next);
    window.scrollTo(0, 0);
  }

  private async refresh() {
    this.entries.set((await this.records.list()).sort((a, b) => b.id - a.id));
    this.current.update(value => Math.min(value, this.pageCount()));
  }

  stop() {
    this.run++;
    if (this.stream) this.camera.set('Available (camera stopped)');
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = undefined;
    window.clearTimeout(this.timer);
    this.resize?.disconnect();
    this.resize = undefined;
    this.cameraEvents?.abort();
    this.cameraEvents = undefined;
    this.guideSize.set(0);
    this.cameraAspect.set('16 / 10');
    this.live.set(false);
    this.busy.set(false);
    this.preview.set('');
    this.prediction.set(null);
    this.history = [];
    this.lastFrame = undefined;
  }

  async startCamera(switchCamera = false) {
    if (!navigator.mediaDevices?.getUserMedia) {
      this.message.set('Camera access requires localhost or a trusted HTTPS connection. You can upload a photo.');
      return;
    }
    const wasFacing = this.facing;
    const previousDevice = this.stream?.getVideoTracks()[0]?.getSettings().deviceId;
    this.stop();
    if (switchCamera) this.facing = this.facing === 'user' ? 'environment' : 'user';
    const run = this.run;
    this.busy.set(true);
    this.message.set('');
    try {
      const request = (options: MediaTrackConstraints) => navigator.mediaDevices.getUserMedia({
        audio: false,
        video: { ...options, width: { ideal: 1280 } }
      });
      const stream = await request({ facingMode: switchCamera ? { exact: this.facing } : { ideal: this.facing } })
        .catch(error => {
          if (!switchCamera || run !== this.run || !['OverconstrainedError', 'NotFoundError'].includes(error.name)) throw error;
          const other = this.videoDevices.find(device => device.deviceId && device.deviceId !== previousDevice);
          if (!other) throw error;
          return request({ deviceId: { exact: other.deviceId } });
        });
      const video = this.video?.nativeElement;
      if (run !== this.run || !video) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      this.stream = stream;
      const track = stream.getVideoTracks()[0];
      const facing = track.getSettings().facingMode;
      if (facing === 'user' || facing === 'environment') this.facing = facing;
      track.addEventListener('ended', () => {
        if (run !== this.run) return;
        this.stop();
        this.camera.set('Disconnected');
        this.message.set('The camera disconnected. Reconnect it or upload a photo.');
      });
      video.srcObject = stream;
      await video.play();
      if (run !== this.run) return;
      const sizeGuide = () => {
        if (!video.videoWidth || !video.videoHeight) return;
        this.cameraAspect.set(`${video.videoWidth} / ${video.videoHeight}`);
        const scale = Math.min(video.clientWidth / video.videoWidth, video.clientHeight / video.videoHeight);
        this.guideSize.set(Math.min(video.videoWidth, video.videoHeight) * scale * .85);
      };
      this.resize = new ResizeObserver(sizeGuide);
      this.resize.observe(video);
      this.cameraEvents = new AbortController();
      video.addEventListener('resize', sizeGuide, { signal: this.cameraEvents.signal });
      sizeGuide();
      this.live.set(true);
      this.camera.set('Connected');
      void navigator.mediaDevices.enumerateDevices().then(devices => {
        if (run !== this.run) return;
        this.videoDevices = devices.filter(device => device.kind === 'videoinput');
        this.cameraCount.set(this.videoDevices.length);
      }).catch(() => {});
      void this.scan(run, video);
    } catch (error) {
      if (run !== this.run) return;
      this.stop();
      this.facing = wasFacing;
      const name = (error as DOMException).name;
      const detail = name === 'NotAllowedError' ? 'Camera permission was denied.'
        : name === 'NotFoundError' || name === 'OverconstrainedError' ? 'The requested camera was not found.'
        : 'The camera could not start. It may be in use by another app.';
      this.camera.set(detail);
      this.message.set(detail + ' You can upload a photo.');
    } finally {
      if (run === this.run) this.busy.set(false);
    }
  }

  private frame(source: CanvasImageSource, width: number, height: number, fraction = 1) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 384;
    const size = Math.min(width, height) * fraction;
    canvas.getContext('2d')!.drawImage(source, (width - size) / 2, (height - size) / 2, size, size, 0, 0, 384, 384);
    return canvas;
  }

  private async scan(run: number, video: HTMLVideoElement) {
    if (run !== this.run) return;
    try {
      if (this.report() && video.videoWidth && video.readyState >= 2) {
        const canvas = this.frame(video, video.videoWidth, video.videoHeight, .85);
        const scores = await this.model.predict(canvas);
        if (run !== this.run) return;
        this.history = [...this.history.slice(-4), scores];
        if (this.history.length === 5) {
          const mean = scores.map((_, index) => this.history.reduce((sum, frame) => sum + frame[index], 0) / 5);
          const result = this.model.classify(mean);
          const votes = this.history.filter(frame => this.model.classify(frame).label === result.label).length;
          const stable = votes >= 4 && this.model.classify(scores).label === result.label;
          this.prediction.set(stable ? result : { label: uncertain, confidence: result.confidence });
          this.lastFrame = canvas;
        }
      }
    } catch {
      if (run !== this.run) return;
      this.prediction.set(null);
      this.message.set('Local inference failed. Restart the camera or try an uploaded photo.');
      return;
    }
    if (run === this.run) this.timer = window.setTimeout(() => void this.scan(run, video), 220);
  }

  async upload(target: EventTarget | null) {
    const input = target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;
    this.stop();
    const run = this.run;
    this.message.set('');
    this.busy.set(true);
    const url = URL.createObjectURL(file);
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      if (run !== this.run) return;
      const canvas = this.frame(image, image.naturalWidth, image.naturalHeight);
      this.preview.set(canvas.toDataURL('image/jpeg', .88));
      if (!await this.modelReady || run !== this.run) return;
      const prediction = this.model.classify(await this.model.predict(canvas));
      if (run !== this.run) return;
      this.lastFrame = canvas;
      this.prediction.set(prediction);
    } catch {
      if (run === this.run) this.message.set('The photo could not be scanned. Try another JPEG, PNG, or WebP image.');
    } finally {
      URL.revokeObjectURL(url);
      if (run === this.run) this.busy.set(false);
    }
  }

  async record() {
    const prediction = this.prediction();
    if (!prediction || !this.canRecord() || !this.lastFrame || this.saving()) return;
    this.saving.set(true);
    try {
      const id = await this.records.add({ ...prediction, image: this.lastFrame.toDataURL('image/jpeg', .88), actual: '', notes: '', date: new Date().toISOString() });
      await this.refresh();
      this.message.set('Test ' + id + ' recorded. Verify the observation in Experiment Results.');
    } catch {
      this.message.set('This test could not be stored on this device.');
    } finally {
      this.saving.set(false);
    }
  }

  async edit(row: RecordEntry, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    try {
      await this.records.edit(row.id, patch);
      await this.refresh();
    } catch {
      this.message.set('The observation could not be saved.');
    }
  }

  async remove() {
    const selection = this.confirmation();
    this.confirmation.set(null);
    try {
      if (selection === 'clear') await this.records.clear();
      else if (selection !== null) await this.records.remove(selection);
      await this.refresh();
    } catch {
      this.message.set('The local records could not be deleted.');
    }
  }

  confirm(dialog: HTMLDialogElement, selection: number | 'clear') {
    this.confirmation.set(selection);
    dialog.showModal();
  }

  value(target: EventTarget | null) { return (target as HTMLInputElement).value; }
  actual(target: EventTarget | null): LeafClass | '' {
    return classes.find(label => label === this.value(target)) ?? '';
  }
  correct(row: RecordEntry) { return !row.actual ? 'Pending' : row.actual === row.label ? 'Correct' : 'Incorrect'; }

  exportCsv() {
    const escape = (value: unknown) => {
      const string = String(value);
      const protectedValue = /^\s*[=+@-]|^[\t\r\n]/.test(string) ? "'" + string : string;
      return '"' + protectedValue.replaceAll('"', '""') + '"';
    };
    const rows = this.entries().map(row => [row.id, row.actual, row.label, (row.confidence * 100).toFixed(1) + '%', this.correct(row), row.notes, row.date]);
    const csv = [['Test number', 'Actual condition', 'AI prediction', 'Confidence', 'Outcome', 'Notes', 'Date and time (UTC)'], ...rows]
      .map(row => row.map(escape).join(',')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\ufeff', csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'plant-doctor-experiment.csv';
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  print() { window.print(); }
}

bootstrapApplication(App, {
  providers: [provideServiceWorker('ngsw-worker.js', { registrationStrategy: 'registerImmediately' })]
}).catch(console.error);
~~~

### src/app.html

~~~html
<header class="top">
  <div class="top-inner">
    <a href="#dashboard" class="brand" (click)="go('Dashboard')"><img src="plant.svg" alt="" width="30" height="30"><span>AI Plant Doctor</span></a>
    <nav aria-label="Main navigation">
      @for (tab of tabs; track tab) {
        <button type="button" [attr.aria-current]="page() === tab ? 'page' : null" (click)="go(tab)">{{ navigation[tab] }}</button>
      }
    </nav>
    <span class="model-state" role="status"><span class="status-dot" [class.active]="offline() && report()"></span>{{ offline() && report() ? 'Ready for offline use' : report() ? 'Caching model' : modelStatus() }}</span>
  </div>
</header>
<main id="main" [class.results]="page() === 'Experiment Results'" [class.scanner-page]="page() === 'Live Scanner'">
  <p class="notice" role="status" [hidden]="!message()">{{ message() }}</p>
  @switch (page()) {
    @case ('Dashboard') {
      <section class="hero">
        <div><h1>Healthy Plant vs. Thirsty Plant</h1><p>Compare the AI’s predictions with your own observations in a classroom leaf experiment.</p></div>
        <button class="primary" (click)="go('Live Scanner')"><svg class="icon" aria-hidden="true"><use href="icons.svg#scan"/></svg>Start Experiment</button>
      </section>
      <section class="section"><h2>Experiment summary</h2><dl class="stats">
        <div><dt>AI model</dt><dd>{{modelStatus()}}</dd></div>
        <div><dt>Recorded tests</dt><dd class="figure">{{entries().length}}</dd></div>
        <div><dt>Verified observations</dt><dd class="figure">{{verified().length}}</dd></div>
        <div><dt>Experiment accuracy</dt><dd class="figure">{{accuracy() === null ? '—' : (accuracy() | percent:'1.0-1')}}</dd></div>
      </dl></section>
      <section class="section panel"><div class="flex"><h2>Recent results</h2><button (click)="go('Experiment Results')">View all results</button></div>
        @for (row of entries().slice(0, 4); track row.id) {
          <div class="recent"><img [src]="row.image" alt="" width="42" height="42"><strong>Test {{row.id}}</strong><span>{{row.label}}</span><span>{{row.confidence | percent:'1.0-1'}}</span><time>{{row.date | date:'short'}}</time></div>
        } @empty {<p>No tests recorded yet.</p>}
      </section>
    }
    @case ('Live Scanner') {
      <div class="page-heading"><h1>Live Scanner</h1><p>Center one leaf in the guide, then wait for the prediction to settle.</p></div>
      <div class="scanner">
        <section class="camera-panel" aria-label="Camera workspace">
          <div class="camera-heading"><h2>Camera workspace</h2><span class="camera-state"><span class="status-dot" [class.active]="live()"></span>{{ live() ? 'Camera on' : preview() ? 'Uploaded image' : busy() ? 'Preparing' : 'Camera off' }}</span></div>
          <div class="view" [style.aspect-ratio]="preview() ? '1' : cameraAspect()">
            <video #video autoplay playsinline muted aria-label="Live camera preview" [class.visible]="live()"></video>
            @if (preview()) {<img class="sample" [src]="preview()" alt="Uploaded sample">}
            @if (!live() && !preview()) {<div class="view-empty"><svg class="icon" aria-hidden="true"><use href="icons.svg#camera"/></svg><strong>{{busy() ? 'Preparing preview…' : 'Camera preview'}}</strong><span>Start the camera or upload an image.</span></div>}
            @if (live()) {<div class="guide" [style.width.px]="guideSize()" aria-hidden="true"><i></i><i></i><i></i><i></i></div>}
          </div>
          <div class="actions camera-toolbar">
            @if (live()) {
              <button (click)="stop()"><svg class="icon" aria-hidden="true"><use href="icons.svg#square"/></svg>Stop camera</button>
              @if (cameraCount() > 1) {<button (click)="startCamera(true)" [disabled]="busy()"><svg class="icon" aria-hidden="true"><use href="icons.svg#switch"/></svg>Switch camera</button>}
            } @else {<button class="primary" (click)="startCamera()" [disabled]="busy()"><svg class="icon" aria-hidden="true"><use href="icons.svg#camera"/></svg>Start camera</button>}
            <label class="button upload"><svg class="icon" aria-hidden="true"><use href="icons.svg#upload"/></svg>Upload image<input type="file" aria-label="Upload image" accept="image/*" (change)="upload($event.target)"></label>
          </div>
        </section>
        <section class="panel predictions">
          <h2>Prediction</h2>
          @if (!report()) {<p role="status">{{modelStatus()}}</p>}
          @else if (prediction(); as result) {
            <div class="classification" aria-live="polite" [class.healthy]="result.label === 'Healthy Leaf'" [class.amber]="result.label === 'Dry/Wilted Leaf'">
              @if (result.label === 'Not a Leaf') {
                <strong>No leaf detected</strong><p>Place a leaf inside the scanning area.</p>
              } @else if (result.label === uncertain) {
                <strong>Unable to classify</strong><p>Center one leaf, use even lighting, and rescan.</p>
              } @else {
                <span>Leaf detected</span><strong>{{result.label}}</strong><p>Compare the visible leaf condition with your own observation.</p>
              }
            </div>
            <div class="confidence"><span>Model confidence</span><strong>{{result.confidence | percent:'1.0-1'}}</strong><progress aria-label="Model confidence" [value]="result.confidence" max="1"></progress></div>
          } @else {<div class="classification" role="status"><strong>{{live() ? 'Scanning…' : busy() ? 'Reading sample…' : 'Waiting for a sample'}}</strong><p>{{live() ? 'Hold the leaf steady inside the guide.' : 'A prediction will appear here when the model has analyzed your sample.'}}</p></div>}
          <div class="record-controls">
            <button class="primary" (click)="record()" [disabled]="!canRecord() || saving()"><svg class="icon" aria-hidden="true"><use href="icons.svg#flask"/></svg>Record result</button>
            <label class="testing-option"><input type="checkbox" [checked]="includeNonLeaf()" (change)="includeNonLeaf.set(!includeNonLeaf())"> Allow non-leaf test records</label>
          </div>
        </section>
      </div>
    }
    @case ('Experiment Results') {
      <h1>Experiment Results</h1>
      <p class="intro">{{entries().length}} recorded · {{verified().length}} verified@if (accuracy() !== null) { · {{accuracy() | percent:'1.0-1'}} experiment accuracy}</p>
      <div class="actions filters">
        <label>Search tests<input type="search" placeholder="Test number, condition, or notes" [value]="query()" (input)="query.set(value($event.target)); current.set(1)"></label>
        <label>Filter<select [value]="filter()" (change)="filter.set(value($event.target)); current.set(1)">
          <option>All</option><option>Unverified</option>@for (label of classes; track label) {<option>{{label}}</option>}<option>{{uncertain}}</option>
        </select></label>
        <button (click)="exportCsv()" [disabled]="!entries().length"><svg class="icon" aria-hidden="true"><use href="icons.svg#download"/></svg>Export CSV</button><button (click)="print()" [disabled]="!entries().length"><svg class="icon" aria-hidden="true"><use href="icons.svg#printer"/></svg>Print report</button>
        <button class="danger" (click)="confirm(deleteDialog, 'clear')" [disabled]="!entries().length">Clear experiment</button>
      </div>
      @if (visible().length) {
      <div class="table-wrap screen-table" role="region" aria-label="Experiment results table" tabindex="0"><table>
        <thead><tr><th>Test</th><th>Image</th><th>Actual condition</th><th>AI prediction</th><th>Confidence</th><th>Verification</th><th>Notes</th><th>Date and time</th><th><span class="sr-only">Actions</span></th></tr></thead>
        <tbody>@for (row of visible(); track row.id) {
          <tr><th scope="row">{{row.id}}</th><td><img [src]="row.image" [alt]="'Sample from test ' + row.id" width="52" height="52"></td>
          <td><select [attr.aria-label]="'Actual condition for test ' + row.id" [value]="row.actual" (change)="edit(row, {actual: actual($event.target)})">
            <option value="">Unverified</option>@for (label of classes; track label) {<option [value]="label">{{label}}</option>}
          </select></td><td>{{row.label}}</td><td>{{row.confidence | percent:'1.0-1'}}</td><td>{{correct(row)}}</td>
          <td><textarea rows="2" [attr.aria-label]="'Notes for test ' + row.id" [value]="row.notes" (change)="edit(row, {notes: value($event.target)})"></textarea></td>
          <td>{{row.date | date:'short'}}</td><td><button class="danger" [attr.aria-label]="'Delete test ' + row.id" (click)="confirm(deleteDialog, row.id)">Delete</button></td></tr>
        }</tbody>
      </table></div>
      <div class="actions pagination"><button (click)="current.set(current() - 1)" [disabled]="current() <= 1">Previous</button><span>Page {{current()}} of {{pageCount()}}</span><button (click)="current.set(current() + 1)" [disabled]="current() >= pageCount()">Next</button></div>
      } @else {
        <div class="panel table-empty screen-table">
          @if (entries().length) {No matching tests.} @else {<strong>No tests recorded yet.</strong><span>Record a sample in the Live Scanner to start your experiment.</span>}
        </div>
      }
      <div class="print-only"><p>AI Plant Doctor · Healthy Plant vs. Thirsty Plant</p><table>
        <thead><tr><th>Test</th><th>Image</th><th>Actual</th><th>Prediction</th><th>Confidence</th><th>Outcome</th><th>Notes</th><th>Date</th></tr></thead>
        <tbody>@for (row of entries(); track row.id) {
          <tr><th scope="row">{{row.id}}</th><td><img [src]="row.image" alt="" width="38" height="38"></td><td>{{row.actual || 'Unverified'}}</td><td>{{row.label}}</td><td>{{row.confidence | percent:'1.0-1'}}</td><td>{{correct(row)}}</td><td>{{row.notes}}</td><td>{{row.date | date:'short'}}</td></tr>
        }</tbody>
      </table></div>
      <dialog #deleteDialog aria-labelledby="confirmation-title" class="panel dialog" (close)="confirmation.set(null)">
        <h2 id="confirmation-title">{{confirmation() === 'clear' ? 'Clear this experiment?' : 'Delete this test?'}}</h2>
        <p>Captured images and observations for the selected records will be permanently removed from this device.</p>
        <div class="actions"><button (click)="deleteDialog.close()" autofocus>Cancel</button><button class="danger" (click)="remove(); deleteDialog.close()">Confirm deletion</button></div>
      </dialog>
    }
    @case ('Science Guide') {
      <article class="reading">
        <h1>Science Guide</h1>
        <section><h2>Science Concept</h2><p>Plants need water and light. Water helps keep cells firm and supports photosynthesis and transport. Leaves can droop when their cells lose water. Leaf color, dryness, and wilting alone cannot establish that a plant needs water. Heat, root damage, disease, overwatering, and natural aging can produce similar signs.</p></section>
        <section><h2>Research Question</h2><p>How accurately can AI distinguish healthy-looking leaves, dry or wilted leaves, and non-leaf objects from images?</p></section>
        <section><h2>Materials</h2><ul><li>Laptop with webcam or phone with a camera</li><li>Healthy-looking leaves, dry or wilted leaves, and yellow leaves</li><li>A potted plant, non-leaf lookalikes, and an observation notebook</li></ul></section>
        <section><h2>Procedure</h2><ol><li>Choose new samples. Observe their firmness, texture, edges, and shape. Record the soil moisture and watering history if available.</li><li>Open Live Scanner. Hold one sample within the guide or upload a centered image. Try several angles under even lighting.</li><li>Record the predicted class and model confidence after the result settles.</li><li>Repeat with a new leaf, a yellow leaf, and a similarly colored non-leaf object. Enable <strong>Allow non-leaf test records</strong> before recording the non-leaf sample.</li></ol></section>
        <section><h2>Recording Results</h2><p>Open Experiment Results, select your observed condition, and add notes. Leave ambiguous observations unverified. If a rescan result is recorded and later verified, it counts as a missed classification. Export a CSV or print a report for your class.</p></section>
        <section><h2>Conclusion</h2><p>Compare the predictions with verified observations. Identify which samples were confused and explain how lighting or background may have affected the result. Use observations of the whole plant and its growing conditions to judge whether watering is appropriate.</p></section>
      </article>
    }
    @case ('Model Information') {
      <h1>Model Information</h1>
      @if (report(); as info) {
        <dl class="stats"><div><dt>Architecture</dt><dd>{{info.architecture}}</dd></div><div><dt>Version</dt><dd>{{info.version}}</dd></div><div><dt>Size</dt><dd>{{info.size / 1048576 | number:'1.2-2'}} MiB</dd></div><div><dt>Offline availability</dt><dd>{{offline() ? 'Cached on this device' : 'Caching pending'}}</dd></div></dl>
        <h2>Independent test results</h2><p>Raw accuracy {{info.accuracy | percent:'1.1-1'}} · Coverage {{info.coverage | percent:'1.1-1'}} · Accepted accuracy {{info.acceptedAccuracy === null ? '—' : (info.acceptedAccuracy | percent:'1.1-1')}}</p>
        <div class="table-wrap"><table><thead><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1</th><th>Samples</th><th>Reject below</th></tr></thead><tbody>
          @for (metric of info.classes; track metric.label; let index = $index) {<tr><th scope="row">{{metric.label}}</th><td>{{metric.precision | percent:'1.1-1'}}</td><td>{{metric.recall | percent:'1.1-1'}}</td><td>{{metric.f1 | percent:'1.1-1'}}</td><td>{{metric.support}}</td><td>{{info.thresholds[index] | percent:'1.0-1'}}</td></tr>}
        </tbody></table></div>
        <h2>Confusion matrix</h2><div class="table-wrap"><table><thead><tr><th>Actual / predicted</th>@for (label of classes; track label) {<th>{{label}}</th>}</tr></thead><tbody>
          @for (row of info.confusion; track $index; let index = $index) {<tr><th scope="row">{{classes[index]}}</th>@for (value of row; track $index) {<td>{{value}}</td>}</tr>}
        </tbody></table></div>
        <h2>Dataset</h2><ul>@for (source of info.sources; track source) {<li>{{source}}</li>}</ul>
        <div class="table-wrap"><table><thead><tr><th>Split</th>@for (label of classes; track label) {<th>{{label}}</th>}</tr></thead><tbody>
          @for (split of ['train', 'validation', 'test']; track split) {<tr><th scope="row">{{split}}</th>@for (count of info.counts[split]; track $index) {<td>{{count}}</td>}</tr>}
        </tbody></table></div>
      } @else {<p role="status">{{modelStatus()}}. Evaluation data will appear with a valid local model bundle.</p>}
    }
  }
</main>
~~~

### src/styles.scss

~~~scss
:root {
  --primary: #174a36;
  --background: #f7f8f5;
  --surface: #fff;
  --text: #17251e;
  --secondary: #68736c;
  --border: #e2e7e1;
  --healthy: #25834e;
  --dry: #b77924;
  --radius: 8px;
  --gutter: clamp(16px, 3vw, 40px);
}

* { box-sizing: border-box; }
body { margin: 0; color: var(--text); background: var(--background); font: 1rem/1.5 system-ui, sans-serif; }
h1, h2, p { margin: 0 0 .65rem; }
h1, h2 { line-height: 1.25; }
h1 { font-size: clamp(1.55rem, 2.8vw, 2rem); letter-spacing: -.035em; }
h2 { font-size: 1.05rem; }
a { color: inherit; }
button, .button, input, select, textarea { font: inherit; color: inherit; }
button, .button {
  display: inline-flex; align-items: center; justify-content: center; gap: .45rem;
  min-height: 42px; padding: .4rem .75rem; background: var(--surface);
  border: 1px solid #cdd6ce; border-radius: 6px; cursor: pointer; font-size: .875rem; font-weight: 620;
}
button:hover:not(:disabled), .button:hover { background: #eef3ee; }
button:disabled { color: #526159; background: #edf0eb; border-color: var(--border); cursor: default; }
:focus-visible, .button:focus-within { outline: 2px solid var(--primary); outline-offset: 3px; }
.primary { color: white; border-color: var(--primary); background: var(--primary); }
.primary:hover:not(:disabled) { background: #215b45; }
.danger { color: #8c342b; }
.icon { width: 17px; height: 17px; flex: 0 0 auto; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }

.top { background: var(--surface); border-bottom: 1px solid var(--border); }
.top-inner { max-width: 1520px; margin: auto; min-height: 63px; padding-inline: var(--gutter); display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.brand { display: inline-flex; align-items: center; gap: 9px; white-space: nowrap; text-decoration: none; font-size: .98rem; font-weight: 750; }
nav { display: flex; align-items: center; gap: 2px; }
nav button { min-height: 38px; padding-inline: .65rem; border-color: transparent; color: var(--secondary); white-space: nowrap; }
nav button[aria-current] { background: #eaf2ec; color: var(--primary); }
.model-state, .camera-state { display: inline-flex; align-items: center; gap: 6px; color: var(--secondary); font-size: .8125rem; white-space: nowrap; }
.status-dot { background: #8b978d; width: 7px; height: 7px; border-radius: 50%; flex: 0 0 7px; }
.status-dot.active { background: var(--healthy); }
main { max-width: 1520px; margin: auto; padding: 24px var(--gutter) 32px; }
.scanner-page { padding-bottom: 16px; }
main:not(.scanner-page):not(.results) { max-width: 1200px; }
.page-heading { margin-bottom: 17px; }
.page-heading p, .intro, dt { color: var(--secondary); }
.page-heading p, .hero p { margin-bottom: 0; }

.hero, .panel, .camera-panel, .table-wrap, .stats {
  background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
}
.hero { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding: 20px; }
.hero p { color: var(--secondary); }
.hero button { flex-shrink: 0; }
.section { margin-top: 22px; }
.panel { padding: 16px; }
.stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 8px 0 18px; }
.stats div { padding: 14px 16px; min-width: 0; }
.stats div + div { border-inline-start: 1px solid var(--border); }
dt { font-size: .875rem; }
dd { margin: .25rem 0 0; font-weight: 690; overflow-wrap: anywhere; }
.figure { font-size: 1.4rem; }
.flex, .actions { display: flex; align-items: center; gap: .6rem; flex-wrap: wrap; }
.flex { justify-content: space-between; margin-bottom: .65rem; }
.flex h2 { margin: 0; }
.actions { margin: .8rem 0; }
.recent { display: grid; grid-template-columns: 42px auto minmax(0, 1fr) auto auto; gap: .7rem; align-items: center; border-top: 1px solid var(--border); padding: .55rem 0; }
.recent img, td img { object-fit: cover; border-radius: 4px; vertical-align: middle; }

.scanner { display: grid; grid-template-columns: minmax(0, 7fr) minmax(245px, 3fr); align-items: start; gap: 16px; }
.camera-panel { overflow: hidden; min-width: 0; }
.camera-heading { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 48px; padding: 9px 14px; }
.camera-heading h2 { margin: 0; }
.view { position: relative; display: grid; place-items: center; width: 100%; max-height: clamp(200px, calc(100dvh - 315px), 720px); overflow: hidden; background: #e8ede7; }
.view video, .view .sample { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; }
.view video { visibility: hidden; }
.view video.visible { visibility: visible; }
.view-empty { display: grid; gap: 4px; justify-items: center; text-align: center; padding: 12px; }
.view-empty span { color: var(--secondary); font-size: .875rem; }
.view-empty svg { width: 28px; height: 28px; color: var(--primary); margin-bottom: 6px; }
.guide { position: absolute; aspect-ratio: 1; pointer-events: none; color: white; }
.guide i { position: absolute; width: 18px; height: 18px; border: 2px solid currentColor; filter: drop-shadow(0 0 1px #17251e); }
.guide i:nth-child(1) { top: 0; left: 0; border-right: 0; border-bottom: 0; border-top-left-radius: 4px; }
.guide i:nth-child(2) { top: 0; right: 0; border-left: 0; border-bottom: 0; border-top-right-radius: 4px; }
.guide i:nth-child(3) { bottom: 0; left: 0; border-right: 0; border-top: 0; border-bottom-left-radius: 4px; }
.guide i:nth-child(4) { bottom: 0; right: 0; border-left: 0; border-top: 0; border-bottom-right-radius: 4px; }
.camera-toolbar { border-top: 1px solid var(--border); margin: 0; padding: 10px 14px; }
.upload { position: relative; }
.upload input { width: 100%; height: 100%; position: absolute; inset: 0; opacity: 0; cursor: pointer; }
.predictions h2 { margin-bottom: 14px; }
.classification { border: 1px solid var(--border); border-radius: 6px; padding: 12px; background: var(--background); }
.classification > strong { display: block; font-size: 1.13rem; }
.classification > span, .classification p { color: var(--secondary); font-size: .875rem; }
.classification p { margin: .3rem 0 0; color: #4e5c53; }
.classification.healthy { background: #eff7f0; border-color: #d4e8d9; }
.classification.healthy strong { color: #1b6a3e; }
.classification.amber { background: #fbf4e8; border-color: #f0dfbf; }
.classification.amber strong { color: #805318; }
.confidence { display: grid; grid-template-columns: 1fr auto; gap: 5px; margin-top: 15px; font-size: .875rem; }
progress { grid-column: 1 / -1; width: 100%; height: 9px; accent-color: var(--primary); }
.record-controls { display: grid; gap: 10px; border-top: 1px solid var(--border); margin-top: 16px; padding-top: 14px; }
.testing-option { display: flex; align-items: center; gap: 7px; color: #4e5c53; font-size: .875rem; }
.testing-option input { margin: 0; accent-color: var(--primary); width: 17px; height: 17px; }
.notice { padding: .65rem .85rem; border: 1px solid #d4e4d7; background: #edf5ed; border-radius: 6px; }
.filters { align-items: end; }
.filters label { display: grid; gap: 4px; min-width: 0; max-width: 100%; font-size: .875rem; }
input:not([type=checkbox]), select, textarea { border: 1px solid #cdd6ce; border-radius: 5px; background: var(--surface); min-height: 42px; padding: .35rem .5rem; max-width: 100%; }
textarea { width: 9rem; resize: vertical; }
.table-wrap { position: relative; max-width: 100%; overflow: auto; margin-bottom: 15px; }
table { border-collapse: collapse; width: 100%; text-align: left; font-size: .875rem; }
th, td { padding: .6rem .65rem; border-bottom: 1px solid var(--border); }
thead { background: #f0f3ee; }
tbody tr:last-child > * { border-bottom: 0; }
.table-empty { padding: 24px 16px; }
.table-empty span { display: block; color: var(--secondary); }
.pagination { justify-content: flex-end; font-size: .875rem; }
.reading { max-width: 730px; }
.reading section { margin-top: 15px; padding-top: 13px; border-top: 1px solid var(--border); }
.reading ul, .reading ol { padding-left: 1.35rem; }
.reading li + li { margin-top: .4rem; }
.dialog { max-width: min(470px, calc(100% - 2rem)); }
.dialog::backdrop { background: #17251e88; }
.print-only { display: none; }
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }

@media (max-width: 900px) {
  .top-inner { flex-wrap: wrap; padding-block: 9px; gap: 5px 10px; }
  nav { order: 3; flex: 0 0 100%; flex-wrap: wrap; }
  .view { max-height: 65dvh; }
}
@media (max-width: 700px) {
  main { padding-top: 18px; }
  .scanner { grid-template-columns: minmax(0, 1fr); gap: 12px; }
  .hero { align-items: flex-start; flex-direction: column; }
  .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stats div:nth-child(odd) { border-inline-start: 0; }
  .stats div:nth-child(n+3) { border-top: 1px solid var(--border); }
  .recent time { display: none; }
  .recent { grid-template-columns: 38px auto minmax(0, 1fr) auto; gap: 6px; font-size: .875rem; }
  .recent img { width: 38px; height: 38px; }
}
@media (max-width: 420px) {
  nav button { font-size: .8125rem; padding-inline: .45rem; }
  .camera-toolbar, .camera-heading { padding-inline: 10px; }
  .camera-toolbar button, .camera-toolbar .button { padding-inline: .5rem; }
}
@media print {
  body { background: white; font-size: 10pt; }
  .top, .notice, .filters, .screen-table, .pagination, .dialog { display: none !important; }
  main { padding: 0; }
  .print-only { display: block; }
  th, td { padding: 4px; overflow-wrap: anywhere; }
  tr { break-inside: avoid; }
}
~~~

### src/model.ts

~~~typescript
import * as tf from '@tensorflow/tfjs';

export const classes = ['Healthy Leaf', 'Dry/Wilted Leaf', 'Not a Leaf'] as const;
export type LeafClass = typeof classes[number];
export const uncertain = 'Uncertain / Rescan';
export interface Prediction { label: LeafClass | typeof uncertain; confidence: number }
export interface Report {
  version: string; architecture: string; size: number; input: number; thresholds: number[];
  accuracy: number; coverage: number; acceptedAccuracy: number | null; confusion: number[][];
  classes: { label: string; precision: number; recall: number; f1: number; support: number }[];
  counts: Record<string, number[]>; sources: string[];
}

export class LeafModel {
  report?: Report;
  private graph?: tf.GraphModel;

  async load() {
    const response = await fetch('model/report.json');
    if (!response.ok) throw new Error('The local model report is missing.');
    const report: Report = await response.json();
    if (report.thresholds.length !== classes.length) throw new Error('Invalid model metadata.');
    await tf.ready();
    const graph = await tf.loadGraphModel('model/model.json');
    this.graph = graph;
    this.report = report;
  }

  async predict(source: HTMLCanvasElement): Promise<number[]> {
    if (!this.graph || !this.report) throw new Error('The local model is unavailable.');
    const graph = this.graph;
    const input = this.report.input;
    const output = tf.tidy(() => {
      const pixels = tf.browser.fromPixels(source);
      const resized = tf.image.resizeBilinear(pixels, [input, input], false, true);
      const result = graph.predict(resized.toFloat().expandDims(0));
      if (!(result instanceof tf.Tensor)) {
        throw new Error('The local model returned an unsupported output.');
      }
      return result;
    });
    try {
      const probabilities = Array.from(await output.data());
      if (probabilities.length !== classes.length || probabilities.some(value => !Number.isFinite(value))) {
        throw new Error('The local model returned an invalid prediction.');
      }
      return probabilities;
    } finally {
      output.dispose();
    }
  }

  classify(scores: number[]): Prediction {
    const confidence = Math.max(...scores);
    const index = scores.indexOf(confidence);
    return { confidence, label: confidence >= this.report!.thresholds[index] ? classes[index] : uncertain };
  }
}
~~~

### src/records.ts

~~~typescript
import { LeafClass, Prediction } from './model';

export interface RecordEntry extends Prediction {
  id: number; image: string; actual: LeafClass | ''; notes: string; date: string;
}
export class Records {
  private db = new Promise<IDBDatabase>((resolve, reject) => {
    const request = indexedDB.open('ai-plant-doctor', 1);
    request.onupgradeneeded = () => request.result.createObjectStore('tests', { keyPath: 'id', autoIncrement: true });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });

  private async run<T>(mode: IDBTransactionMode, action: (store: IDBObjectStore) => IDBRequest<T>) {
    const db = await this.db;
    return new Promise<T>((resolve, reject) => {
      const transaction = db.transaction('tests', mode);
      const request = action(transaction.objectStore('tests'));
      transaction.oncomplete = () => resolve(request.result);
      transaction.onabort = () => reject(transaction.error);
    });
  }

  list() { return this.run('readonly', store => store.getAll()); }
  add(record: Omit<RecordEntry, 'id'>) { return this.run('readwrite', store => store.add(record)); }
  async edit(id: number, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    const db = await this.db;
    return new Promise<void>((resolve, reject) => {
      const transaction = db.transaction('tests', 'readwrite');
      const store = transaction.objectStore('tests');
      const lookup = store.get(id);
      lookup.onsuccess = () => {
        if (lookup.result) store.put({ ...lookup.result, ...patch });
      };
      transaction.oncomplete = () => resolve();
      transaction.onabort = () => reject(transaction.error);
    });
  }
  remove(id: number) { return this.run('readwrite', store => store.delete(id)); }
  clear() { return this.run('readwrite', store => store.clear()); }
}
~~~

### public/plant.svg

~~~xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192" width="192" height="192"><rect width="192" height="192" rx="32" fill="#173e2c"/><path d="M51 130C27 67 80 43 148 46c1 67-26 110-81 94M47 151l66-66" fill="none" stroke="#d0e7aa" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>
~~~

### public/icons.svg

~~~xml
<svg xmlns="http://www.w3.org/2000/svg">
<!-- Lucide icons. See lucide-license.txt. -->
<symbol id="camera" viewBox="0 0 24 24">
  <path d="M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z" />
  <circle cx="12" cy="13" r="3" />
</symbol>
<symbol id="download" viewBox="0 0 24 24">
  <path d="M12 15V3" />
  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
  <path d="m7 10 5 5 5-5" />
</symbol>
<symbol id="flask" viewBox="0 0 24 24">
  <path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2" />
  <path d="M6.453 15h11.094" />
  <path d="M8.5 2h7" />
</symbol>
<symbol id="printer" viewBox="0 0 24 24">
  <path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2" />
  <path d="M6 9V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6" />
  <rect x="6" y="14" width="12" height="8" rx="1" />
</symbol>
<symbol id="scan" viewBox="0 0 24 24">
  <path d="M3 7V5a2 2 0 0 1 2-2h2" />
  <path d="M17 3h2a2 2 0 0 1 2 2v2" />
  <path d="M21 17v2a2 2 0 0 1-2 2h-2" />
  <path d="M7 21H5a2 2 0 0 1-2-2v-2" />
  <path d="M7 12h10" />
</symbol>
<symbol id="square" viewBox="0 0 24 24">
  <rect width="18" height="18" x="3" y="3" rx="2" />
</symbol>
<symbol id="switch" viewBox="0 0 24 24">
  <path d="m16 3 4 4-4 4" />
  <path d="M20 7H4" />
  <path d="m8 21-4-4 4-4" />
  <path d="M4 17h16" />
</symbol>
<symbol id="upload" viewBox="0 0 24 24">
  <path d="M12 3v12" />
  <path d="m17 8-5-5-5 5" />
  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
</symbol>
</svg>
~~~

### public/lucide-license.txt

~~~text
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

### public/manifest.webmanifest

~~~json
{"name":"AI Plant Doctor","short_name":"Plant Doctor","start_url":"./","scope":"./","display":"standalone","theme_color":"#173e2c","background_color":"#f7f6ed","icons":[{"src":"plant-192.png","sizes":"192x192","type":"image/png","purpose":"any"},{"src":"plant-512.png","sizes":"512x512","type":"image/png","purpose":"any"}]}
~~~
