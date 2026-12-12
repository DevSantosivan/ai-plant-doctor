/* v6 probe runner: raw vs colour-fused predictions under both framings.
   Usage: node diag-probe.mjs <bundleDir> <rgbPath> <jsonPath> [blendFactor=1.5]
   Mirrors src/model.ts fuse(): step-4 pixel sampling, near-white + low-chroma skip,
   green/dry-tone fractions, boost = max(.05, 1 + f*(frac - .5)), renormalise. */
import { readFileSync, writeFileSync } from 'node:fs';
import * as tf from '@tensorflow/tfjs';

const [bundleDir, rgbPath, jsonPath, factorArg] = process.argv.slice(2);
const FACTOR = Number(factorArg ?? 1.5);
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
const pixels = new Uint8Array(readFileSync(rgbPath).buffer);
const FRAME = 384 * 384 * 3;
const images = tf.tensor4d(pixels, [frames.length, 384, 384, 3]);
const input = tf.image.resizeBilinear(images, [128, 128], false, true);
const rows = await (await graph.predict(input)).array();

// Same sampling as the browser: every 4th pixel of the 384x384 canvas.
function fuse(scores, px, offset) {
  let leaf = 0, green = 0, dry = 0;
  const sampled = 384 * 384 / 4;
  for (let i = offset; i < offset + FRAME; i += 12) {
    const r = px[i], g = px[i + 1], b = px[i + 2];
    if (r > 235 && g > 235 && b > 235) continue;
    if (Math.max(r, g, b) - Math.min(r, g, b) <= 18) continue;
    leaf++;
    if (g > r + 10 && g > b + 10) green++;
    if (r > g + 8 && r > b + 25) dry++;
  }
  if (leaf < sampled * .05) return scores;
  const boost = fraction => Math.max(.05, 1 + FACTOR * (fraction - .5));
  const w = [scores[0] * boost(green / leaf), scores[1] * boost(dry / leaf), scores[2]];
  const total = w[0] + w[1] + w[2];
  return total > 0 ? w.map(value => value / total) : scores;
}

function classify(scores) {
  const [healthy, dry, notLeaf] = scores;
  if (notLeaf >= thresholds[2] && notLeaf > healthy && notLeaf > dry) return 'Not a Leaf';
  return dry >= healthy ? 'Dry/Wilted Leaf' : 'Healthy Leaf';
}

const buckets = new Map();
for (const [i, scores] of rows.entries()) {
  const frame = frames[i];
  if (!buckets.has(frame.kind)) buckets.set(frame.kind, []);
  buckets.get(frame.kind).push({ name: frame.name, raw: scores, fused: fuse(scores, pixels, i * FRAME) });
}
const aggregate = {};
for (const [kind, items] of [...buckets.entries()].sort()) {
  aggregate[kind] = {};
  for (const mode of ['raw', 'fused']) {
    const count = label => items.filter(item => classify(item[mode]) === label).length;
    const mean = index => items.reduce((sum, item) => sum + item[mode][index], 0) / items.length;
    aggregate[kind][mode] = { healthy: count('Healthy Leaf'), dry: count('Dry/Wilted Leaf'),
      notLeaf: count('Not a Leaf'), meanHealthy: mean(0), meanDry: mean(1) };
  }
  const r = aggregate[kind].raw, f = aggregate[kind].fused;
  console.log(`${kind.padEnd(15)} raw    H=${String(r.healthy).padStart(3)}/${items.length}  D=${String(r.dry).padStart(3)}  N=${String(r.notLeaf).padStart(3)}  meanP(H)=${r.meanHealthy.toFixed(3)} P(D)=${r.meanDry.toFixed(3)}`);
  console.log(`${''.padEnd(15)} fused  H=${String(f.healthy).padStart(3)}/${items.length}  D=${String(f.dry).padStart(3)}  N=${String(f.notLeaf).padStart(3)}  meanP(H)=${f.meanHealthy.toFixed(3)} P(D)=${f.meanDry.toFixed(3)}`);
}
writeFileSync(jsonPath.replace(/\.json$/, '-results.json'),
  JSON.stringify({ bundle: report.version, thresholds, blendFactor: FACTOR, aggregate,
    items: [...buckets.entries()].flatMap(([kind, items]) => items.map(item => ({ kind, name: item.name,
      raw: item.raw.map(value => Number(value.toFixed(4))), fused: item.fused.map(value => Number(value.toFixed(4))),
      rawLabel: classify(item.raw), fusedLabel: classify(item.fused) }))) }, null, 1));
console.log(`wrote ${jsonPath.replace(/\.json$/, '-results.json')}`);
images.dispose(); input.dispose(); graph.dispose();
