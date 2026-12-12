# AI Plant Doctor

## A hands-on development manual for teachers

**Build an offline leaf recognition app from an empty Windows workspace.**

**Audience** Teachers new to programming and machine learning. Estimated total is about 6 to 11 hours of guided work, plus variable photo collection, installation and training time. Schedule the lessons across several sessions.

### How to use this manual

1. Keep this directory together. Open this manual and its COMPLETE-SOURCE-CODE directory side by side. You do not need the original project.
2. Create your own folder and make each file listed in the lessons. Paste the entire matching source sheet into the new file. The printable editions teach from exactly those same complete sheets. A file listed as a replacement changes only that file in your practice project.
3. Type only the commands inside code blocks. Run them in PowerShell from your project root unless a lesson says otherwise. Save before running. For a running server, press Ctrl+C when you need to build the next stage.
4. Use real observations as labels. Complete each lesson’s checklist before moving on. The sample dataset is small on purpose and cannot provide dependable leaf diagnosis.
5. Quick-start automation is optional. It writes the same individual files and is provided for replay, not as a prerequisite to learning what each file does.

### Table of contents

1. [Install the development tools](#lesson-1)
2. [Create a project from an empty folder](#lesson-2)
3. [Collect and label an image dataset](#lesson-3)
4. [Process your first image with Python](#lesson-4)
5. [Train a three-class leaf model](#lesson-5)
6. [Evaluate the trained model](#lesson-6)
7. [Export and verify the offline model](#lesson-7)
8. [Build the first Angular page](#lesson-8)
9. [Add camera and image upload](#lesson-9)
10. [Connect the AI to a photograph or frame](#lesson-10)
11. [Assemble the complete interface](#lesson-11)
12. [Save and verify experiment results](#lesson-12)
13. [Install and prove offline operation](#lesson-13)
14. [Run Healthy Plant vs. Thirsty Plant](#lesson-14)

### Verification and interpretation

The fresh practice run used 78 attributed photos, 36 for training, 18 for validation and 24 for test. Its raw test accuracy was **29.2% (7/24)** and its raw recall for both leaf classes was **0%** and coverage at the validation cutoffs was **0%**. This intentionally small run demonstrated the complete implementation, including actual incorrect classifications. It is not a reliable leaf condition model. The separately bundled original reference model measured 75.9% raw on 162 grouped test photos, with only 17.6% raw dry/wilted recall. Use the reference model when teaching score interpretation or when your small first run performs too poorly for a visually useful demo. In both cases, hydration needs separate evidence.

The practice checks use a new Node installation of project dependencies, a new Python environment, actual CPU training, model export, and staged Chromium runs with a public photo camera fixture. The full source-download route is documented from the original implementation. Physical camera switching, OS installer execution and a controlled face test are separate from these checks.

[Dataset guide](DATASET-GUIDE.md) · [Troubleshooting](TROUBLESHOOTING-GUIDE.md) · [Quick start](QUICK-START.md) · [Source sheet index](COMPLETE-SOURCE-CODE/README.md)

<a id="lesson-1"></a>

## Lesson 1 — Install the development tools

**Learning objective** Install the editor and runtimes. Open PowerShell and verify that it can find each program.

**Materials and software** Windows 64-bit computer, an internet connection, installation permission, and Chrome or Edge for later tests.

**Estimated time** 25 to 40 minutes

**Where to work** Install programs on Windows. You do not need a project folder yet.

### Instructions

1. Download the Windows User Installer for Visual Studio Code. Open it, select Add to PATH if offered, and finish the setup.
2. Open the Node release page, choose the Windows x64 MSI for a Node 24 release at or above 24.15, and keep the npm option selected. The reference workspace used Node 24.22.1 and npm 11.19.1.
3. Install Python 3.12 using the official Python Install Manager. The reference workspace used Python 3.12.16. Close and reopen PowerShell after installing so the launcher is found.
4. In VS Code, select Extensions on the left. Install Python by Microsoft, Pylance by Microsoft if it is not already installed, and Angular Language Service by Angular. These tools add autocomplete and diagnostics. The tools are helpful in the editor and are optional for the build.
5. Open Windows Start, type PowerShell, and open it. Run the commands below one line at a time. A terminal is the window in which you type instructions. PowerShell is the program interpreting those instructions.

### PowerShell

~~~powershell
code --version
node --version
npm --version
py -3.12 --version
py -3.12 -c "print('Python is ready')"
~~~

### Complete source files and explanation

This lesson's complete executable check is the PowerShell block above. VS Code is a code editor. Python and TypeScript are languages. Angular is the framework that organizes the web app. TensorFlow is a library that supplies numerical and learning operations. Node runs tooling and npm installs JavaScript libraries.



### Expected output

Each version command returns a version. The last command prints Python is ready.

![Lesson 1 figure](SCREENSHOTS/01-tools.png)

*Figure 1. Version checks captured from the verification environment. Installation itself was already present on the verification machine.*




### Common errors and solutions

If a command is not recognized, reopen PowerShell. If py can’t find 3.12, open the Python Install Manager and install that runtime, or use its python.exe path. If npm.ps1 is blocked, use npm.cmd in the same commands.

### Completion checklist

- [ ] Node reports a compatible 24.x version and Python reports 3.12.x. VS Code opens and the extensions are visible.

### Practice activity

Explain the difference between VS Code and PowerShell to a colleague.


<a id="lesson-2"></a>

## Lesson 2 — Create a project from an empty folder

**Learning objective** Create the project folders, save the complete configuration, and install the locked dependencies.

**Materials and software** Lesson 1 tools and this manual’s COMPLETE-SOURCE-CODE folder.

**Estimated time** 20 to 35 minutes

**Where to work** Example destination is $HOME\Documents\AI-PLANT-DOCTOR. Keep the downloaded manual bundle outside that new project.

### Instructions

1. Open PowerShell. Create the project and the folders below. If you already have a folder with this name, choose a new name so you do not change that project.
2. Open VS Code with code . or File > Open Folder. Select Terminal > New Terminal and choose PowerShell if needed.
3. In Explorer, use New File to make package.json, angular.json, tsconfig.json, and scripts/serve.mjs. For each file, open the matching complete file in COMPLETE-SOURCE-CODE/02-setup, select all, copy the text, paste into your new file, and save. Transfer package-lock.json exactly from the source sheet. This lock file is intentionally shared verbatim.
4. Run npm ci from the new project root. An npm lockfile specifies exact library versions. npm ci recreates them. The setup stage prepares tooling. Your first Angular page is built in Lesson 8.

### PowerShell

~~~powershell
Set-Location "$HOME\Documents"
New-Item -ItemType Directory AI-PLANT-DOCTOR
Set-Location .\AI-PLANT-DOCTOR
New-Item -ItemType Directory src,public,scripts
code .
npm ci
npm ls @angular/core @tensorflow/tfjs --depth=0
Get-ChildItem -Name
~~~

### Complete source files and explanation

02-setup provides complete package.json, lockfile, angular.json, tsconfig.json and scripts/serve.mjs. package.json defines libraries and commands. angular.json tells the builder where HTML, TS, compiled CSS and assets belong. tsconfig.json checks source and component templates. serve.mjs will host the built files on your computer.

- [02-setup/package.json](COMPLETE-SOURCE-CODE/02-setup/package.json)
- [02-setup/package-lock.json](COMPLETE-SOURCE-CODE/02-setup/package-lock.json)
- [02-setup/angular.json](COMPLETE-SOURCE-CODE/02-setup/angular.json)
- [02-setup/tsconfig.json](COMPLETE-SOURCE-CODE/02-setup/tsconfig.json)
- [02-setup/scripts/serve.mjs](COMPLETE-SOURCE-CODE/02-setup/scripts/serve.mjs)

### Expected output

Before editing there are three empty folders. After editing, the root has package.json, package-lock.json, angular.json, tsconfig.json, public, scripts and src. After npm ci it also has node_modules. Angular core 22.3.2 and TensorFlow.js 4.22.0 are resolved by the package lock.

![Lesson 2 figure](SCREENSHOTS/02-folders.png)

*Figure 2. Folder and installed-package checks from the separate practice workspace.*

![Practice VS Code workspace](SCREENSHOTS/02-vscode.png)

*Conceptual VS Code workspace diagram. The window capture timed out, so use the diagram and the actual folder transcript.*



### Common errors and solutions

If npm cannot find package.json, run Get-Location and open the project root. A .json.txt extension means the editor saved a text filename. JSON uses double quotes and has no trailing commas.

### Completion checklist

- [ ] The lockfile matches the source sheet and npm ci finishes. The new root is separate from any existing project.

### Practice activity

Open package.json and locate the build and start scripts.


<a id="lesson-3"></a>

## Lesson 3 — Collect and label an image dataset

**Learning objective** Build labeled folders and reserve separate objects for learning, tuning, and final testing.

**Materials and software** A phone or camera, observed leaves, non-leaf objects, a notebook and this bundle’s photo credits.

**Estimated time** 45 to 90 minutes for classroom collection; published downloads vary

**Where to work** Create classroom-photos at the project root. Save the complete Python files from COMPLETE-SOURCE-CODE/training into project/training.

### Instructions

1. Choose Route A for classroom photos. Healthy means healthy-looking. Dry/Wilted means visibly dried or wilted using your observations. Not a Leaf includes paper, plastic, and backgrounds. Set aside ambiguous yellow leaves as discussion samples. Label by observation, not by color alone.
2. Keep one main sample in frame. Hold the camera steady in even light. Use multiple backgrounds and angles across all classes. Include green non-leaf items and pale leaves. Avoid photos with names, student faces, or identifying details.
3. Number each physical specimen or photo session. Keep all angles of one specimen/session in one split. Train images teach the network. Validation images select a model and its confidence cutoffs. Test images give the final check on examples the network did not learn from.
4. Create the folder layout below. Aim for 30 train, 10 validation, and 10 test photos per class for a short classroom activity. The software requires at least five usable photos per class per split after filtering. These numbers are teaching targets, not accuracy guarantees.
5. You may practice on the 78 attributed example photos in SAMPLE-DATA without photographing new ones. Transfer their folder structure into classroom-photos and retain PHOTO-CREDITS.json. In Route B, use the original publisher collection scripts after installing Python packages in Lesson 4. The Dataset Guide explains both routes and their sources.

### PowerShell

~~~powershell
foreach ($split in 'train','validation','test') {
  foreach ($label in 'healthy','dry-wilted','not-a-leaf') {
    New-Item -ItemType Directory -Force "classroom-photos/$split/$label"
  }
}
New-Item -ItemType Directory -Force classroom-photos/train/healthy/plant-01
Get-ChildItem .\classroom-photos -Directory
~~~

### Complete source files and explanation

Complete source sheets are training/classroom.py, prepare.py, challenges.py, enrich.py and calibration.py. Route A uses classroom.py in the next lesson. Route B uses the four publisher scripts in the order shown in DATASET-GUIDE.md. The original pipeline keeps publisher labels, groups photos, screens duplicates and writes a split manifest.

- [training/prepare.py](COMPLETE-SOURCE-CODE/training/prepare.py)
- [training/challenges.py](COMPLETE-SOURCE-CODE/training/challenges.py)
- [training/enrich.py](COMPLETE-SOURCE-CODE/training/enrich.py)
- [training/calibration.py](COMPLETE-SOURCE-CODE/training/calibration.py)

### Expected output

A path like classroom-photos/train/healthy/plant-01/photo01.jpg identifies the split, label and group. The supplied practice set has 12 train, 6 validation and 8 test photos for each class before any new filtering.

![Lesson 3 figure](SCREENSHOTS/03-samples.png)

*Figure 3. Three attributed photographs from the practice photo set. The group folders separate train, validation and test.*




### Common errors and solutions

If Windows hides file extensions, enable File name extensions in File Explorer. If two views look almost identical, the program may keep only one. Add genuinely different observations rather than copies.

### Completion checklist

- [ ] Each image has a defensible label and source. No sample group is shared across splits.

### Practice activity

Assign nine objects to splits and explain why two views of the same leaf cannot be in different splits.


<a id="lesson-4"></a>

## Lesson 4 — Process your first image with Python

**Learning objective** Create an isolated Python environment and turn a photograph into a square RGB image.

**Materials and software** Python 3.12, the classroom folder or supplied sample set, complete training source sheets and internet for first dependency install.

**Estimated time** 25 to 45 minutes

**Where to work** Root terminal. Create .venv, training/example-processed.jpg and training/data/manifest.json.

### Instructions

1. Use VS Code Explorer to create training/requirements.txt and training/classroom.py. Save the complete contents from the same two source sheets. Create the other training files from Lesson 3 now if you have not saved them.
2. Create the virtual environment. A virtual environment is a private set of Python libraries for this project. These commands call its python.exe directly, so you do not need to activate it.
3. Use the one command to process one healthy photo. In VS Code, click the original file and the output JPEG to compare them. The command prints the RGB array shape and pixel range.
4. For Route A, use prepare with the classroom-photos folder. For Route B, run the publisher command sequence in DATASET-GUIDE.md instead. Open the produced manifest and inspect a label, split and local path.

### PowerShell

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\training\requirements.txt
$photo = (Get-ChildItem .\classroom-photos\test\healthy -Recurse -File |
  Select-Object -First 1).FullName
.\.venv\Scripts\python.exe .\training\classroom.py one $photo .\training\example-processed.jpg
.\.venv\Scripts\python.exe .\training\classroom.py prepare .\classroom-photos
Get-Item .\training\data\manifest.json
~~~

### Complete source files and explanation

training/classroom.py is complete. process opens a photo using Pillow, applies orientation, converts to red/green/blue channels, center-crops and resizes to 384 × 384, and saves JPEG. NumPy shows RGB pixel values from 0–255. train.py later resizes batches to 128 × 128. The MobileNet graph applies normalization internally, so the app does not divide by 255 again.

- [training/requirements.txt](COMPLETE-SOURCE-CODE/training/requirements.txt)
- [training/classroom.py](COMPLETE-SOURCE-CODE/training/classroom.py)

### Expected output

The command prints (384, 384, 3) and a range. The viewer shows a square JPEG. prepare prints per-class split counts and writes manifest.json.

![Lesson 4 figure](SCREENSHOTS/04-preprocessing.png)

*Figure 4. Actual image processing output from the verification run. The supplied input is already square, so the side-by-side also demonstrates resizing and re-encoding rather than a different field of view.*




### Common errors and solutions

If py is absent, use your installed Python 3.12 executable to create the environment. If a class has fewer than five unique photos, add distinct samples and rerun prepare.

### Completion checklist

- [ ] The output opens as RGB JPEG and all nine class/split counts pass the minimum.

### Practice activity

Use a rectangular photo to observe what the center crop removes.


<a id="lesson-5"></a>

## Lesson 5 — Train a three-class leaf model

**Learning objective** Train MobileNetV3-Small, see a checkpoint save, and identify training versus validation scores.

**Materials and software** Prepared manifest, Python environment, free disk space, internet for ImageNet weights, and a CPU or compatible TensorFlow GPU.

**Estimated time** 30 minutes to several hours depending on data and device

**Where to work** Create training/train.py and training/lab_steps.py using their complete source sheets. Outputs go to training/runs.

### Instructions

1. AI is the broad goal of making software perform tasks that usually require judgment. Machine learning learns from examples. Deep learning uses several connected layers. Transfer learning starts with a model that already learned useful patterns on another dataset.
2. Read the labels at the top of train.py. ImageNet weights initialize MobileNetV3-Small. The first phase freezes its feature layers and teaches a new three-output head. The second phase lets selected layers adjust. One epoch is one pass through the training data.
3. Run the fit command below. The short settings help you complete a practice run. To use the reference epoch budgets, pass 12 and 7 instead. Early stopping can end a phase before its budget.
4. Read loss as the training error signal, and accuracy as the fraction of correct classifications. Validation tracks separate examples. A checkpoint stores weights from a strong validation epoch. The delivered training code compares validation loss between the two phases and chooses the lower one.

### PowerShell

~~~powershell
.\.venv\Scripts\python.exe .\training\lab_steps.py fit --epochs 3 --fine-tune-epochs 2
Get-ChildItem .\training\runs -Filter '*.h5'
Get-Item .\training\runs\lab-inference.keras
~~~

### Complete source files and explanation

training/train.py contains the complete architecture, loader and callbacks. training/lab_steps.py exposes fit, score and bundle as separate lessons. Inputs are 128 × 128 RGB. Class IDs are 0 Healthy, 1 Dry/Wilted, 2 Not a Leaf. Batches contain up to 24 images. Adam updates weights using sparse cross-entropy; the new head uses softmax scores. Dropout and varied views help during training.

- [training/train.py](COMPLETE-SOURCE-CODE/training/train.py)
- [training/lab_steps.py](COMPLETE-SOURCE-CODE/training/lab_steps.py)

### Expected output

You see epoch rows and validation metrics. The run writes two H5 checkpoints, a provenance snapshot, and lab-inference.keras. Your accuracy depends on your own data.

![Lesson 5 figure](SCREENSHOTS/05-training.png)

*Figure 5. Actual CPU training terminal transcript from the separate practice project.*




### Common errors and solutions

First boot may need to download pretrained weights. If memory is low, close other programs. If a split is missing, return to Lesson 4. Do not move the test set into training to raise your score.

### Completion checklist

- [ ] Both phases ran and the inference .keras file exists.

### Practice activity

Identify the checkpoint selected by lowest validation loss and explain why it can differ from maximum validation accuracy.


<a id="lesson-6"></a>

## Lesson 6 — Evaluate the trained model

**Learning objective** Run the held-out test and explain the meaning of the scores.

**Materials and software** Lesson 5 outputs and a labeled test set the model has not trained on.

**Estimated time** 20 to 30 minutes

**Where to work** training/lab_steps.py score uses the training provenance and saved Keras model. Save the transcript at project root if desired.

### Instructions

1. Run the score command. Keep the printed report. Each row reports precision, recall, F1 and support for one class.
2. Compute accuracy by dividing correct predictions by all labeled test images. In the confusion matrix, rows are observed classes and columns are predicted classes. Add the diagonal for correct predictions.
3. Precision asks how often a predicted class was right. Recall asks how many actual samples of a class were found. F1 balances those two measures. Support counts examples in each actual class.
4. Confidence is the winning score for one picture. A reported 99.3% for one picture would not imply 99.3% accuracy. The original 99.3% example is brown paper. The project has no verified controlled human-face benchmark.
5. If the code prints a mistake, open the listed image. Compare orientation, lighting, background and specimen type. Treat these as possible causes rather than proof. The original benchmark confused 28 of 34 actual dry/wilted examples with Healthy in raw predictions.

### PowerShell

~~~powershell
.\.venv\Scripts\python.exe .\training\lab_steps.py score
Get-Content .\training\runs\provenance.json -TotalCount 12
~~~

### Complete source files and explanation

The full score function in training/lab_steps.py selects test rows, computes the winning index for each image, prints scikit-learn classification metrics and the matrix, and reports one actual misclassification when present.

- [training/lab_steps.py](COMPLETE-SOURCE-CODE/training/lab_steps.py)

### Expected output

A measured raw accuracy, class statistics, confusion matrix, and an example error if there are any. The original 162-photo benchmark was 75.9% raw and is listed separately.

![Lesson 6 figure](SCREENSHOTS/06-evaluation.png)

*Figure 6. Actual held-out evaluation transcript from the small practice dataset. It is not a reference benchmark.*




### Common errors and solutions

If a class has zero precision or recall, inspect the matrix and report it honestly. Small samples can produce unstable scores.

### Completion checklist

- [ ] You can state which images were used and the denominator for your accuracy.

### Practice activity

Use the matrix to calculate recall for Dry/Wilted Leaf by hand.


<a id="lesson-7"></a>

## Lesson 7 — Export and verify the offline model

**Learning objective** Generate a browser-compatible graph and compare its outputs with Python.

**Materials and software** Saved Keras model, Python environment and installed Node dependencies.

**Estimated time** 20 to 35 minutes

**Where to work** Generated files go in public/model. Create scripts/verify-model.mjs from the complete QA source sheet.

### Instructions

1. Run the bundle command. It reads validation scores and selects thresholds before producing the final report. A threshold is the minimum score needed to accept the winning class.
2. Open public/model in Explorer. model.json describes the graph and links its weights. weights.bin contains the frozen numerical constants. report.json stores image size, results and cutoffs. The three output positions map to the fixed label order in model.ts.
3. The export function freezes the TensorFlow graph, lists constant names/shapes/types, writes little-endian binary constants, and serializes the remaining graph as TensorFlow.js GraphModel JSON. No cloud API or separate converter is required.
4. Run the Node comparison before continuing. It reads the exported graph and checks its scores against saved Python scores. For the original pipeline, report.py can also generate printable benchmark evidence from the saved run.

### PowerShell

~~~powershell
.\.venv\Scripts\python.exe .\training\lab_steps.py bundle
Get-ChildItem .\public\model
node .\scripts\verify-model.mjs
~~~

### Complete source files and explanation

Complete export code is training/train.py function export. The command wrapper is training/lab_steps.py function bundle. QA/verify-model.mjs is a complete parity test. The optional REFERENCE-MODEL is a separately identified artifact and is not used when you follow the build-your-own path.

- [training/train.py](COMPLETE-SOURCE-CODE/training/train.py)
- [training/lab_steps.py](COMPLETE-SOURCE-CODE/training/lab_steps.py)
- [QA/verify-model.mjs](COMPLETE-SOURCE-CODE/QA/verify-model.mjs)

### Expected output

The graph, weights, and report exist, and the compare utility prints a parity pass for the supplied run’s stored comparison photos. Your reference model size and cutoffs can differ.

![Lesson 7 figure](SCREENSHOTS/07-export.png)

*Figure 7. Actual generated model files and Node verification output from the new practice project.*




### Common errors and solutions

A missing .keras file means fit did not finish. Missing parity data means bundle did not finish. A graph or weight mismatch can happen if model files from different runs were mixed.

### Completion checklist

- [ ] All three files are from the same export and the parity command passes.

### Practice activity

Explain which file you would inspect to learn the confidence thresholds and which file contains the weights.


<a id="lesson-8"></a>

## Lesson 8 — Build the first Angular page

**Learning objective** Create a one-page Angular app and make its button update the screen.

**Materials and software** Lesson 2 project, VS Code and a browser. Keep the model files from Lesson 7 in public/model.

**Estimated time** 20 to 30 minutes

**Where to work** Create src/index.html, src/main.ts, src/app.html and src/styles.scss.

### Instructions

1. Type or paste the complete four files from 08-first-page into src. Save all files with Ctrl+K, then S, or use File > Save All.
2. TypeScript is JavaScript with type checking. HTML structures the page, and SCSS describes its appearance. Angular joins an HTML template and behavior into a component. A service is reusable logic, such as the model loader or database code in later lessons.
3. A signal is a value Angular watches. The starter button uses an event binding, (click), to change it. The template reads ready() and uses @if to display a message. The link between state and HTML is data binding.
4. Run npm start from the project root. Open the printed URL. Click Begin. When a lesson asks you to replace files, stop the running server first with Ctrl+C and run npm start again after saving.

### PowerShell

~~~powershell
npm start
# Open this in a second PowerShell terminal if needed
Start-Process 'http://127.0.0.1:4200/'
~~~

### Complete source files and explanation

08-first-page/src has all four files. src/index.html holds the custom root tag. main.ts registers the App component. app.html supplies content and the click action. styles.scss defines the basic page. The build settings from Lesson 2 already include these files.

- [08-first-page/src/index.html](COMPLETE-SOURCE-CODE/08-first-page/src/index.html)
- [08-first-page/src/main.ts](COMPLETE-SOURCE-CODE/08-first-page/src/main.ts)
- [08-first-page/src/app.html](COMPLETE-SOURCE-CODE/08-first-page/src/app.html)
- [08-first-page/src/styles.scss](COMPLETE-SOURCE-CODE/08-first-page/src/styles.scss)

### Expected output

The browser shows AI Plant Doctor with a Begin button. Clicking it prints The app is ready.

![Lesson 8 figure](SCREENSHOTS/08-first-page.png)

*Figure 8. The actual beginner page in Chromium after clicking Begin.*




### Common errors and solutions

If port 4200 is busy, close your earlier server or set $env:PLANT_PORT='4235' before npm start. Keep using the selected port when opening the page.

### Completion checklist

- [ ] You can start the server, see the title, and trigger the signal update.

### Practice activity

Change the subtitle in the practice copy, restart, and find the change in your browser.


<a id="lesson-9"></a>

## Lesson 9 — Add camera and image upload

**Learning objective** Show, stop and switch a preview, and upload a photo before using AI.

**Materials and software** Chrome or Edge, a camera or local JPEG, and the Lesson 8 project.

**Estimated time** 30 to 45 minutes

**Where to work** Replace src/main.ts, src/app.html and src/styles.scss with the complete 09-camera versions. Keep index.html.

### Instructions

1. Save the three camera stage source files, then rebuild and open your localhost URL.
2. Click Start camera. When the browser asks, select Allow. MediaDevices is the browser interface for requesting a camera stream. The stream is connected to the video element and starts playing.
3. Click Stop camera and check that the preview closes. The code stops each track. If more than one camera is available, try Switch camera. A request for front/rear orientation can still fail on some devices.
4. Select Upload image and choose an existing JPEG. It should display without starting the webcam. The upload stays on your device.
5. To test an error, deny camera permission in a disposable browser profile or temporarily block it in browser site settings. Re-enable it using the address bar permission controls after checking the message.

### PowerShell

~~~powershell
npm start
~~~

### Complete source files and explanation

09-camera/src/main.ts requests getUserMedia, assigns srcObject, enumerates cameras and stops tracks. app.html provides the preview and controls. styles.scss preserves image proportions and wraps toolbar buttons on small screens.

- [09-camera/src/main.ts](COMPLETE-SOURCE-CODE/09-camera/src/main.ts)
- [09-camera/src/app.html](COMPLETE-SOURCE-CODE/09-camera/src/app.html)
- [09-camera/src/styles.scss](COMPLETE-SOURCE-CODE/09-camera/src/styles.scss)

### Expected output

A camera preview appears when allowed. Stop closes it. Upload displays the chosen image. Hardware switching appears only when multiple camera inputs are reported.

![Lesson 9 figure](SCREENSHOTS/09-camera.png)

*Figure 9. The camera-only lesson using a simulated camera that replays a real public leaf photograph. Physical front/rear switching was not checked.*




### Common errors and solutions

Camera may be blocked on an unsecured LAN address, already in use, or denied. Use localhost or trusted HTTPS and close other camera programs. Upload is a useful alternative.

### Completion checklist

- [ ] Start and stop work or you observe an honest permission error. Upload works. If you have two cameras, document the result of switching.

### Practice activity

Explain which button releases the camera and where the code stops its tracks.


<a id="lesson-10"></a>

## Lesson 10 — Connect the AI to a photograph or frame

**Learning objective** Run one local prediction and understand RGB tensors, class mapping, scores and cleanup.

**Materials and software** A verified export, the camera stage, and held-out healthy, dry/wilted and non-leaf photos.

**Estimated time** 30 to 50 minutes

**Where to work** Replace the three stage files and create src/model.ts from 10-inference. Keep the exported model in public/model.

### Instructions

1. Save the four complete source files. Build and wait for Model ready. model.ts loads report and graph from the same website address. The output label order is defined in the source and matches training.
2. Upload one held-out photo from each of the three classes. Write down the actual class, predicted class, score and any rescan. A wrong answer is a valid test observation.
3. Click Start camera and then Scan one frame. The crop keeps a centered square, using 85% of the smaller video side. Upload uses the full centered square. Canvas draws it to 384 × 384.
4. A tensor is an array with a shape. The code converts Canvas to RGB, resizes to 128 × 128, casts to float and adds a batch dimension, giving 1 × 128 × 128 × 3. The graph runs inference, which means applying already trained weights to an input.
5. The largest of the three softmax scores identifies the raw class and supplies confidence. The class threshold can reject that result as uncertain. tf.tidy clears intermediate tensors, and the output tensor is disposed after reading its values.
6. A face may score as Not a Leaf because its visual features resemble the model’s broad non-leaf class. The system has no separate face detector and can also reject or misclassify a face. Do not use student faces as a routine test.

### PowerShell

~~~powershell
Get-ChildItem .\public\model
npm start
~~~

### Complete source files and explanation

10-inference/src contains main.ts, model.ts, app.html and styles.scss. LeafModel.load reads graph and report, predict transforms and runs the input, and classify applies the threshold. This stage scans a single image on request. Lesson 11 adds live stabilization.

- [10-inference/src/main.ts](COMPLETE-SOURCE-CODE/10-inference/src/main.ts)
- [10-inference/src/app.html](COMPLETE-SOURCE-CODE/10-inference/src/app.html)
- [10-inference/src/styles.scss](COMPLETE-SOURCE-CODE/10-inference/src/styles.scss)
- [10-inference/src/model.ts](COMPLETE-SOURCE-CODE/10-inference/src/model.ts)

### Expected output

One classification and a confidence percentage appear for each readable sample; an uncertain result is allowed. You can identify which crop was used.

![Lesson 10 figure](SCREENSHOTS/10-inference.png)

*Figure 10. Single-image inference in the separate practice build using the freshly exported model.*


See [dry sample result](SCREENSHOTS/10-dry-wilted.png) and [non-leaf sample result](SCREENSHOTS/10-not-a-leaf.png) for genuine outputs with the practice model. Compare the photo’s documented selection with the actual model response.


### Common errors and solutions

If Model unavailable appears, confirm all three files are from one export and named exactly. After replacement, restart the production serve command. If prediction fails, check browser console and the model URLs.

### Completion checklist

- [ ] Each of the three photo types produces a result or explicit uncertain state. No guaranteed Dry/Wilted outcome is needed to pass this lesson.

### Practice activity

Try the same leaf on a different background and document the change.


<a id="lesson-11"></a>

## Lesson 11 — Assemble the complete interface

**Learning objective** Introduce the full application layout, entry pages and live scan mode in a working build.

**Materials and software** Lesson 10 app and the full 11-interface source sheets.

**Estimated time** 35 to 60 minutes

**Where to work** Replace the source files under src and add public/icons.svg, public/plant.svg and public/lucide-license.txt. Keep public/model and the existing index.html.

### Instructions

1. In VS Code, save all complete files from 11-interface under the same relative paths. This includes an in-memory Records service so you can learn the interface first. It works while the page is open.
2. Run and explore Overview, Live Scanner, Results, Science Guide and Model Information. Observe header navigation, camera controls, a prominent preview, and an adjacent prediction panel.
3. Start camera and wait for five frames. For live prediction, the app averages the three scores across the latest five frames and requires four agreeing labels and a matching newest frame. This suppresses rapid changes.
4. Upload a non-leaf control. If accepted as Not a Leaf, the UI shows No leaf detected. Allow non-leaf test records explicitly if you want to record that control. Check the width of the layout by narrowing your browser or using DevTools device emulation.
5. Open Model Information and check that it uses your actual report data. The screenshot shows the same interface connected to the documented reference model for visual comparison.

### PowerShell

~~~powershell
npm start
~~~

### Complete source files and explanation

11-interface/src/main.ts, app.html, styles.scss, model.ts and records.ts are complete. main.ts handles navigation, state, camera and inference. One root template renders the five views. SCSS sets restrained colors, spacing, a 70/30 scanner layout and mobile stacking. The public logo and Lucide SVG sprite are bundled files with attribution.

- [11-interface/src/main.ts](COMPLETE-SOURCE-CODE/11-interface/src/main.ts)
- [11-interface/src/app.html](COMPLETE-SOURCE-CODE/11-interface/src/app.html)
- [11-interface/src/styles.scss](COMPLETE-SOURCE-CODE/11-interface/src/styles.scss)
- [11-interface/src/model.ts](COMPLETE-SOURCE-CODE/11-interface/src/model.ts)
- [11-interface/src/records.ts](COMPLETE-SOURCE-CODE/11-interface/src/records.ts)
- [11-interface/public/icons.svg](COMPLETE-SOURCE-CODE/11-interface/public/icons.svg)
- [11-interface/public/plant.svg](COMPLETE-SOURCE-CODE/11-interface/public/plant.svg)
- [11-interface/public/lucide-license.txt](COMPLETE-SOURCE-CODE/11-interface/public/lucide-license.txt)

### Expected output

All five pages work, and scan scores update after a stable window. A test record is visible during the open session. Refresh can clear those Lesson 11 records until you install IndexedDB in Lesson 12.

![Lesson 11 figure](SCREENSHOTS/11-interface.png)

*Figure 11. The complete scanner running against the original reference-model bundle, with Chromium replaying a public photograph.*




### Common errors and solutions

If icons do not show, verify public/icons.svg. If no prediction appears during video, wait for model readiness and stabilization, then try an upload. A local-only graph and offline cache are separate, and caching is installed in Lesson 13.

### Completion checklist

- [ ] All pages open, live and upload modes display predictions, and the narrow layout stacks the scanner.

### Practice activity

Change the Science Guide’s example material in the practice copy.


<a id="lesson-12"></a>

## Lesson 12 — Save and verify experiment results

**Learning objective** Store captures in IndexedDB, verify observations, and export or print results.

**Materials and software** Lesson 11 app, a sample image and a browser that permits local storage.

**Estimated time** 25 to 40 minutes

**Where to work** Replace only src/records.ts with the complete 12-records version.

### Instructions

1. IndexedDB is a database built into the browser. It keeps local data across reloads for one browser profile and exact website address. Save the complete IndexedDB Records file over the Lesson 11 memory version.
2. Run the app. Scan a photo, click Record result, open Results, choose Actual condition, and enter notes. The scanner stores the last crop as a JPEG data URL, label, confidence and timestamp.
3. Reload and verify the row and notes remain. A matching observed class marks a result Correct. Accuracy is correct divided by verified tests. Pending rows are excluded. A verified uncertain result is a miss.
4. Click Export CSV and open the downloaded file. It stores row fields and notes. Click Print report and check print preview. The print view includes images. Try deleting a disposable record and observe the confirmation.

### PowerShell

~~~powershell
npm start
~~~

### Complete source files and explanation

12-records/src/records.ts is complete. It opens database ai-plant-doctor, creates the tests store with automatic IDs, and uses transactions for list/add/edit/remove/clear. The complete callers and CSV/print code are already in 11-interface/src/main.ts and app.html.

- [12-records/src/records.ts](COMPLETE-SOURCE-CODE/12-records/src/records.ts)

### Expected output

A result persists after reload. CSV downloads successfully and the print view shows the recorded photo and notes.

![Lesson 12 figure](SCREENSHOTS/12-results.png)

*Figure 12. Actual result and observation saved in a disposable Chromium browser profile during manual verification.*




### Common errors and solutions

Keep the same scheme, host, port and browser profile. A changed address uses a separate database. Browser privacy settings or storage limits can block saves.

### Completion checklist

- [ ] A row survives reload, the observation changes the verified outcome, CSV downloads, and the print view has the expected data.

### Practice activity

Record one correct, one incorrect and one pending test and calculate the displayed accuracy.


<a id="lesson-13"></a>

## Lesson 13 — Install and prove offline operation

**Learning objective** Build production assets, enable prefetch caching, and show inference after a network-disabled reload.

**Materials and software** Lesson 12 app, all three generated model files and Chrome or Edge.

**Estimated time** 25 to 40 minutes

**Where to work** Apply the complete 13-offline files. These update angular.json, src/main.ts and src/index.html and add ngsw-config.json and the PWA manifest/icons.

### Instructions

1. Save the complete offline source files at their matching paths. Keep existing app.html, styles.scss, model.ts, records.ts and public/model. A service worker is browser code that can answer requests from a local cache. A web app manifest describes an installable app and its icons.
2. Build production, then run the local server. Angular bundles dependencies and copies static model files. The service worker prefetches built files when you first load the app. Python is used to make the model and does not run during scanning.
3. Open the same URL and wait for Ready for offline use. If your browser offers Install app in the address bar or menu, install it. If testing over a network, use trusted HTTPS. Loopback is sufficient on your own machine.
4. Open DevTools > Network and choose Offline while keeping the app origin the same. Reload, upload the same held-out photo, and compare prediction and confidence. Restore Online after testing. The previous setup is essential because a brand-new profile has no cached app.
5. In DevTools > Application, inspect Service Workers, Cache Storage, and IndexedDB. The first two support offline app/model loading. The last keeps your experiment records.

### PowerShell

~~~powershell
npm run build
Get-ChildItem .\dist\plant-doctor\browser
node .\scripts\serve.mjs
~~~

### Complete source files and explanation

13-offline includes the complete production angular.json, ngsw-config.json, src/index.html and src/main.ts, public/manifest.webmanifest and both PNG icons. Angular generates ngsw-worker.js and ngsw.json. The cache includes weights.bin and the two model JSON files.

- [13-offline/angular.json](COMPLETE-SOURCE-CODE/13-offline/angular.json)
- [13-offline/ngsw-config.json](COMPLETE-SOURCE-CODE/13-offline/ngsw-config.json)
- [13-offline/src/index.html](COMPLETE-SOURCE-CODE/13-offline/src/index.html)
- [13-offline/src/main.ts](COMPLETE-SOURCE-CODE/13-offline/src/main.ts)
- [13-offline/public/manifest.webmanifest](COMPLETE-SOURCE-CODE/13-offline/public/manifest.webmanifest)
- [13-offline/public/plant-192.png](COMPLETE-SOURCE-CODE/13-offline/public/plant-192.png)
- [13-offline/public/plant-512.png](COMPLETE-SOURCE-CODE/13-offline/public/plant-512.png)

### Expected output

The browser can reload the cached app with simulated network access disabled and still classify a local photo. One-time downloads and published dataset collection may need internet.

![Lesson 13 figure](SCREENSHOTS/13-offline.png)

*Figure 13. The practice app after an offline-mode reload, showing a real prediction from the freshly trained and exported model.*




### Common errors and solutions

If you see a network error, disable DevTools Offline, reload the same origin and wait for the controlling service worker. Do not clear site data as a first step; that can remove both cache and records.

### Completion checklist

- [ ] You verified an actual offline reload and a subsequent inference. Install if offered, and note the browser and device you used.

### Practice activity

Explain what would happen if you opened the app on a completely new phone while disconnected.


<a id="lesson-14"></a>

## Lesson 14 — Run Healthy Plant vs. Thirsty Plant

**Learning objective** Compare predictions with observed leaf conditions and write an evidence-based conclusion.

**Materials and software** Installed or locally served app, a healthy-looking leaf, visibly dry or wilted leaf, non-leaf controls, optional ambiguous yellow leaf, water-history or soil-moisture notes, and a printed record sheet.

**Estimated time** 35 to 55 minutes

**Where to work** Live Scanner and Results. No source changes are required. Keep raw observation notes with your exported report.

### Instructions

1. Ask the class: How often does AI agree with our observed visual condition? Water can help maintain cell pressure, called turgor, but heat, age, disease, damaged roots and overwatering can also change appearance.
2. Prepare numbered samples, including an unrelated object. Before scanning, note visible shape, texture and signs for each. Record watering history and soil condition separately if you have them.
3. Keep angle, lighting and distance consistent. Center one item at a time. Decide in advance whether to use the first attempt or allow a set number of rescans. Record uncertain outcomes and keep pending labels for observations you cannot justify.
4. Record each prediction and score in the app. For non-leaf control tests, enable Allow non-leaf test records. Enter observed condition and notes in Results. Count matches and report how many were verified.
5. Compute correct divided by verified trials, times 100. Discuss which examples were hardest, whether changing one background changes results, and why a high score on one image does not establish overall accuracy.
6. Write a conclusion using your own counts. Example template: The model agreed with X of Y verified visual observations. It was less reliable for Z. We used separate evidence to discuss plant water needs. Visual classification alone cannot prove that a plant needs water.

### PowerShell

~~~powershell
npm start
# Skip the command if the cached installed app is already opening offline
~~~

### Complete source files and explanation

No new source file is needed. The Science Guide page, camera, results and export features are all part of the app you completed. Use the blank printable table beneath the figure.



### Expected output

A real classroom record and an evidence-based conclusion, including how many tests were inconclusive.

![Lesson 14 figure](SCREENSHOTS/14-experiment.png)

*Figure 14. Conceptual classroom flow. Sample preparation and recording steps are shown without simulated student results.*



| Sample ID | Observed condition | AI prediction | Confidence | Match / rescan | Notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |
| | | | | | |
| | | | | | |

### Common errors and solutions

If healthy and dry samples look similar, use observation notes and avoid forcing uncertain ground truth. If the model is wrong or returns Rescan, keep that evidence.

### Completion checklist

- [ ] You can explain the research question, calculate verified accuracy and state why it cannot diagnose hydration.

### Practice activity

Repeat one sample on two backgrounds while holding other conditions fixed. Compare the predictions.

## Appendix · Complete copy-ready source sheets

The same complete files are included individually in COMPLETE-SOURCE-CODE. Transfer the lockfile and PNG binaries from the companion. Each listing below is a complete text file.

### 02-setup/package.json

~~~json
{"name":"ai-plant-doctor","version":"1.0.0","private":true,"scripts":{"build":"ng build","start":"npm run build && node scripts/serve.mjs"},"dependencies":{"@angular/common":"^22.0.0","@angular/compiler":"^22.0.0","@angular/core":"^22.0.0","@angular/platform-browser":"^22.0.0","@angular/service-worker":"^22.0.0","@fontsource-variable/source-sans-3":"^5.3.1","@tensorflow/tfjs":"^4.22.0","buffer":"^6.0.3","rxjs":"^7.8.0","tslib":"^2.8.0"},"devDependencies":{"@angular/build":"^22.0.0","@angular/cli":"^22.0.0","@angular/compiler-cli":"^22.0.0","playwright":"^1.65.2","typescript":"~6.0.0"}}
~~~

### 02-setup/angular.json

~~~json
{
  "version": 1,
  "projects": {
    "plant-doctor": {
      "projectType": "application",
      "root": "",
      "sourceRoot": "src",
      "architect": {
        "build": {
          "builder": "@angular/build:application",
          "options": {
            "outputPath": "dist/plant-doctor",
            "index": "src/index.html",
            "browser": "src/main.ts",
            "tsConfig": "tsconfig.json",
            "assets": [
              {
                "glob": "**/*",
                "input": "public"
              }
            ],
            "styles": [
              "src/styles.scss"
            ]
          }
        }
      }
    }
  }
}
~~~

### 02-setup/tsconfig.json

~~~json
{"compilerOptions":{"target":"ES2022","module":"ESNext","moduleResolution":"bundler","lib":["ES2022","DOM"],"strict":true,"skipLibCheck":true,"experimentalDecorators":true,"useDefineForClassFields":false},"angularCompilerOptions":{"strictTemplates":true},"files":["src/main.ts"]}
~~~

### 02-setup/scripts/serve.mjs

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

### training/classroom.py

~~~python
"""Prepare one teacher-collected dataset and demonstrate image preprocessing."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import imagehash
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CLASSES = {"healthy": 0, "dry-wilted": 1, "not-a-leaf": 2}
SPLITS = ("train", "validation", "test")


def process(source, destination):
    with Image.open(source) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        square = ImageOps.fit(rgb, (384, 384), method=Image.Resampling.BILINEAR)
    destination.parent.mkdir(parents=True, exist_ok=True)
    square.save(destination, "JPEG", quality=90)
    pixels = np.asarray(square, dtype=np.float32)
    print(f"{source.name}: {pixels.shape}, {pixels.min():.0f} to {pixels.max():.0f}")


def prepare(source):
    rows = []
    seen = []
    used_groups = {}
    counts = Counter()
    for split in SPLITS:
        for name, label in CLASSES.items():
            directory = source / split / name
            if not directory.is_dir():
                raise ValueError(f"Missing folder: {directory}")
            for photo in sorted(directory.glob("*/*")):
                if photo.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                    continue
                group = photo.parent.name.casefold()
                if used_groups.setdefault(group, split) != split:
                    raise ValueError(f"Sample group {group} is shared across splits")
                with Image.open(photo) as image:
                    signature = int(str(imagehash.phash(ImageOps.exif_transpose(image))), 16)
                if any((signature ^ previous).bit_count() <= 5 for previous in seen):
                    print(f"Skipped visually similar image: {photo}")
                    continue
                relative = photo.relative_to(source).as_posix()
                code = hashlib.sha256(relative.encode("utf8")).hexdigest()[:20]
                destination = DATA / "images" / (code + ".jpg")
                process(photo, destination)
                seen.append(signature)
                counts[split, label] += 1
                rows.append(dict(path=destination.relative_to(DATA).as_posix(), file=relative,
                                 label=label, split=split, group=group, subtype=name,
                                 source="Teacher-collected classroom dataset",
                                 license="Confirm permission before redistributing"))
    for split in SPLITS:
        for name, label in CLASSES.items():
            print(split, name, counts[split, label])
            if counts[split, label] < 5:
                raise ValueError(f"Need at least five usable photos for {split}/{name}")
    (DATA / "manifest.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    single = commands.add_parser("one")
    single.add_argument("source", type=Path)
    single.add_argument("destination", type=Path)
    bundle = commands.add_parser("prepare")
    bundle.add_argument("source", type=Path)
    options = parser.parse_args()
    if options.command == "one":
        process(options.source, options.destination)
    else:
        prepare(options.source)


if __name__ == "__main__":
    main()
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

### training/lab_steps.py

~~~python
"""Separate fit, score and export checkpoints for the classroom lessons."""
import argparse
import json
import shutil

import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from train import BUNDLE, DATA, LABELS, RUNS, SEED, dataset, evaluate, tf, thresholds, train

MODEL = RUNS / "lab-inference.keras"


def read_rows():
    return json.loads((DATA / "manifest.json").read_text(encoding="utf8"))


def select(rows, split):
    return [row for row in rows if row["split"] == split]


def fit(rows, epochs, fine_tune_epochs):
    tf.keras.utils.set_random_seed(SEED)
    print("Training device:", tf.config.list_physical_devices("GPU") or "CPU", flush=True)
    for split in ("train", "validation", "test"):
        subset = select(rows, split)
        if any(sum(row["label"] == label for row in subset) < 5 for label in range(3)):
            raise ValueError(f"Need five usable photos per class in {split}")
    RUNS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA / "manifest.json", RUNS / "provenance.json")
    model = train(select(rows, "train"), select(rows, "validation"), epochs, fine_tune_epochs)
    model.save(MODEL)
    print("Saved:", MODEL)


def score(model, rows):
    test = select(rows, "test")
    truth = np.array([row["label"] for row in test])
    scores = model.predict(dataset(test), verbose=0)
    winners = scores.argmax(axis=1)
    print(classification_report(truth, winners, labels=range(3), target_names=LABELS, zero_division=0))
    print("Confusion matrix:", confusion_matrix(truth, winners, labels=range(3)).tolist())
    print("Raw test accuracy:", float((truth == winners).mean()))
    errors = np.flatnonzero(truth != winners)
    if len(errors):
        index = errors[0]
        print("Example error:", test[index]["path"], LABELS[truth[index]],
              "predicted", LABELS[winners[index]], "confidence", round(float(scores[index].max()), 3))


def bundle(model, rows):
    validation = select(rows, "validation")
    scores = model.predict(dataset(validation), verbose=0)
    limits = thresholds(np.array([row["label"] for row in validation]), scores)
    staging = RUNS / "lab-tfjs"
    staging.mkdir(parents=True, exist_ok=True)
    evaluate(model, rows, limits, staging)
    shutil.copytree(staging, BUNDLE, dirs_exist_ok=True)
    print("Published model files:", BUNDLE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("fit", "score", "bundle"))
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--fine-tune-epochs", type=int, default=7)
    options = parser.parse_args()
    if options.epochs < 1 or options.fine_tune_epochs < 1:
        parser.error("Both epoch counts must be at least one")
    if options.step == "fit":
        fit(read_rows(), options.epochs, options.fine_tune_epochs)
        return
    # Read the exact split snapshot saved with this model.
    rows = json.loads((RUNS / "provenance.json").read_text(encoding="utf8"))
    checkpoint = tf.keras.models.load_model(MODEL, compile=False)
    if options.step == "score":
        score(checkpoint, rows)
    else:
        bundle(checkpoint, rows)


if __name__ == "__main__":
    main()
~~~

### QA/verify-model.mjs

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

### 08-first-page/src/index.html

~~~html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <base href="/">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Plant Doctor</title>
</head>
<body><plant-doctor></plant-doctor></body>
</html>
~~~

### 08-first-page/src/main.ts

~~~typescript
import { Component, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({ selector: 'plant-doctor', templateUrl: './app.html' })
class App {
  readonly ready = signal(false);
}
bootstrapApplication(App).catch(console.error);
~~~

### 08-first-page/src/app.html

~~~html
<main>
  <h1>AI Plant Doctor</h1>
  <p>Healthy Plant vs. Thirsty Plant</p>
  <button (click)="ready.set(true)">Begin</button>
  @if (ready()) { <p role="status">The app is ready.</p> }
</main>
~~~

### 08-first-page/src/styles.scss

~~~scss
body { margin: 0; background: #f7f8f5; color: #17251e; font: 1rem/1.5 system-ui, sans-serif; }
main { max-width: 54rem; padding: 2rem 1rem; margin: auto; }
button { padding: .6rem 1rem; background: #174a36; color: white; border: 0; border-radius: .3rem; font: inherit; cursor: pointer; }
button:focus-visible { outline: 2px solid #174a36; outline-offset: 3px; }
~~~

### 09-camera/src/main.ts

~~~typescript
import { Component, ElementRef, ViewChild, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({ selector: 'plant-doctor', templateUrl: './app.html' })
class App {
  @ViewChild('video') video!: ElementRef<HTMLVideoElement>;
  readonly active = signal(false);
  readonly busy = signal(false);
  readonly message = signal('');
  readonly image = signal('');
  readonly canSwitch = signal(false);
  private stream?: MediaStream;
  private facing: 'user' | 'environment' = 'environment';

  constructor() { window.addEventListener('pagehide', () => this.stop()); }

  async start(switchCamera = false) {
    if (!navigator.mediaDevices?.getUserMedia) {
      this.message.set('Open this page on localhost or trusted HTTPS.');
      return;
    }
    if (this.busy()) return;
    this.stop();
    this.busy.set(true);
    this.message.set('');
    this.image.set('');
    if (switchCamera) this.facing = this.facing === 'user' ? 'environment' : 'user';
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: false, video: { facingMode: switchCamera ? { exact: this.facing } : { ideal: this.facing } }
      });
      this.stream = stream;
      this.video.nativeElement.srcObject = stream;
      await this.video.nativeElement.play();
      this.active.set(true);
      const devices = await navigator.mediaDevices.enumerateDevices();
      this.canSwitch.set(devices.filter(item => item.kind === 'videoinput').length > 1);
    } catch (error) {
      this.stop();
      this.message.set((error as Error).name + '. Check camera permission or upload a photo.');
    } finally {
      this.busy.set(false);
    }
  }

  stop() {
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = undefined;
    if (this.video) this.video.nativeElement.srcObject = null;
    if (this.image()) URL.revokeObjectURL(this.image());
    this.image.set('');
    this.active.set(false);
  }

  upload(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;
    this.stop();
    this.message.set('');
    this.image.set(URL.createObjectURL(file));
  }
}

bootstrapApplication(App).catch(console.error);
~~~

### 09-camera/src/app.html

~~~html
<main>
  <h1>AI Plant Doctor</h1>
  <p>Camera practice</p>
  <video #video autoplay playsinline muted [hidden]="!active()" aria-label="Camera preview"></video>
  @if (image(); as photo) { <img [src]="photo" alt="Uploaded photo" (error)="message.set('The image could not be opened.')"> }
  <div class="controls">
    <button (click)="start()" [disabled]="busy() || active()">Start camera</button>
    <button (click)="stop()" [disabled]="!active() || busy()">Stop camera</button>
    @if (canSwitch() && active()) { <button (click)="start(true)" [disabled]="busy()">Switch camera</button> }
    <label>Upload image <input type="file" accept="image/*" (change)="upload($event)" [disabled]="busy()"></label>
  </div>
  <p role="status">{{ message() }}</p>
</main>
~~~

### 09-camera/src/styles.scss

~~~scss
body { margin: 0; background: #f7f8f5; color: #17251e; font: 1rem/1.5 system-ui, sans-serif; }
main { max-width: 54rem; padding: 2rem 1rem; margin: auto; }
video, img { display: block; width: min(100%, 36rem); max-height: 56vh; object-fit: contain; background: #e7eee8; }
[hidden] { display: none !important; }
.controls { margin-top: 1rem; display: flex; flex-wrap: wrap; align-items: center; gap: .6rem; }
button { padding: .55rem .85rem; background: #174a36; color: white; border: 0; border-radius: .3rem; font: inherit; }
button:disabled { opacity: .55; }
:focus-visible { outline: 2px solid #174a36; outline-offset: 3px; }
~~~

### 10-inference/src/main.ts

~~~typescript
import { PercentPipe } from '@angular/common';
import { Component, ElementRef, ViewChild, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';
import { LeafModel, Prediction } from './model';

@Component({ selector: 'plant-doctor', imports: [PercentPipe], templateUrl: './app.html' })
class App {
  @ViewChild('video') video!: ElementRef<HTMLVideoElement>;
  readonly active = signal(false);
  readonly busy = signal(false);
  readonly status = signal('Loading model');
  readonly message = signal('');
  readonly prediction = signal<Prediction | null>(null);
  readonly preview = signal('');
  private readonly model = new LeafModel();
  private stream?: MediaStream;
  private request = 0;

  constructor() {
    this.model.load().then(() => this.status.set('Model ready'))
      .catch(() => this.status.set('Model unavailable. Check public/model.'));
    window.addEventListener('pagehide', () => this.stop());
  }

  async start() {
    if (this.busy()) return;
    this.stop();
    const request = this.request;
    this.busy.set(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      if (request !== this.request) {
        stream.getTracks().forEach(track => track.stop());
        return;
      }
      this.stream = stream;
      this.video.nativeElement.srcObject = stream;
      await this.video.nativeElement.play();
      if (request === this.request) this.active.set(true);
    } catch {
      if (request === this.request) {
        this.stop();
        this.message.set('Camera unavailable. Check permissions or upload a photo.');
      }
    } finally {
      if (request === this.request) this.busy.set(false);
    }
  }

  stop() {
    this.request++;
    this.stream?.getTracks().forEach(track => track.stop());
    this.stream = undefined;
    if (this.video) this.video.nativeElement.srcObject = null;
    this.active.set(false);
    this.busy.set(false);
    this.prediction.set(null);
    this.preview.set('');
    this.message.set('');
  }

  private async classify(source: CanvasImageSource, width: number, height: number, fraction: number) {
    if (!this.model.report || !width || !height) return;
    const current = this.request;
    const side = Math.min(width, height) * fraction;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 384;
    canvas.getContext('2d')!.drawImage(source, (width - side) / 2, (height - side) / 2, side, side, 0, 0, 384, 384);
    const scores = await this.model.predict(canvas);
    if (current === this.request) {
      this.prediction.set(this.model.classify(scores));
      this.preview.set(canvas.toDataURL('image/jpeg', .88));
    }
  }

  async snapshot() {
    const video = this.video.nativeElement;
    try { await this.classify(video, video.videoWidth, video.videoHeight, .85); }
    catch { this.message.set('Prediction failed. Check the model and try again.'); }
  }

  async upload(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;
    this.stop();
    const current = this.request;
    const url = URL.createObjectURL(file);
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      if (current === this.request) await this.classify(image, image.naturalWidth, image.naturalHeight, 1);
    } catch {
      if (current === this.request) this.message.set('The photo could not be classified.');
    } finally { URL.revokeObjectURL(url); }
  }
}
bootstrapApplication(App).catch(console.error);
~~~

### 10-inference/src/app.html

~~~html
<main>
  <h1>AI Plant Doctor</h1>
  <p role="status">{{ status() }}</p>
  <video #video autoplay playsinline muted [hidden]="!active()" aria-label="Camera preview"></video>
  <div class="controls">
    <button (click)="start()" [disabled]="busy() || active()">Start camera</button>
    <button (click)="stop()" [disabled]="!active() || busy()">Stop camera</button>
    <button (click)="snapshot()" [disabled]="!active() || status() !== 'Model ready'">Scan one frame</button>
    <label>Upload image <input type="file" accept="image/*" (change)="upload($event)" [disabled]="status() !== 'Model ready' || busy()"></label>
  </div>
  @if (preview(); as image) { <img [src]="image" alt="Classified square"> }
  @if (prediction(); as result) { <p role="status">{{ result.label }} · {{ result.confidence | percent:'1.0-1' }}</p> }
  <p role="status">{{ message() }}</p>
</main>
~~~

### 10-inference/src/styles.scss

~~~scss
body { margin: 0; background: #f7f8f5; color: #17251e; font: 1rem/1.5 system-ui, sans-serif; }
main { max-width: 54rem; padding: 2rem 1rem; margin: auto; }
video, img { display: block; width: min(100%, 36rem); max-height: 56vh; object-fit: contain; background: #e7eee8; }
[hidden] { display: none !important; }
.controls { margin-top: 1rem; display: flex; flex-wrap: wrap; align-items: center; gap: .6rem; }
button { padding: .55rem .85rem; background: #174a36; color: white; border: 0; border-radius: .3rem; font: inherit; }
button:disabled { opacity: .55; }
:focus-visible { outline: 2px solid #174a36; outline-offset: 3px; }
~~~

### 10-inference/src/model.ts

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

### 11-interface/src/main.ts

~~~typescript
import { Component, ElementRef, ViewChild, computed, signal } from '@angular/core';
import { DatePipe, DecimalPipe, PercentPipe } from '@angular/common';
import { bootstrapApplication } from '@angular/platform-browser';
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

bootstrapApplication(App).catch(console.error);
~~~

### 11-interface/src/app.html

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

### 11-interface/src/styles.scss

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

### 11-interface/src/model.ts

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

### 11-interface/src/records.ts

~~~typescript
import { LeafClass, Prediction } from './model';

export interface RecordEntry extends Prediction {
  id: number; image: string; actual: LeafClass | ''; notes: string; date: string;
}

// Lesson 11 uses memory while you learn the interface. Lesson 12 replaces this file.
export class Records {
  private rows: RecordEntry[] = [];
  private nextId = 1;
  async list() { return this.rows.slice(); }
  async add(record: Omit<RecordEntry, 'id'>) {
    const id = this.nextId++;
    this.rows.push({ ...record, id });
    return id;
  }
  async edit(id: number, patch: Partial<Pick<RecordEntry, 'actual' | 'notes'>>) {
    this.rows = this.rows.map(row => row.id === id ? { ...row, ...patch } : row);
  }
  async remove(id: number) { this.rows = this.rows.filter(row => row.id !== id); }
  async clear() { this.rows = []; }
}
~~~

### 11-interface/public/icons.svg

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

### 11-interface/public/plant.svg

~~~xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192" width="192" height="192"><rect width="192" height="192" rx="32" fill="#173e2c"/><path d="M51 130C27 67 80 43 148 46c1 67-26 110-81 94M47 151l66-66" fill="none" stroke="#d0e7aa" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>
~~~

### 11-interface/public/lucide-license.txt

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

### 12-records/src/records.ts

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

### 13-offline/angular.json

~~~json
{"version":1,"projects":{"plant-doctor":{"projectType":"application","root":"","sourceRoot":"src","architect":{"build":{"builder":"@angular/build:application","options":{"outputPath":"dist/plant-doctor","index":"src/index.html","browser":"src/main.ts","tsConfig":"tsconfig.json","assets":[{"glob":"**/*","input":"public"}],"styles":["src/styles.scss"],"serviceWorker":"ngsw-config.json"}}}}}}
~~~

### 13-offline/ngsw-config.json

~~~json
{"index":"/index.html","assetGroups":[{"name":"classroom","installMode":"prefetch","resources":{"files":["/**"]}}]}
~~~

### 13-offline/src/index.html

~~~html
<!doctype html><html lang="en"><head><meta charset="utf-8"><base href="/"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#173e2c"><title>AI Plant Doctor</title><link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="plant.svg"><link rel="apple-touch-icon" href="plant-192.png"></head><body><plant-doctor></plant-doctor></body></html>
~~~

### 13-offline/src/main.ts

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

### 13-offline/public/manifest.webmanifest

~~~json
{"name":"AI Plant Doctor","short_name":"Plant Doctor","start_url":"./","scope":"./","display":"standalone","theme_color":"#173e2c","background_color":"#f7f6ed","icons":[{"src":"plant-192.png","sizes":"192x192","type":"image/png","purpose":"any"},{"src":"plant-512.png","sizes":"512x512","type":"image/png","purpose":"any"}]}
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

### training/camera_fixture.py

~~~python
"""Build a Chromium camera fixture from a held-out photograph, without altering training."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
rows = json.loads((root / "runs" / "predictions.json").read_text())
row = next(row for row in rows if row["split"] == "test" and row["accepted"]
           and row["actual"] == "Healthy Leaf" and row["rawPrediction"] == row["actual"])
with Image.open(root / "data" / row["path"]) as image:
    image = image.resize((320, 320), Image.Resampling.BILINEAR)
    yuv = np.asarray(image.convert("YCbCr"))
with (root / "runs" / "held-out-camera.y4m").open("wb") as stream:
    stream.write(b"YUV4MPEG2 W320 H320 F30:1 Ip A1:1 C420jpeg\n")
    for _ in range(90):
        stream.write(b"FRAME\n")
        stream.write(yuv[:, :, 0].tobytes())
        stream.write(yuv[::2, ::2, 1].tobytes())
        stream.write(yuv[::2, ::2, 2].tobytes())
print("Camera fixture from", row["path"])
~~~

### QA/browser-lab.mjs

~~~javascript
import assert from 'node:assert/strict';
import { mkdir, readdir } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { chromium } from 'playwright';

const url = process.env.PLANT_TEST_URL ?? 'http://127.0.0.1:4200/';
const lesson = Number(process.argv[2]);
const directory = resolve(process.env.PLANT_SCREENSHOTS ?? 'verification-screenshots');
await mkdir(directory, { recursive: true });
const args = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--enable-unsafe-swiftshader'];
if (process.env.PLANT_CAMERA_FIXTURE) {
  args.push('--use-file-for-fake-video-capture=' + resolve(process.env.PLANT_CAMERA_FIXTURE));
}
const context = await chromium.launchPersistentContext('', {
  executablePath: process.env.PLANT_BROWSER, args, acceptDownloads: true, permissions: ['camera'],
  viewport: { width: 1180, height: 760 }
});
const page = context.pages()[0] ?? await context.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
const photograph = async name => {
  const folder = resolve('classroom-photos/test', name);
  const entries = await readdir(folder, { recursive: true });
  const image = entries.find(file => /\.(jpg|png)$/i.test(file));
  assert.ok(image, 'A sample is required for ' + name);
  return join(folder, image);
};
const capture = filename => page.screenshot({ path: join(directory, filename) });
const upload = async name => {
  await page.locator('input[type=file]').setInputFiles(await photograph(name));
};
try {
  await page.goto(url);
  if (lesson === 8) {
    await page.getByRole('button', { name: 'Begin' }).click();
    await page.getByText('The app is ready.').waitFor();
    await capture('08-first-page.png');
  } else if (lesson === 9) {
    await page.getByRole('button', { name: 'Start camera' }).click();
    await page.waitForFunction(() => document.querySelector('video')?.videoWidth > 0);
    await capture('09-camera.png');
    await page.getByRole('button', { name: 'Stop camera' }).click();
    await page.locator('video').waitFor({ state: 'hidden' });
    await upload('healthy');
    await page.getByAltText('Uploaded photo').waitFor();
  } else if (lesson === 10) {
    await page.getByText('Model ready', { exact: true }).waitFor();
    for (const name of ['healthy', 'dry-wilted', 'not-a-leaf']) {
      await upload(name);
      await page.getByAltText('Classified square').waitFor();
      const decision = page.getByText(/(Healthy Leaf|Dry\/Wilted Leaf|Not a Leaf|Uncertain \/ Rescan).*%/);
      await decision.waitFor();
      console.log(name, await decision.textContent());
      await capture(name === 'healthy' ? '10-inference.png' : '10-' + name + '.png');
    }
    await page.getByRole('button', { name: 'Start camera' }).click();
    await page.waitForFunction(() => document.querySelector('video')?.videoWidth > 0);
    await page.getByRole('button', { name: 'Scan one frame' }).click();
    await page.getByAltText('Classified square').waitFor();
  } else {
    await page.getByRole('heading', { name: 'Live Scanner' }).waitFor();
    if (lesson === 11) {
      await page.getByRole('button', { name: 'Start camera' }).click();
      await page.locator('progress').waitFor();
      await capture('11-live-practice.png');
      await page.getByRole('button', { name: 'Stop camera' }).click();
    }
    if (lesson === 13) {
      await page.getByText('Ready for offline use').waitFor();
      await context.setOffline(true);
      await page.reload();
    }
    await upload('healthy');
    await page.locator('progress').waitFor();
    if (lesson === 13) await capture('13-offline.png');
    await page.getByRole('checkbox', { name: 'Allow non-leaf test records' }).check();
    await page.getByRole('button', { name: 'Record result' }).click();
    await page.getByText(/Test 1 recorded/).waitFor();
    await page.getByRole('navigation').getByRole('button', { name: 'Results', exact: true }).click();
    await page.getByRole('combobox', { name: 'Actual condition for test 1' }).selectOption('Healthy Leaf');
    if (lesson >= 12) {
      await page.getByRole('textbox', { name: 'Notes for test 1' }).fill('Public practice photo');
      await page.getByRole('textbox', { name: 'Notes for test 1' }).press('Tab');
      const downloaded = page.waitForEvent('download');
      await page.getByRole('button', { name: 'Export CSV' }).click();
      assert.match((await downloaded).suggestedFilename(), /\.csv$/);
      await page.reload();
      assert.equal(await page.getByRole('textbox', { name: 'Notes for test 1' }).inputValue(), 'Public practice photo');
      if (lesson === 12) {
        await capture('12-results.png');
        await page.emulateMedia({ media: 'print' });
        assert.ok(await page.locator('.print-only').isVisible());
      }
    }
    if (lesson === 11) {
      for (const name of ['Overview', 'Live Scanner', 'Science Guide', 'Model Information']) {
        await page.getByRole('navigation').getByRole('button', { name, exact: true }).click();
      }
      await page.getByRole('heading', { name: 'Model Information' }).waitFor();
    }
  }
  assert.deepEqual(errors, []);
  console.log('Verified lesson', lesson);
} finally {
  await context.close();
}
~~~

### Install-Lesson.ps1

~~~powershell
param(
  [Parameter(Mandatory)][ValidateSet(2, 3, 8, 9, 10, 11, 12, 13)][int]$Lesson,
  [Parameter(Mandatory)][string]$Project,
  [switch]$WithSamples
)
$ErrorActionPreference = 'Stop'
$stages = @{
  2 = '02-setup'
  3 = 'training'
  8 = '08-first-page'
  9 = '09-camera'
  10 = '10-inference'
  11 = '11-interface'
  12 = '12-records'
  13 = '13-offline'
}
$projectPath = [IO.Path]::GetFullPath($Project)
if ($projectPath -eq $PSScriptRoot) { throw 'Choose a separate project folder.' }
if ($Lesson -eq 2) {
  if ((Test-Path -LiteralPath $projectPath) -and (Get-ChildItem -LiteralPath $projectPath -Force)) {
    throw 'Lesson 2 needs a new, empty project folder.'
  }
} elseif (-not (Test-Path -LiteralPath (Join-Path $projectPath 'package.json'))) {
  throw 'Complete Lesson 2 in the same project folder first.'
}

function Install-Tree([string]$Source, [string]$Destination) {
  [IO.Directory]::CreateDirectory($Destination) | Out-Null
  foreach ($file in Get-ChildItem -LiteralPath $Source -File -Recurse -Force) {
    $relative = $file.FullName.Substring($Source.Length).TrimStart([char]92, [char]47)
    $target = Join-Path $Destination $relative
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $target -Force
    Write-Output $relative
  }
}

$source = Join-Path $PSScriptRoot $stages[$Lesson]
if ($Lesson -eq 3) {
  Install-Tree $source (Join-Path $projectPath 'training')
  if ($WithSamples) {
    Install-Tree (Join-Path $PSScriptRoot 'SAMPLE-DATA') (Join-Path $projectPath 'classroom-photos')
  }
} else {
  Install-Tree $source $projectPath
}
if ($Lesson -eq 2) {
  [IO.Directory]::CreateDirectory((Join-Path $projectPath 'public')) | Out-Null
  [IO.Directory]::CreateDirectory((Join-Path $projectPath 'src')) | Out-Null
}
~~~
