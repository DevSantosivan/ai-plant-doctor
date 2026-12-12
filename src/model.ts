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
    // cache:'reload' bypasses the HTTP cache so a fresh build is never shadowed
    // by an old model bundle on locally served dist folders.
    const response = await fetch('model/report.json', { cache: 'reload' });
    if (!response.ok) throw new Error('The local model report is missing.');
    const report: Report = await response.json();
    if (report.thresholds.length !== classes.length) throw new Error('Invalid model metadata.');
    await tf.ready();
    const graph = await tf.loadGraphModel('model/model.json', { requestInit: { cache: 'reload' } });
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
      return this.fuse(probabilities, source);
    } finally {
      output.dispose();
    }
  }

  // Vegetation-index fusion: the CNN reads texture and shape, this reads colour.
  // Fresh foliage is green-dominant while dry tissue shifts to brown/orange, so
  // the green and dry-tone fractions of the leaf pixels reweight the CNN
  // probabilities before the threshold gate. A green specimen therefore cannot
  // be called Dry on texture alone unless the CNN is also strongly confident.
  private fuse(probabilities: number[], source: HTMLCanvasElement): number[] {
    const context = source.getContext('2d');
    if (!context) return probabilities;
    const { data } = context.getImageData(0, 0, source.width, source.height);
    const sampled = data.length / 16; // one pixel in four, RGBA = 4 bytes each
    let leaf = 0, green = 0, dry = 0;
    for (let i = 0; i < data.length; i += 16) {
      const r = data[i], g = data[i + 1], b = data[i + 2];
      if (r > 235 && g > 235 && b > 235) continue; // pale studio background
      if (Math.max(r, g, b) - Math.min(r, g, b) <= 18) continue; // grey, low chroma
      leaf++;
      if (g > r + 10 && g > b + 10) green++;
      if (r > g + 8 && r > b + 25) dry++;
    }
    // Too few recognisable leaf pixels: trust the CNN alone.
    if (leaf < sampled * .05) return probabilities;
    const boost = (fraction: number) => Math.max(.05, 1 + 1.5 * (fraction - .5));
    const fused = [
      probabilities[0] * boost(green / leaf),
      probabilities[1] * boost(dry / leaf),
      probabilities[2]
    ];
    const total = fused[0] + fused[1] + fused[2];
    return total > 0 ? fused.map(value => value / total) : probabilities;
  }

  classify(scores: number[]): Prediction {
    const [healthy, dry, notLeaf] = scores;
    // Forced choice: every scan must yield a verdict. "Not a Leaf" is kept only
    // at its calibrated acceptance bar; otherwise the two leaf states compete directly.
    const gate = this.report?.thresholds[2] ?? .775;
    if (notLeaf >= gate && notLeaf > healthy && notLeaf > dry) {
      return { confidence: notLeaf, label: 'Not a Leaf' };
    }
    const leafTotal = healthy + dry;
    if (leafTotal <= 0) return { confidence: notLeaf, label: 'Not a Leaf' };
    return dry >= healthy
      ? { confidence: dry / leafTotal, label: 'Dry/Wilted Leaf' }
      : { confidence: healthy / leafTotal, label: 'Healthy Leaf' };
  }
}
