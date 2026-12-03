import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as tf from '@tensorflow/tfjs';

const dir = 'public/model/';
const config = JSON.parse(readFileSync(dir + 'model.json', 'utf8'));
const weights = readFileSync(dir + 'weights.bin');
const graph = await tf.loadGraphModel({
  load: async () => ({
    modelTopology: config.modelTopology,
    weightSpecs: config.weightsManifest[0].weights,
    weightData: weights.buffer.slice(weights.byteOffset, weights.byteOffset + weights.byteLength)
  })
});
const parity = JSON.parse(readFileSync('training/runs/parity.json', 'utf8'));
const pixels = readFileSync('training/runs/parity.rgb');
const images = tf.tensor4d(new Uint8Array(pixels), [parity.length, 384, 384, 3]);
const input = tf.image.resizeBilinear(images, [128, 128], false, true);
const output = graph.predict(input);
const rows = await output.array();
for (const [i, prediction] of rows.entries()) {
  assert.equal(prediction.length, 3);
  const difference = Math.max(...prediction.map((value, index) => Math.abs(value - parity[i].scores[index])));
  assert.ok(difference < .002, `${parity[i].subtype}: TensorFlow/TFJS probability difference ${difference}`);
  console.log(parity[i].subtype, prediction.map(value => value.toFixed(5)).join(' '));
}
images.dispose();
input.dispose();
output.dispose();
graph.dispose();
console.log(`TensorFlow.js parity passed for ${rows.length} held-out images.`);
