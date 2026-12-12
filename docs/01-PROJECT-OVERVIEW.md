# 01 · Project overview

Ang **AI Plant Doctor** ay classroom tool para ikumpara ang visual prediction ng AI at ang observation ng tao. Makikita ang isang sample sa webcam o sa uploaded photo, lalabas ang classification at confidence, at puwedeng i-record ang test kasama ang sariling label at notes. Ang experiment ang central goal: **gaano ka-consistent ang model sa samples na pinili ng klase?**

Tatlong learned classes ang output order: **Healthy Leaf**, **Dry/Wilted Leaf**, **Not a Leaf**. Ang **Uncertain / Rescan** (nakikitang *Unable to classify* sa scanner) ay decision ng app kapag kulang ang confidence o hindi stable ang video. Walang ikaapat na output neuron. Whole-image classification ito sa isang square crop. Ang scanning guide ang tulong sa pag-frame; walang learned bounding box, mask, face recognition, o moisture sensor.

Manual na image processing ang crop, RGB conversion at resize. Supervised deep learning ang pagkatuto mula sa labeled photos gamit ang pretrained CNN na MobileNetV3-Small. Sa browser, frozen weights at TensorFlow.js ang nagko-compute ng predictions; pictures and records stay in the browser. Angular service worker ang nagpe-prefetch ng static app at model. IndexedDB ang hiwalay na storage para sa tests. Kailangan muna ng initial load mula sa localhost o trusted HTTPS.

## Ano ang makikita sa app?

- **Live Scanner** ang default. Camera, upload, confidence, Record result, at optional non-leaf tests.
- **Overview** ang Dashboard sa code. Real statistics at recent results mula sa browser records.
- **Results** ang Experiment Results sa code. Manual verification, notes, search, filter, pagination, CSV, print, at deletion.
- **Science Guide** ang classroom procedure at hydration caveat.
- **Model Information** ang actual architecture, size, split counts, test metrics at threshold.

## Actual stack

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

## Evidence map

**Verified artifact** means directly readable source, recorded training log, report, or generated artifact. **Reconstruction** means a recommended coding order for a clean copy. Git has an initial project commit and a Vercel configuration commit, without a commit-by-commit record of the initial implementation. The existing README, files, logs, and checkpoints verify the pipeline. The [evaluation chapter](06-MODEL-EVALUATION.md) identifies what the measurements support.