import { Component, signal } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';

@Component({ selector: 'plant-doctor', templateUrl: './app.html' })
class App {
  readonly ready = signal(false);
}
bootstrapApplication(App).catch(console.error);
