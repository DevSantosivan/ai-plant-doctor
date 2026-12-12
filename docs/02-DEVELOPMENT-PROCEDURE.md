# Build your own AI Plant Doctor on Windows

This is a **reconstructed learning sequence** based on the working project. It is not a record of the order in which the original files were created. The recorded model results belong to the original model. Your results will change with your photos and training run.

**Read first.** The commands below are for a teacher following the tutorial in a new folder on their own computer. This documentation update does not run those commands. You will create and type the source files yourself. The complete listings are in the [source appendix](COMPLETE-DEVELOPMENT-GUIDE.md#source-listings). No command copies an existing application directory.

## Step 1 · Install and check the tools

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

## Step 2 · Create an empty project and save its configuration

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

## Step 3 · Make a first page before adding the camera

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

## Step 4 · Collect labeled photos and prepare the dataset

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

### Route A · Classroom photos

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

### Route B · The original published-data pipeline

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

## Step 5 · Train the model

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

## Step 6 · Evaluate, export and verify the model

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

## Step 7 · Write the full Angular app, storage and camera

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

## Step 8 · Add installation assets and verify offline startup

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
