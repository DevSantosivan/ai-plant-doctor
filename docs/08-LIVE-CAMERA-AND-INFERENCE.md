# 08 · Live Camera and local AI inference

## Model load and tensor preparation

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

## Start Camera through cleanup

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
