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
