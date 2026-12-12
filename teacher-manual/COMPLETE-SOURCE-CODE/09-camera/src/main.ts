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
