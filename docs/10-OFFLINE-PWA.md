# 10 · Offline architecture and installation

## Three distinct stages

1. **Initial setup.** npm ci needs package access unless packages already available. Optional retraining also contacts dataset APIs/ZIPs and Keras ImageNet weights. npm start builds existing assets and runs the local static server. On first browser visit, page/bundle/manifest/model must come from the host, which can be on the same device. Initial setup can occur without public internet if the app and dependencies are already available on localhost.
2. **Offline inference.** On a loaded page with model available, webcam, Canvas, GraphModel and IndexedDB operate locally. No upload endpoint, remote inference server, Python process or cloud API is invoked. Local graph and model report requests use the same origin.
3. **Offline startup.** After the service worker successfully prefetches and controls the page, it can serve app and matching model files on reload even when the network is disabled. The cached app and retained browser storage are prerequisites. A new browser profile/device needs initial setup.

## Actual config and code

Manifest file [public/manifest.webmanifest](../public/manifest.webmanifest):

```json
{
```

name and short_name identify it. start_url and scope are relative to manifest directory. standalone requests app-like launch. theme/background colors and two locally bundled PNG icons set identity. index.html links the manifest and icon. The current SCSS palette can differ from the manifest identity colors.

[ngsw-config.json](../ngsw-config.json):

```json
{
```

The Angular builder uses serviceWorker in [angular.json](../angular.json) to generate ngsw-worker.js and ngsw.json. The single assetGroup classroom uses prefetch and /** for built files, including compiled JS/CSS and public/model model.json, weights.bin, report.json, icons and manifest. IndexedDB is independent of Cache Storage.

[Angular registration](../src/main.ts#L339):

```typescript
bootstrapApplication(App, {
  providers: [provideServiceWorker('ngsw-worker.js', { registrationStrategy: 'registerImmediately' })]
}).catch(console.error);
```

The constructor watches serviceWorker.ready and controllerchange. offline is Boolean(navigator.serviceWorker.controller). Header readiness also checks report load. This is a readiness indicator based on a controller plus loaded model, rather than an independent check for each cached file. A first unauthenticated device visit, cache eviction, cleared site data or changed origin can require access to the host again. Cached static app and persistent records have different responsibilities.

## Serving and verifying

[scripts/serve.mjs](../scripts/serve.mjs) uses Node HTTP, or HTTPS when both PLANT_TLS_KEY and PLANT_TLS_CERT are supplied, plus optional PLANT_HOST and PLANT_PORT. It resolves files in dist/plant-doctor/browser, serving /index.html on root with asset MIME types. Default http://127.0.0.1:4200 is loopback; trusted HTTPS is needed for camera and SW on typical LAN/deployed origins. It is a static host only. [vercel.json](../vercel.json) declares a rewrite. No live deployment is verified here. If deploying, point the host to the actual browser build and confirm model file URLs return the correct bytes and MIME types.

The [browser test](../scripts/browser-check.mjs#L87) waits for offline readiness, checks Chrome installability via CDP, sets context offline, reloads, uploads a held-out photo and records/deletes with local storage. Browser criteria were checked; there is no separate report of physical install on Android/iOS or physical front/rear switching.

**Runtime external dependencies:** none are evident in the scanner path. The remote URLs in credits/technical documentation are references and data acquisition is a separate development concern. Font is system UI; Lucide assets, install icons and model are local. A first browser load uses the static host, whereas an npm install and fresh training may require public registries, publishers and model-weight hosting.