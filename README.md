# AI Plant Doctor

**Healthy Plant vs. Thirsty Plant** is an offline classroom experiment. Students compare local image-model predictions with their own observations. The AI classifies visual appearance. Soil conditions, watering history, and the whole plant remain important when investigating whether a plant needs water.

## Install and start

Use Node.js 24.15 or later in the Node 24 line. From this directory, run `npm ci` once and then `npm start`. Open `http://127.0.0.1:4200`. This loopback address supports camera permission and service workers. Startup builds and serves the Angular production application.

## Classroom workflow

1. Before class, open the app on each device. Wait for **AI model · Ready** and **Offline readiness · Ready for offline use**. Use the browser's install command to add it to the device.
2. Live Scanner opens first. Allow camera access or upload a centered JPEG, PNG, or WebP. Center one sample and hold it still. Live predictions use the last five analyzed frames. Enable **Allow non-leaf test records** when intentionally recording a non-leaf control.
3. Record the test. In Experiment Results, enter the actual observation and notes. The accuracy denominator is the number of verified tests. A verified rescan counts as a missed classification.
4. Export the entire experiment as CSV or print the full report. Records are stored in IndexedDB for the same browser profile and origin. Clearing site data removes the local experiment.

Once ready, the service worker caches the app and the bundled model. The browser can open them without internet access. Keep each device on its original address and profile. Camera frames and uploaded images are processed in the browser.

For a phone connected to a classroom server, use a trusted HTTPS address for that device. The built-in server accepts `PLANT_TLS_KEY` and `PLANT_TLS_CERT` file paths, `PLANT_HOST` for the interface, and `PLANT_PORT` for the port. The certificate must match the address and be trusted by clients. Alternatively serve `dist/plant-doctor/browser` from a trusted HTTPS web server.

## Reproduce the model

Training uses Python 3.12 and a project-local virtual environment. Dataset acquisition and ImageNet weights require internet on the training machine.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r training/requirements.txt
.venv/Scripts/python.exe training/prepare.py
.venv/Scripts/python.exe training/challenges.py
.venv/Scripts/python.exe training/challenges.py --merge
.venv/Scripts/python.exe training/enrich.py
.venv/Scripts/python.exe training/calibration.py
.venv/Scripts/python.exe training/calibration.py --merge
.venv/Scripts/python.exe training/train.py
node scripts/verify-model.mjs
.venv/Scripts/python.exe training/report.py
npm run build
```

Use `.venv/bin/python` on Linux/macOS. Native Windows TensorFlow 2.16 uses CPU. TensorFlow-compatible GPU installations can use a GPU detected by the training script. Training runs transfer learning and fine-tuning with validation checkpoints. The local TensorFlow.js GraphModel bundles only the inference graph and weights.

See [dataset sources](training/DATASETS.md) and the [model evaluation](training/EVALUATION.md). The Model Information page displays measured results from the exported report. Without the bundle, the scanner reports that the local model is unavailable.

To repeat browser validation, start the app and run `node scripts/browser-check.mjs` in another terminal. Set `PLANT_BROWSER` to a Chromium executable if Playwright's browser is unavailable. The browser test uses a simulated camera device. To replay a held-out photograph through that device, run `.venv/Scripts/python.exe training/camera_fixture.py` and set `PLANT_CAMERA_FIXTURE` to `training/runs/held-out-camera.y4m`.

