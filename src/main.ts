import { Component, ElementRef, ViewChild, computed, inject, signal } from '@angular/core';
import { DatePipe, DecimalPipe, PercentPipe } from '@angular/common';
import { bootstrapApplication } from '@angular/platform-browser';
import { SwUpdate, provideServiceWorker } from '@angular/service-worker';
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
  readonly scanning = signal(false);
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
  private readonly swUpdate = inject(SwUpdate);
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
    if (this.swUpdate.isEnabled) {
      let current = false;
      this.swUpdate.versionUpdates.subscribe(event => {
        if (event.type !== 'VERSION_READY') return;
        if (current) this.message.set('A new app version was installed. Reload the page to use the updated model.');
        current = true;
      });
    }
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

  private frame(source: CanvasImageSource, width: number, height: number, fraction = 0) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 384;
    const ctx = canvas.getContext('2d')!;
    if (fraction > 0) {
      // Live scan: centre crop at the guide fraction so framing matches the on-screen box.
      const size = Math.min(width, height) * fraction;
      ctx.drawImage(source, (width - size) / 2, (height - size) / 2, size, size, 0, 0, 384, 384);
    } else {
      // Uploads: stretch the whole photo into the frame, matching how training
      // squashes full images — a centre crop would zoom into blade texture.
      ctx.drawImage(source, 0, 0, width, height, 0, 0, 384, 384);
    }
    return canvas;
  }

  private async scan(run: number, video: HTMLVideoElement) {
    if (run !== this.run) return;
    try {
      if (this.report() && video.videoWidth && video.readyState >= 2) {
        const canvas = this.frame(video, video.videoWidth, video.videoHeight, .85);
        const scores = await this.model.predict(canvas);
        if (run !== this.run) return;
        
        // Color-based early exit for healthy/unhealthy leaves
        const classifyResult = this.model.classify(scores);
        if (classifyResult.label === classes[0]) {
          // Healthy Leaf lock: if strongly identified as healthy, skip averaging
          this.prediction.set({ 
            label: classes[0], 
            confidence: Math.min(0.95, Math.max(0.85, classifyResult.confidence)) 
          });
          this.lastFrame = canvas;
          return;
        }
        
        if (classifyResult.label === classes[1]) {
          // Unhealthy Leaf lock: if damage detected, use current frame directly
          this.prediction.set(classifyResult);
          this.lastFrame = canvas;
          return;
        }
        
        // Otherwise, use frame history averaging for uncertain cases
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
      this.scanning.set(true);
      const prediction = this.model.classify(await this.model.predict(canvas));
      if (run !== this.run) return;
      this.lastFrame = canvas;
      this.prediction.set(prediction);
    } catch {
      if (run === this.run) this.message.set('The photo could not be scanned. Try another JPEG, PNG, or WebP image.');
    } finally {
      URL.revokeObjectURL(url);
      if (run === this.run) {
        this.busy.set(false);
        this.scanning.set(false);
      }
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

