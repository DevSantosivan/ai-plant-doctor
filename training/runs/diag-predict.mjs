/* v5 diagnostic runner: run a model bundle over diag-whitebg frames (raw 384x384 RGB).
   Usage: node diag-predict.mjs <bundleDir> <rgbPath> <jsonPath> */
import { readFileSync } from 'node:fs';
import * as tf from '@tensorflow/tfjs';

const [bundleDir, rgbPath, jsonPath] = process.argv.slice(2);
const LABELS = ['Healthy Leaf', 'Dry/Wilted Leaf', 'Not a Leaf'];
const config = JSON.parse(readFileSync(bundleDir + '/model.json', 'utf8'));
const weights = readFileSync(bundleDir + '/weights.bin');
const graph = await tf.loadGraphModel({
  load: async () => ({
    modelTopology: config.modelTopology,
    weightSpecs: config.weightsManifest[0].weights,
    weightData: weights.buffer.slice(weights.byteOffset, weights.byteOffset + weights.byteLength)
  })
});
const report = JSON.parse(readFileSync(bundleDir + '/report.json', 'utf8'));
const thresholds = report.thresholds;
const frames = JSON.parse(readFileSync(jsonPath, 'utf8'));
const pixels = readFileSync(rgbPath);
const images = tf.tensor4d(new Uint8Array(pixels), [frames.length, 384, 384, 3]);
const input = tf.image.resizeBilinear(images, [128, 128], false, true);
const rows = await (await graph.predict(input)).array();
const buckets = new Map();
for (const [i, scores] of rows.entries()) {
  const order = scores.map((value, index) => [value, index]).sort((a, b) => b[0] - a[0]);
  const [top, runnerUp] = order;
  const frame = frames[i];
  if (!buckets.has(frame.kind)) buckets.set(frame.kind, []);
  buckets.get(frame.kind).push({ ...frame, label: LABELS[top[1]], confidence: top[0], runnerUp: LABELS[runnerUp[1]], runnerUpScore: runnerUp[0], accepted: top[0] >= thresholds[top[1]], healthyScore: scores[0], dryScore: scores[1] });
}
console.log(`bundle ${report.version}  thresholds [${thresholds.join(', ')}]`);
const aggregate = {};
for (const [kind, items] of [...buckets.entries()].sort()) {
  const count = (label) => items.filter(item => item.label === label).length;
  const mean = (fn) => items.reduce((sum, item) => sum + fn(item), 0) / items.length;
  aggregate[kind] = { n: items.length, healthy: count('Healthy Leaf'), dry: count('Dry/Wilted Leaf'),
    notLeaf: count('Not a Leaf'), meanHealthy: mean(item => item.healthyScore), meanDry: mean(item => item.dryScore) };
  console.log(`${kind.padEnd(14)} n=${String(items.length).padStart(3)}  healthy=${count('Healthy Leaf')}  dry=${count('Dry/Wilted Leaf')}  notLeaf=${count('Not a Leaf')}`
    + `  meanP(healthy)=${aggregate[kind].meanHealthy.toFixed(3)}  meanP(dry)=${aggregate[kind].meanDry.toFixed(3)}`);
}
const resultsPath = jsonPath.replace(/\.json$/, '-results.json');
const { writeFileSync } = await import('node:fs');
writeFileSync(resultsPath, JSON.stringify({ bundle: report.version, thresholds, aggregate,
  items: [...buckets.entries()].flatMap(([kind, items]) => items.map(item => ({ kind, name: item.name,
    label: item.label, confidence: item.confidence, accepted: item.accepted }))) }, null, 1));
console.log(`wrote ${resultsPath}`);
// Per-item detail for the white kinds: show misclassifications
for (const kind of ['white65', 'white85', 'commons-white']) {
  const items = buckets.get(kind) || [];
  const wrong = items.filter(item => item.label !== 'Healthy Leaf');
  console.log(`\n${kind}: ${items.length - wrong.length}/${items.length} called Healthy Leaf`);
  for (const item of wrong.slice(0, 60)) {
    console.log(`   ${item.label.padEnd(16)} p=${item.confidence.toFixed(3)} accepted=${item.accepted}  (${String(item.name).slice(0, 60)}) runnerUp=${item.runnerUp}:${item.runnerUpScore.toFixed(3)}`);
  }
}
images.dispose(); input.dispose(); graph.dispose();
