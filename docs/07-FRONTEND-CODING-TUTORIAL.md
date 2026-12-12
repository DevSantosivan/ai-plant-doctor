# 07 · Frontend coding tutorial, beginner to advanced

Work in a separate practice folder. Read [development commands](02-DEVELOPMENT-PROCEDURE.md) before executing exercises. For each lesson, copy the idea, then explain the output in your own words.

## Lesson 1 · Angular entry point and deployable shell

**Objective and concept.** Make a standalone Angular app boot in a browser. [index.html](../src/index.html) defines plant-doctor. Angular connects that selector to App. Angular build compiles strict TS and templates, compiles SCSS, copies public/ assets and generates SW files. Actual bootstrap, [main.ts:339](../src/main.ts#L339):

```typescript
bootstrapApplication(App, {
  providers: [provideServiceWorker('ngsw-worker.js', { registrationStrategy: 'registerImmediately' })]
}).catch(console.error);
```

Line 339 boots App as the root component. The providers line registers ngsw-worker.js immediately when applicable. catch sends bootstrap failures to console. DatePipe, DecimalPipe, and PercentPipe are imported in the standalone component for templates. No Angular Router package is needed for this shell.

**Expected output** Live Scanner opens at the app root. **Common errors / troubleshooting** Blank page often means failed compile, wrong selector, or incorrect static path. Check npm run build, browser console and index root. **Practice** In the copy, identify the HTML host, source browser entry, and dist browser entry.

## Lesson 2 · Signals, templates, and navigation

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

## Lesson 3 · Build pages and responsive views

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

## Lesson 4 · Connect the classifier

**Objective and concept.** Load a frozen model and format a decision. Use [model.ts](../src/model.ts) and [chapter 08](08-LIVE-CAMERA-AND-INFERENCE.md) for the full exact code. From [model.ts:53](../src/model.ts#L53):

```typescript
  classify(scores: number[]): Prediction {
    const confidence = Math.max(...scores);
    const index = scores.indexOf(confidence);
    return { confidence, label: confidence >= this.report!.thresholds[index] ? classes[index] : uncertain };
  }
```

Math.max gives the winner's confidence. indexOf gives the class position. The third line compares against the corresponding report threshold; rejected results keep the measured score. **Expected output** Three valid scores map to a class or Rescan. **Troubleshooting** A 404 or unsupported tensor output leads to unavailable/inference error. Verify public/model files and the browser Network panel. **Practice** Trace the results for [0.30, 0.65, 0.05] and [0.10, 0.02, 0.88] with current cutoffs.

## Lesson 5 · Webcam, ROI, and temporal stability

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

## Lesson 6 · Record, verify, and calculate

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

## Lesson 7 · Add offline boot and prove it

**Objective and concept.** Separate service worker cache from records and prove both work. Actual [ngsw-config.json](../ngsw-config.json):

```json
{
```

index is the entry point. classroom group uses prefetch to cache build output matching /**, including model. Angular build generates worker and its runtime manifest; browser registration is in Lesson 1. **Expected output** Ready for offline use and a working reload after disconnect. **Troubleshooting** First-time offline cannot initialize; wait for a controlling SW on the same origin. **Practice** Inspect Cache Storage and IndexedDB in DevTools and identify the model weights in one versus tests in the other. See [offline chapter](10-OFFLINE-PWA.md).

## Lesson 8 · Reproduce and audit the data/model in the practice copy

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